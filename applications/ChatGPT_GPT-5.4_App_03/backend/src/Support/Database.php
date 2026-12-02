<?php

declare(strict_types=1);

namespace App\Support;

use PDO;

final class Database
{
    private static ?PDO $pdo = null;

    public static function connection(): PDO
    {
        if (self::$pdo instanceof PDO) {
            return self::$pdo;
        }

        $dsn = sprintf(
            'pgsql:host=%s;port=%s;dbname=%s',
            env_value('DB_HOST', '127.0.0.1'),
            env_value('DB_PORT', '5432'),
            env_value('DB_NAME', 'meeting_platform')
        );

        self::$pdo = new PDO(
            $dsn,
            env_value('DB_USER', 'postgres') ?? 'postgres',
            env_value('DB_PASSWORD', '') ?? '',
            [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
            ]
        );

        return self::$pdo;
    }
}

