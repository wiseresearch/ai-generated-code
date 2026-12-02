<?php

declare(strict_types=1);

namespace App;

final class Config
{
    public static function dbDsn(): string
    {
        $host = getenv('DB_HOST') ?: 'localhost';
        $port = getenv('DB_PORT') ?: '5432';
        $name = getenv('DB_NAME') ?: 'meeting_rooms';

        return "pgsql:host={$host};port={$port};dbname={$name}";
    }

    public static function dbUser(): string
    {
        return getenv('DB_USER') ?: 'meeting_user';
    }

    public static function dbPassword(): string
    {
        return getenv('DB_PASSWORD') ?: 'meeting_password';
    }
}

