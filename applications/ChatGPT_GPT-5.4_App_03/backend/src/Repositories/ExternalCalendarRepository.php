<?php

declare(strict_types=1);

namespace App\Repositories;

use App\Support\Database;
use PDO;

final class ExternalCalendarRepository
{
    private PDO $db;

    public function __construct()
    {
        $this->db = Database::connection();
    }

    public function upsertCalendar(string $userId, string $sourceUrl): array
    {
        $statement = $this->db->prepare(
            'INSERT INTO external_calendars (user_id, source_url, last_synced_at)
             VALUES (:user_id, :source_url, NOW())
             ON CONFLICT (user_id) DO UPDATE SET
                source_url = EXCLUDED.source_url,
                last_synced_at = NOW()
             RETURNING id, user_id, source_url, last_synced_at'
        );
        $statement->execute([
            'user_id' => $userId,
            'source_url' => $sourceUrl,
        ]);

        return $statement->fetch();
    }

    public function findByUserId(string $userId): ?array
    {
        $statement = $this->db->prepare(
            'SELECT id, user_id, source_url, last_synced_at
             FROM external_calendars
             WHERE user_id = :user_id
             LIMIT 1'
        );
        $statement->execute(['user_id' => $userId]);
        $result = $statement->fetch();

        return $result ?: null;
    }

    public function replaceEvents(string $calendarId, array $events): void
    {
        $this->db->beginTransaction();

        $delete = $this->db->prepare('DELETE FROM external_events WHERE calendar_id = :calendar_id');
        $delete->execute(['calendar_id' => $calendarId]);

        $insert = $this->db->prepare(
            'INSERT INTO external_events (calendar_id, external_uid, title, start_at, end_at, raw_payload, updated_at)
             VALUES (:calendar_id, :external_uid, :title, :start_at, :end_at, :raw_payload, NOW())'
        );

        foreach ($events as $event) {
            $insert->execute([
                'calendar_id' => $calendarId,
                'external_uid' => $event['uid'],
                'title' => $event['title'],
                'start_at' => $event['start_at'],
                'end_at' => $event['end_at'],
                'raw_payload' => json_encode($event, JSON_UNESCAPED_SLASHES),
            ]);
        }

        $this->db->commit();
    }

    public function listEventsForUser(string $userId): array
    {
        $statement = $this->db->prepare(
            'SELECT e.id, e.external_uid, e.title, e.start_at, e.end_at
             FROM external_events e
             INNER JOIN external_calendars c ON c.id = e.calendar_id
             WHERE c.user_id = :user_id
             ORDER BY e.start_at ASC'
        );
        $statement->execute(['user_id' => $userId]);

        return $statement->fetchAll();
    }
}
