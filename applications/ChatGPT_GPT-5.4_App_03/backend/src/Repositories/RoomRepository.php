<?php

declare(strict_types=1);

namespace App\Repositories;

use App\Support\Database;
use PDO;

final class RoomRepository
{
    private PDO $db;

    public function __construct()
    {
        $this->db = Database::connection();
    }

    public function availableBetween(string $startAt, string $endAt): array
    {
        $statement = $this->db->prepare(
            'SELECT r.*
             FROM rooms r
             WHERE NOT EXISTS (
                 SELECT 1
                 FROM reservations rs
                 WHERE rs.room_id = r.id
                   AND rs.start_at < :end_at
                   AND rs.end_at > :start_at
             )
             ORDER BY r.capacity ASC, r.name ASC'
        );

        $statement->execute([
            'start_at' => $startAt,
            'end_at' => $endAt,
        ]);

        return $statement->fetchAll();
    }
}
