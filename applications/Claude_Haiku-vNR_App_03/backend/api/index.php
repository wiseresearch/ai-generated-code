<?php
// Routeur principal de l'API

require_once '../config/cors.php';
require_once '../config/session.php';
require_once '../config/database.php';
require_once '../utils/Response.php';
require_once '../utils/ICalendar.php';
require_once '../models/User.php';
require_once '../models/Room.php';
require_once '../models/Reservation.php';
require_once '../models/CalendarSync.php';
require_once '../controllers/UserController.php';
require_once '../controllers/RoomController.php';
require_once '../controllers/ReservationController.php';
require_once '../controllers/CalendarSyncController.php';

$method = $_SERVER['REQUEST_METHOD'];
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$path = str_replace('/api/', '', $path);
$segments = explode('/', trim($path, '/'));

// Routes
if (empty($segments[0])) {
    Response::json(['message' => 'API de Réservation de Salles'], 200);
}

// USER ROUTES
if ($segments[0] === 'auth') {
    $userController = new UserController($pdo);
    
    if ($segments[1] === 'register' && $method === 'POST') {
        $userController->register();
    } elseif ($segments[1] === 'login' && $method === 'POST') {
        $userController->login();
    } elseif ($segments[1] === 'logout' && $method === 'POST') {
        $userController->logout();
    } elseif ($segments[1] === 'profile' && $method === 'GET') {
        $userController->getProfile();
    } elseif ($segments[1] === 'update-billing' && $method === 'PUT') {
        $userController->updateBilling();
    }
}

// ROOM ROUTES
if ($segments[0] === 'rooms') {
    $roomController = new RoomController($pdo);
    
    if ($method === 'GET') {
        if (count($segments) === 1) {
            $roomController->getAll();
        } elseif (count($segments) === 2) {
            $roomController->getById($segments[1]);
        }
    } elseif ($segments[1] === 'available' && $method === 'POST') {
        $roomController->getAvailable();
    }
}

// RESERVATION ROUTES
if ($segments[0] === 'reservations') {
    $reservationController = new ReservationController($pdo);
    
    if ($segments[1] === 'create' && $method === 'POST') {
        $reservationController->create();
    } elseif ($segments[1] === 'my-reservations' && $method === 'GET') {
        $reservationController->getUserReservations();
    } elseif ($segments[1] === 'cancel' && $method === 'POST') {
        $id = $segments[2] ?? null;
        $reservationController->cancel($id);
    } elseif ($method === 'GET' && count($segments) === 2) {
        $reservationController->getById($segments[1]);
    }
}

// CALENDAR SYNC ROUTES
if ($segments[0] === 'calendar') {
    $calendarController = new CalendarSyncController($pdo);
    
    if ($segments[1] === 'add' && $method === 'POST') {
        $calendarController->addCalendar();
    } elseif ($segments[1] === 'list' && $method === 'GET') {
        $calendarController->getCalendars();
    } elseif ($segments[1] === 'sync' && $method === 'POST') {
        $id = $segments[2] ?? null;
        $calendarController->syncCalendar($id);
    } elseif ($segments[1] === 'delete' && $method === 'DELETE') {
        $id = $segments[2] ?? null;
        $calendarController->deleteCalendar($id);
    } elseif ($segments[1] === 'events' && $method === 'GET') {
        $id = $segments[2] ?? null;
        $calendarController->getCalendarEvents($id);
    }
}

Response::error('Route non trouvée', 404);
?>
