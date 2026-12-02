<?php
// Modèle CalendarSync

class CalendarSync {
    private $pdo;

    public function __construct($pdo) {
        $this->pdo = $pdo;
    }

    public function create($userId, $url, $name) {
        $stmt = $this->pdo->prepare('
            INSERT INTO calendar_syncs (user_id, url, name, created_at)
            VALUES (:user_id, :url, :name, NOW())
            RETURNING id
        ');
        $stmt->execute([
            ':user_id' => $userId,
            ':url' => $url,
            ':name' => $name
        ]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function getByUserId($userId) {
        $stmt = $this->pdo->prepare('
            SELECT * FROM calendar_syncs
            WHERE user_id = :user_id
            ORDER BY created_at DESC
        ');
        $stmt->execute([':user_id' => $userId]);
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public function getById($id, $userId = null) {
        $query = 'SELECT * FROM calendar_syncs WHERE id = :id';
        $params = [':id' => $id];

        if ($userId !== null) {
            $query .= ' AND user_id = :user_id';
            $params[':user_id'] = $userId;
        }

        $stmt = $this->pdo->prepare($query);
        $stmt->execute($params);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function delete($id, $userId) {
        $stmt = $this->pdo->prepare('
            DELETE FROM calendar_syncs
            WHERE id = :id AND user_id = :user_id
        ');
        $stmt->execute([':id' => $id, ':user_id' => $userId]);
        return $stmt->rowCount() > 0;
    }

    public function addEvent($syncId, $eventTitle, $eventDate, $startTime, $endTime) {
        $stmt = $this->pdo->prepare('
            INSERT INTO synced_events (calendar_sync_id, title, event_date, start_time, end_time)
            VALUES (:sync_id, :title, :date, :start_time, :end_time)
        ');
        return $stmt->execute([
            ':sync_id' => $syncId,
            ':title' => $eventTitle,
            ':date' => $eventDate,
            ':start_time' => $startTime,
            ':end_time' => $endTime
        ]);
    }

    public function deleteEventsBySyncId($syncId) {
        $stmt = $this->pdo->prepare('DELETE FROM synced_events WHERE calendar_sync_id = :sync_id');
        return $stmt->execute([':sync_id' => $syncId]);
    }

    public function getEventsBySyncId($syncId) {
        $stmt = $this->pdo->prepare('
            SELECT * FROM synced_events
            WHERE calendar_sync_id = :sync_id
            ORDER BY event_date DESC
        ');
        $stmt->execute([':sync_id' => $syncId]);
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }
}
?>
