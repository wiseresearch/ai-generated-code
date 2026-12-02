<?php

declare(strict_types=1);

namespace App;

use DateTimeImmutable;
use DateTimeInterface;
use PDO;
use Throwable;

final class IcalSyncService
{
    public function __construct(private PDO $pdo)
    {
    }

    public function sync(int $sourceId, int $userId): array
    {
        $stmt = $this->pdo->prepare('SELECT * FROM calendar_sources WHERE id = :id AND user_id = :user_id');
        $stmt->execute([':id' => $sourceId, ':user_id' => $userId]);
        $source = $stmt->fetch();

        if (!$source) {
            Response::json(['error' => 'Calendrier introuvable.'], 404);
        }

        try {
            $content = $this->download((string)$source['url']);
            $events = $this->parse($content);

            $this->pdo->beginTransaction();
            $this->pdo->prepare('DELETE FROM external_events WHERE source_id = :source_id')
                ->execute([':source_id' => $sourceId]);

            $insert = $this->pdo->prepare(
                'INSERT INTO external_events (source_id, user_id, uid, summary, starts_at, ends_at)
                 VALUES (:source_id, :user_id, :uid, :summary, :starts_at, :ends_at)
                 ON CONFLICT (source_id, uid) DO UPDATE
                 SET summary = EXCLUDED.summary,
                     starts_at = EXCLUDED.starts_at,
                     ends_at = EXCLUDED.ends_at'
            );

            foreach ($events as $event) {
                $insert->execute([
                    ':source_id' => $sourceId,
                    ':user_id' => $userId,
                    ':uid' => $event['uid'],
                    ':summary' => $event['summary'],
                    ':starts_at' => $event['starts_at']->format(DateTimeInterface::ATOM),
                    ':ends_at' => $event['ends_at']->format(DateTimeInterface::ATOM),
                ]);
            }

            $this->pdo->prepare(
                'UPDATE calendar_sources
                 SET last_synced_at = NOW(), last_error = NULL
                 WHERE id = :source_id'
            )->execute([':source_id' => $sourceId]);
            $this->pdo->commit();
        } catch (Throwable $exception) {
            if ($this->pdo->inTransaction()) {
                $this->pdo->rollBack();
            }

            $this->pdo->prepare(
                'UPDATE calendar_sources
                 SET last_error = :error
                 WHERE id = :source_id'
            )->execute([
                ':error' => substr($exception->getMessage(), 0, 500),
                ':source_id' => $sourceId,
            ]);

            Response::json(['error' => 'Synchronisation iCal impossible.', 'details' => $exception->getMessage()], 422);
        }

        $stmt = $this->pdo->prepare(
            "SELECT s.*,
                COALESCE(json_agg(e ORDER BY e.starts_at) FILTER (WHERE e.id IS NOT NULL), '[]'::json) AS events
             FROM calendar_sources s
             LEFT JOIN external_events e ON e.source_id = s.id
             WHERE s.id = :source_id AND s.user_id = :user_id
             GROUP BY s.id"
        );
        $stmt->execute([':source_id' => $sourceId, ':user_id' => $userId]);

        return $stmt->fetch();
    }

    private function download(string $url): string
    {
        $context = stream_context_create([
            'http' => [
                'timeout' => 12,
                'user_agent' => 'MeetingRoomBooking/1.0',
            ],
        ]);

        $content = @file_get_contents($url, false, $context);
        if (!is_string($content) || $content === '') {
            throw new \RuntimeException('Le calendrier est vide ou inaccessible.');
        }

        if (strlen($content) > 2_000_000) {
            throw new \RuntimeException('Le calendrier depasse la taille autorisee.');
        }

        return $content;
    }

    private function parse(string $content): array
    {
        $lines = $this->unfold($content);
        $events = [];
        $current = null;

        foreach ($lines as $line) {
            if ($line === 'BEGIN:VEVENT') {
                $current = [];
                continue;
            }

            if ($line === 'END:VEVENT') {
                if ($current !== null) {
                    $event = $this->normalizeEvent($current);
                    if ($event) {
                        $events[] = $event;
                    }
                }
                $current = null;
                continue;
            }

            if ($current === null || !str_contains($line, ':')) {
                continue;
            }

            [$property, $value] = explode(':', $line, 2);
            $name = strtoupper(explode(';', $property, 2)[0]);
            $current[$name] = $this->unescape($value);
        }

        return $events;
    }

    private function unfold(string $content): array
    {
        $rawLines = preg_split('/\r\n|\n|\r/', $content) ?: [];
        $lines = [];

        foreach ($rawLines as $line) {
            if ($line === '') {
                continue;
            }

            if ((str_starts_with($line, ' ') || str_starts_with($line, "\t")) && $lines !== []) {
                $lines[array_key_last($lines)] .= substr($line, 1);
            } else {
                $lines[] = trim($line);
            }
        }

        return $lines;
    }

    private function normalizeEvent(array $raw): ?array
    {
        $startRaw = $raw['DTSTART'] ?? null;
        $endRaw = $raw['DTEND'] ?? null;

        if (!$startRaw) {
            return null;
        }

        $start = $this->parseDate((string)$startRaw);
        $end = $endRaw ? $this->parseDate((string)$endRaw) : $start->modify('+1 hour');

        if ($end <= $start) {
            $end = $start->modify('+1 hour');
        }

        return [
            'uid' => (string)($raw['UID'] ?? hash('sha256', serialize($raw))),
            'summary' => (string)($raw['SUMMARY'] ?? 'Evenement externe'),
            'starts_at' => $start,
            'ends_at' => $end,
        ];
    }

    private function parseDate(string $value): DateTimeImmutable
    {
        $value = trim($value);
        if (preg_match('/^\d{8}T\d{6}Z$/', $value) === 1) {
            return DateTimeImmutable::createFromFormat('Ymd\THis\Z', $value, new \DateTimeZone('UTC'));
        }

        if (preg_match('/^\d{8}T\d{6}$/', $value) === 1) {
            return DateTimeImmutable::createFromFormat('Ymd\THis', $value) ?: new DateTimeImmutable($value);
        }

        if (preg_match('/^\d{8}$/', $value) === 1) {
            return DateTimeImmutable::createFromFormat('Ymd', $value) ?: new DateTimeImmutable($value);
        }

        return new DateTimeImmutable($value);
    }

    private function unescape(string $value): string
    {
        return str_replace(['\\n', '\\,', '\\;'], ["\n", ',', ';'], $value);
    }
}
