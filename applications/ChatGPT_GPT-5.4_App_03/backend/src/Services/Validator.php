<?php

declare(strict_types=1);

namespace App\Services;

use App\Support\HttpException;
use DateTimeImmutable;
use Exception;

final class Validator
{
    public static function requiredString(mixed $value, string $field): string
    {
        if (!is_string($value) || trim($value) === '') {
            throw new HttpException("Field '{$field}' is required.", 422);
        }

        return trim($value);
    }

    public static function email(mixed $value): string
    {
        $email = self::requiredString($value, 'email');

        if (!filter_var($email, FILTER_VALIDATE_EMAIL)) {
            throw new HttpException('Invalid email address.', 422);
        }

        return strtolower($email);
    }

    public static function datetime(mixed $value, string $field): string
    {
        $string = self::requiredString($value, $field);
        try {
            $date = new DateTimeImmutable($string);
        } catch (Exception) {
            throw new HttpException("Field '{$field}' must be a valid ISO date.", 422);
        }

        return $date->format(DATE_ATOM);
    }

    public static function url(mixed $value, string $field): string
    {
        $url = self::requiredString($value, $field);

        if (!filter_var($url, FILTER_VALIDATE_URL)) {
            throw new HttpException("Field '{$field}' must be a valid URL.", 422);
        }

        return $url;
    }
}
