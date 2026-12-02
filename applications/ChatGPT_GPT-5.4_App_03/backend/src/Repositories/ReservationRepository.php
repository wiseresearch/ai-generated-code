<?php

declare(strict_types=1);

namespace App\Repositories;

use App\Support\Database;
use PDO;

final class ReservationRepository
{
    private PDO $db;

    public function __construct()
    {
        $this->db = Database::connection();
    }

    public function create(string $userId, string $roomId, string $startAt, string $endAt): array
    {
        $statement = $this->db->prepare(
            'INSERT INTO reservations (user_id, room_id, start_at, end_at)
             VALUES (:user_id, :room_id, :start_at, :end_at)
             RETURNING id, user_id, room_id, start_at, end_at, created_at'
        );

        $statement->execute([
            'user_id' => $userId,
            'room_id' => $roomId,
            'start_at' => $startAt,
            'end_at' => $endAt,
        ]);

        return $statement->fetch();
    }

    public function hasConflict(string $roomId, string $startAt, string $endAt): bool
    {
        $statement = $this->db->prepare(
            'SELECT 1
             FROM reservations
             WHERE room_id = :room_id
               AND start_at < :end_at
               AND end_at > :start_at
             LIMIT 1'
        );

        $statement->execute([
            'room_id' => $roomId,
            'start_at' => $startAt,
            'end_at' => $endAt,
        ]);

        return (bool) $statement->fetchColumn();
    }

    public function findMine(string $userId): array
    {
        $statement = $this->db->prepare(
            'SELECT rs.id, rs.start_at, rs.end_at, rs.created_at, r.name AS room_name, r.location
             FROM reservations rs
             INNER JOIN rooms r ON r.id = rs.room_id
             WHERE rs.user_id = :user_id
             ORDER BY rs.start_at ASC'
        );
        $statement->execute(['user_id' => $userId]);

        return $statement->fetchAll();
    }

    public function findOwned(string $reservationId, string $userId): ?array
    {
        $statement = $this->db->prepare(
            'SELECT * FROM reservations WHERE id = :id AND user_id = :user_id LIMIT 1'
        );
        $statement->execute([
            'id' => $reservationId,
            'user_id' => $userId,
        ]);

        $result = $statement->fetch();
        return $result ?: null;
    }

    public function delete(string $reservationId): void
    {
        $statement = $this->db->prepare('DELETE FROM reservations WHERE id = :id');
        $statement->execute(['id' => $reservationId]);
    }
}
