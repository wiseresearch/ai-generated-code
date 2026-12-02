<?php
// Modèle Reservation

class Reservation {
    private $pdo;

    public function __construct($pdo) {
        $this->pdo = $pdo;
    }

    public function create($userId, $roomId, $date, $startTime, $endTime) {
        $stmt = $this->pdo->prepare('
            INSERT INTO reservations (user_id, room_id, reservation_date, start_time, end_time, status, created_at)
            VALUES (:user_id, :room_id, :date, :start_time, :end_time, \'confirmed\', NOW())
            RETURNING id
        ');
        $stmt->execute([
            ':user_id' => $userId,
            ':room_id' => $roomId,
            ':date' => $date,
            ':start_time' => $startTime,
            ':end_time' => $endTime
        ]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function getById($id, $userId = null) {
        $query = 'SELECT * FROM reservations WHERE id = :id';
        $params = [':id' => $id];

        if ($userId !== null) {
            $query .= ' AND user_id = :user_id';
            $params[':user_id'] = $userId;
        }

        $stmt = $this->pdo->prepare($query);
        $stmt->execute($params);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function getByUserId($userId) {
        $stmt = $this->pdo->prepare('
            SELECT r.*, rm.name as room_name, rm.location
            FROM reservations r
            JOIN rooms rm ON r.room_id = rm.id
            WHERE r.user_id = :user_id
            ORDER BY r.reservation_date DESC
        ');
        $stmt->execute([':user_id' => $userId]);
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public function cancel($id, $userId) {
        $stmt = $this->pdo->prepare('
            UPDATE reservations
            SET status = \'cancelled\'
            WHERE id = :id AND user_id = :user_id
        ');
        $stmt->execute([':id' => $id, ':user_id' => $userId]);
        return $stmt->rowCount() > 0;
    }

    public function checkConflict($roomId, $date, $startTime, $endTime) {
        $stmt = $this->pdo->prepare('
            SELECT COUNT(*) FROM reservations
            WHERE room_id = :room_id
            AND DATE(reservation_date) = :date
            AND status = \'confirmed\'
            AND (
                (start_time < :end_time AND end_time > :start_time)
            )
        ');
        $stmt->execute([
            ':room_id' => $roomId,
            ':date' => $date,
            ':start_time' => $startTime,
            ':end_time' => $endTime
        ]);
        return $stmt->fetchColumn() > 0;
    }
}
?>
