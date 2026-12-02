<?php

declare(strict_types=1);

namespace App\Services;

use App\Support\HttpException;
use DateTimeImmutable;
use DateTimeZone;
use Exception;

final class IcalService
{
    public function download(string $url): string
    {
        $context = stream_context_create([
            'http' => [
                'method' => 'GET',
                'timeout' => 15,
                'header' => "User-Agent: MeetingPlatform/1.0\r\n",
            ],
        ]);

        $content = @file_get_contents($url, false, $context);

        if ($content === false) {
            throw new HttpException('Unable to download the iCal feed.', 422);
        }

        return $content;
    }

    public function parse(string $raw): array
    {
        $lines = preg_split("/\r\n|\n|\r/", $raw) ?: [];
        $unfolded = [];

        foreach ($lines as $line) {
            if (($line !== '') && (str_starts_with($line, ' ') || str_starts_with($line, "\t")) && !empty($unfolded)) {
                $unfolded[array_key_last($unfolded)] .= ltrim($line);
                continue;
            }

            $unfolded[] = $line;
        }

        $events = [];
        $current = null;

        foreach ($unfolded as $line) {
            if ($line === 'BEGIN:VEVENT') {
                $current = [];
                continue;
            }

            if ($line === 'END:VEVENT' && is_array($current)) {
                $events[] = $this->normalizeEvent($current);
                $current = null;
                continue;
            }

            if (!is_array($current) || !str_contains($line, ':')) {
                continue;
            }

            [$rawKey, $value] = explode(':', $line, 2);
            $key = strtoupper(explode(';', $rawKey)[0]);
            $current[$key] = $value;
        }

        return array_values(array_filter($events));
    }

    private function normalizeEvent(array $event): ?array
    {
        if (empty($event['UID']) || empty($event['DTSTART']) || empty($event['DTEND'])) {
            return null;
        }

        return [
            'uid' => $event['UID'],
            'title' => $event['SUMMARY'] ?? 'Evenement externe',
            'start_at' => $this->parseDate($event['DTSTART']),
            'end_at' => $this->parseDate($event['DTEND']),
        ];
    }

    private function parseDate(string $value): string
    {
        $utc = new DateTimeZone('UTC');

        if (preg_match('/^\d{8}T\d{6}Z$/', $value) === 1) {
            $date = DateTimeImmutable::createFromFormat('Ymd\THis\Z', $value, $utc);
            if ($date !== false) {
                return $date->format(DATE_ATOM);
            }
        }

        if (preg_match('/^\d{8}T\d{6}$/', $value) === 1) {
            $date = DateTimeImmutable::createFromFormat('Ymd\THis', $value, $utc);
            if ($date !== false) {
                return $date->format(DATE_ATOM);
            }
        }

        if (preg_match('/^\d{8}$/', $value) === 1) {
            $date = DateTimeImmutable::createFromFormat('Ymd', $value, $utc);
            if ($date !== false) {
                return $date->setTime(0, 0)->format(DATE_ATOM);
            }
        }

        try {
            return (new DateTimeImmutable($value))->format(DATE_ATOM);
        } catch (Exception) {
            throw new HttpException('An iCal event contains an invalid date.', 422);
        }
    }
}

