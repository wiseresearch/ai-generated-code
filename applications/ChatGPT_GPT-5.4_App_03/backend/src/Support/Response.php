<?php

declare(strict_types=1);

namespace App\Support;

final class Response
{
    public static function cors(): void
    {
        $frontendUrl = env_value('FRONTEND_URL', 'http://localhost:5173') ?? 'http://localhost:5173';
        $allowedOrigins = array_unique([
            $frontendUrl,
            'http://localhost:5173',
            'http://127.0.0.1:5173',
        ]);
        $origin = $_SERVER['HTTP_ORIGIN'] ?? $frontendUrl;

        header('Access-Control-Allow-Origin: ' . (in_array($origin, $allowedOrigins, true) ? $origin : $frontendUrl));
        header('Access-Control-Allow-Credentials: true');
        header('Access-Control-Allow-Headers: Content-Type');
        header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
    }

    public static function json(array $data, int $status = 200): void
    {
        http_response_code($status);
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode($data, JSON_UNESCAPED_SLASHES);
    }
}
