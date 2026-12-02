<?php
// Modèle Room

class Room {
    private $pdo;

    public function __construct($pdo) {
        $this->pdo = $pdo;
    }

    public function getAll() {
        $stmt = $this->pdo->query('SELECT * FROM rooms ORDER BY name');
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public function getById($id) {
        $stmt = $this->pdo->prepare('SELECT * FROM rooms WHERE id = :id');
        $stmt->execute([':id' => $id]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function getAvailable($date, $startTime = null, $endTime = null) {
        $query = 'SELECT r.* FROM rooms r 
                  WHERE r.id NOT IN (
                    SELECT DISTINCT room_id FROM reservations 
                    WHERE DATE(reservation_date) = :date
                    AND status = \'confirmed\'
        ';
        
        if ($startTime && $endTime) {
            $query .= ' AND (
                (start_time <= :startTime AND end_time > :startTime) OR
                (start_time < :endTime AND end_time >= :endTime) OR
                (start_time >= :startTime AND end_time <= :endTime)
            )';
        }
        
        $query .= ') ORDER BY name';
        
        $params = [':date' => $date];
        if ($startTime && $endTime) {
            $params[':startTime'] = $startTime;
            $params[':endTime'] = $endTime;
        }

        $stmt = $this->pdo->prepare($query);
        $stmt->execute($params);
        return $stmt->fetchAll(PDO::FETCH_ASSOC);
    }

    public function create($name, $capacity, $location, $price) {
        $stmt = $this->pdo->prepare('
            INSERT INTO rooms (name, capacity, location, price_per_hour)
            VALUES (:name, :capacity, :location, :price)
            RETURNING id
        ');
        $stmt->execute([
            ':name' => $name,
            ':capacity' => $capacity,
            ':location' => $location,
            ':price' => $price
        ]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }
}
?>
