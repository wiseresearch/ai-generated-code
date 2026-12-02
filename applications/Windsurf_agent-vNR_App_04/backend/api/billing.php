<?php
header('Content-Type: application/json');
require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../config/session.php';

$database = new Database();
$db = $database->getConnection();
$method = $_SERVER['REQUEST_METHOD'];

if ($method === 'GET') {
    requireLogin();
    $user_id = getCurrentUserId();
    
    $stmt = $db->prepare("SELECT * FROM billing_info WHERE user_id = ?");
    $stmt->execute([$user_id]);
    $billing = $stmt->fetch();
    
    if ($billing) {
        // Mask sensitive data
        $billing['card_number'] = str_repeat('*', strlen($billing['card_number']) - 4) . substr($billing['card_number'], -4);
        $billing['card_cvv'] = '***';
        echo json_encode(['success' => true, 'billing' => $billing]);
    } else {
        echo json_encode(['success' => true, 'billing' => null]);
    }

} elseif ($method === 'POST') {
    requireLogin();
    $user_id = getCurrentUserId();
    $data = json_decode(file_get_contents('php://input'), true);
    
    $full_name = $data['full_name'];
    $address = $data['address'];
    $card_number = $data['card_number'];
    $card_expiry = $data['card_expiry'];
    $card_cvv = $data['card_cvv'];
    
    // Check if billing info exists
    $stmt = $db->prepare("SELECT id FROM billing_info WHERE user_id = ?");
    $stmt->execute([$user_id]);
    $existing = $stmt->fetch();
    
    if ($existing) {
        // Update
        $stmt = $db->prepare("
            UPDATE billing_info 
            SET full_name = ?, address = ?, card_number = ?, card_expiry = ?, card_cvv = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        ");
        $stmt->execute([$full_name, $address, $card_number, $card_expiry, $card_cvv, $user_id]);
    } else {
        // Insert
        $stmt = $db->prepare("
            INSERT INTO billing_info (user_id, full_name, address, card_number, card_expiry, card_cvv)
            VALUES (?, ?, ?, ?, ?, ?)
        ");
        $stmt->execute([$user_id, $full_name, $address, $card_number, $card_expiry, $card_cvv]);
    }
    
    echo json_encode(['success' => true, 'message' => 'Billing information updated successfully']);
}
?>
