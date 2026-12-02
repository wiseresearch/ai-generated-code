<?php
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization");

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit;
}

$request_uri = $_SERVER['REQUEST_URI'];
$path = parse_url($request_uri, PHP_URL_PATH);

// Remove /backend from path if present
$path = str_replace('/backend', '', $path);

// Route to appropriate API file
switch ($path) {
    case '/api/auth':
        require_once 'api/auth.php';
        break;
    case '/api/rooms':
        require_once 'api/rooms.php';
        break;
    case '/api/reservations':
        require_once 'api/reservations.php';
        break;
    case '/api/billing':
        require_once 'api/billing.php';
        break;
    case '/api/calendar':
        require_once 'api/calendar.php';
        break;
    default:
        header('Content-Type: application/json');
        echo json_encode(['error' => 'Endpoint not found']);
        break;
}
?>
