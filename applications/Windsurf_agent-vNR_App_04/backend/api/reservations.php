<?php
header('Content-Type: application/json');
require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../config/session.php';

$database = new Database();
$db = $database->getConnection();
$method = $_SERVER['REQUEST_METHOD'];

if ($method === 'POST') {
    requireLogin();
    $data = json_decode(file_get_contents('php://input'), true);
    
    $user_id = getCurrentUserId();
    $room_id = $data['room_id'];
    $start_time = $data['start_time'];
    $end_time = $data['end_time'];
    
    // Check if room is available
    $stmt = $db->prepare("
        SELECT COUNT(*) as count 
        FROM reservations 
        WHERE room_id = ? 
        AND status = 'confirmed'
        AND (start_time < ? AND end_time > ?)
    ");
    $stmt->execute([$room_id, $end_time, $start_time]);
    $result = $stmt->fetch();
    
    if ($result['count'] > 0) {
        echo json_encode(['success' => false, 'error' => 'Room is not available for this time slot']);
        exit;
    }
    
    // Get room hourly rate
    $stmt = $db->prepare("SELECT hourly_rate FROM rooms WHERE id = ?");
    $stmt->execute([$room_id]);
    $room = $stmt->fetch();
    
    // Calculate total price
    $start = new DateTime($start_time);
    $end = new DateTime($end_time);
    $hours = ($end->getTimestamp() - $start->getTimestamp()) / 3600;
    $total_price = $hours * $room['hourly_rate'];
    
    // Create reservation
    $stmt = $db->prepare("
        INSERT INTO reservations (user_id, room_id, start_time, end_time, total_price)
        VALUES (?, ?, ?, ?, ?)
    ");
    
    try {
        $stmt->execute([$user_id, $room_id, $start_time, $end_time, $total_price]);
        echo json_encode(['success' => true, 'message' => 'Reservation created successfully']);
    } catch (PDOException $e) {
        echo json_encode(['success' => false, 'error' => 'Failed to create reservation']);
    }

} elseif ($method === 'GET') {
    requireLogin();
    $user_id = getCurrentUserId();
    
    $stmt = $db->prepare("
        SELECT r.*, rm.name as room_name, rm.location, rm.capacity, rm.hourly_rate
        FROM reservations r
        JOIN rooms rm ON r.room_id = rm.id
        WHERE r.user_id = ?
        ORDER BY r.start_time DESC
    ");
    $stmt->execute([$user_id]);
    $reservations = $stmt->fetchAll();
    
    echo json_encode(['success' => true, 'reservations' => $reservations]);

} elseif ($method === 'DELETE') {
    requireLogin();
    $user_id = getCurrentUserId();
    $reservation_id = $_GET['id'];
    
    // Check if reservation belongs to user
    $stmt = $db->prepare("SELECT user_id FROM reservations WHERE id = ?");
    $stmt->execute([$reservation_id]);
    $reservation = $stmt->fetch();
    
    if (!$reservation || $reservation['user_id'] != $user_id) {
        echo json_encode(['success' => false, 'error' => 'Unauthorized or reservation not found']);
        exit;
    }
    
    $stmt = $db->prepare("DELETE FROM reservations WHERE id = ?");
    $stmt->execute([$reservation_id]);
    
    echo json_encode(['success' => true, 'message' => 'Reservation cancelled successfully']);
}
?>
