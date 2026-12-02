<?php

declare(strict_types=1);

namespace App;

final class Request
{
    public function json(): array
    {
        $raw = file_get_contents('php://input') ?: '';
        if ($raw === '') {
            return [];
        }

        $data = json_decode($raw, true);
        if (!is_array($data)) {
            Response::json(['error' => 'JSON invalide.'], 400);
        }

        return $data;
    }
}

