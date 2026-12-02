<?php
header('Content-Type: application/json');
require_once __DIR__ . '/../config/database.php';
require_once __DIR__ . '/../config/session.php';

$database = new Database();
$db = $database->getConnection();
$method = $_SERVER['REQUEST_METHOD'];

function parseICal($icalContent) {
    $events = [];
    $lines = explode("\n", $icalContent);
    $currentEvent = [];
    
    foreach ($lines as $line) {
        $line = trim($line);
        
        if (strpos($line, 'BEGIN:VEVENT') !== false) {
            $currentEvent = [];
        } elseif (strpos($line, 'END:VEVENT') !== false) {
            if (!empty($currentEvent)) {
                $events[] = $currentEvent;
            }
            $currentEvent = [];
        } elseif (strpos($line, 'SUMMARY:') === 0) {
            $currentEvent['title'] = substr($line, 8);
        } elseif (strpos($line, 'DTSTART:') === 0 || strpos($line, 'DTSTART;') === 0) {
            $dateStr = substr($line, strpos($line, ':') + 1);
            $currentEvent['start'] = parseICalDate($dateStr);
        } elseif (strpos($line, 'DTEND:') === 0 || strpos($line, 'DTEND;') === 0) {
            $dateStr = substr($line, strpos($line, ':') + 1);
            $currentEvent['end'] = parseICalDate($dateStr);
        } elseif (strpos($line, 'DESCRIPTION:') === 0) {
            $currentEvent['description'] = substr($line, 11);
        } elseif (strpos($line, 'LOCATION:') === 0) {
            $currentEvent['location'] = substr($line, 9);
        }
    }
    
    return $events;
}

function parseICalDate($dateStr) {
    // Handle iCal date format (e.g., 20240101T120000Z)
    $year = substr($dateStr, 0, 4);
    $month = substr($dateStr, 4, 2);
    $day = substr($dateStr, 6, 2);
    $hour = substr($dateStr, 9, 2);
    $minute = substr($dateStr, 11, 2);
    $second = substr($dateStr, 13, 2);
    
    return "$year-$month-$day $hour:$minute:$second";
}

if ($method === 'POST') {
    requireLogin();
    $user_id = getCurrentUserId();
    $data = json_decode(file_get_contents('php://input'), true);
    
    $calendar_url = $data['calendar_url'];
    $calendar_name = $data['calendar_name'] ?? 'External Calendar';
    
    // Download iCal file
    $icalContent = @file_get_contents($calendar_url);
    
    if ($icalContent === false) {
        echo json_encode(['success' => false, 'error' => 'Failed to download calendar']);
        exit;
    }
    
    // Parse iCal content
    $events = parseICal($icalContent);
    
    if (empty($events)) {
        echo json_encode(['success' => false, 'error' => 'No events found in calendar']);
        exit;
    }
    
    // Check if calendar already exists
    $stmt = $db->prepare("SELECT id FROM external_calendars WHERE user_id = ? AND calendar_url = ?");
    $stmt->execute([$user_id, $calendar_url]);
    $existingCalendar = $stmt->fetch();
    
    if ($existingCalendar) {
        $calendar_id = $existingCalendar['id'];
        
        // Delete old events
        $stmt = $db->prepare("DELETE FROM calendar_events WHERE calendar_id = ?");
        $stmt->execute([$calendar_id]);
        
        // Update last synced
        $stmt = $db->prepare("UPDATE external_calendars SET last_synced = CURRENT_TIMESTAMP WHERE id = ?");
        $stmt->execute([$calendar_id]);
    } else {
        // Insert new calendar
        $stmt = $db->prepare("
            INSERT INTO external_calendars (user_id, calendar_url, calendar_name, last_synced)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            RETURNING id
        ");
        $stmt->execute([$user_id, $calendar_url, $calendar_name]);
        $calendar_id = $db->lastInsertId();
    }
    
    // Insert events
    $eventStmt = $db->prepare("
        INSERT INTO calendar_events (user_id, calendar_id, event_title, event_start, event_end, event_description, event_location)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ");
    
    foreach ($events as $event) {
        if (isset($event['start']) && isset($event['end'])) {
            $eventStmt->execute([
                $user_id,
                $calendar_id,
                $event['title'] ?? 'No title',
                $event['start'],
                $event['end'],
                $event['description'] ?? null,
                $event['location'] ?? null
            ]);
        }
    }
    
    echo json_encode(['success' => true, 'message' => 'Calendar synced successfully', 'events_count' => count($events)]);

} elseif ($method === 'GET') {
    requireLogin();
    $user_id = getCurrentUserId();
    
    // Get calendars
    $stmt = $db->prepare("SELECT * FROM external_calendars WHERE user_id = ? ORDER BY created_at DESC");
    $stmt->execute([$user_id]);
    $calendars = $stmt->fetchAll();
    
    // Get events
    $stmt = $db->prepare("
        SELECT ce.*, ec.calendar_name 
        FROM calendar_events ce
        JOIN external_calendars ec ON ce.calendar_id = ec.id
        WHERE ce.user_id = ?
        ORDER BY ce.event_start DESC
    ");
    $stmt->execute([$user_id]);
    $events = $stmt->fetchAll();
    
    echo json_encode(['success' => true, 'calendars' => $calendars, 'events' => $events]);

} elseif ($method === 'DELETE') {
    requireLogin();
    $user_id = getCurrentUserId();
    $calendar_id = $_GET['id'];
    
    // Check if calendar belongs to user
    $stmt = $db->prepare("SELECT user_id FROM external_calendars WHERE id = ?");
    $stmt->execute([$calendar_id]);
    $calendar = $stmt->fetch();
    
    if (!$calendar || $calendar['user_id'] != $user_id) {
        echo json_encode(['success' => false, 'error' => 'Unauthorized or calendar not found']);
        exit;
    }
    
    // Delete events first
    $stmt = $db->prepare("DELETE FROM calendar_events WHERE calendar_id = ?");
    $stmt->execute([$calendar_id]);
    
    // Delete calendar
    $stmt = $db->prepare("DELETE FROM external_calendars WHERE id = ?");
    $stmt->execute([$calendar_id]);
    
    echo json_encode(['success' => true, 'message' => 'Calendar deleted successfully']);
}
?>
