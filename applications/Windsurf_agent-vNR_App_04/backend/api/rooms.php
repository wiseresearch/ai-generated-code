<?php
header('Content-Type: application/json');
require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../config/session.php';

$database = new Database();
$db = $database->getConnection();
$method = $_SERVER['REQUEST_METHOD'];

function normalizeRoom($room) {
    if (!$room) return $room;

    $room['amenities'] = isset($room['amenities'])
        ? json_decode($room['amenities'], true)
        : [];

    return $room;
}

if ($method === 'GET' && isset($_GET['id'])) {
    $stmt = $db->prepare("SELECT id, name, capacity, location, description, hourly_rate, array_to_json(amenities) as amenities, image_url FROM rooms WHERE id = ?");
    $stmt->execute([$_GET['id']]);
    $room = normalizeRoom($stmt->fetch());
    
    if ($room) {
        echo json_encode(['success' => true, 'room' => $room]);
    } else {
        echo json_encode(['success' => false, 'error' => 'Room not found']);
    }
} elseif ($method === 'GET') {
    $start_date = $_GET['start_date'] ?? null;
    $end_date = $_GET['end_date'] ?? null;
    $capacity = $_GET['capacity'] ?? null;

    $query = "SELECT id, name, capacity, location, description, hourly_rate, array_to_json(amenities) as amenities, image_url FROM rooms WHERE 1=1";
    $params = [];

    if ($capacity) {
        $query .= " AND capacity >= ?";
        $params[] = $capacity;
    }

    $stmt = $db->prepare($query);
    $stmt->execute($params);
    $rooms = array_map('normalizeRoom', $stmt->fetchAll());

    // Filter rooms by availability if dates are provided
    if ($start_date && $end_date) {
        $start = new DateTime($start_date);
        $end = new DateTime($end_date);
        
        foreach ($rooms as $key => $room) {
            $stmt = $db->prepare("
                SELECT COUNT(*) as count 
                FROM reservations 
                WHERE room_id = ? 
                AND status = 'confirmed'
                AND (start_time < ? AND end_time > ?)
            ");
            $stmt->execute([$room['id'], $end->format('Y-m-d H:i:s'), $start->format('Y-m-d H:i:s')]);
            $result = $stmt->fetch();
            
            if ($result['count'] > 0) {
                $rooms[$key]['available'] = false;
            } else {
                $rooms[$key]['available'] = true;
            }
        }
    } else {
        foreach ($rooms as &$room) {
            $room['available'] = true;
        }
    }

    echo json_encode(['success' => true, 'rooms' => $rooms]);
}
?>
