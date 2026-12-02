<?php
// Contrôleur CalendarSync

class CalendarSyncController {
    private $calendarSyncModel;

    public function __construct($pdo) {
        $this->calendarSyncModel = new CalendarSync($pdo);
    }

    public function addCalendar() {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $data = json_decode(file_get_contents('php://input'), true);

        if (!isset($data['url']) || !isset($data['name'])) {
            Response::error('URL et name sont requis', 400);
        }

        // Vérifier que l'URL est valide
        if (!filter_var($data['url'], FILTER_VALIDATE_URL)) {
            Response::error('URL invalide', 400);
        }

        $result = $this->calendarSyncModel->create($_SESSION['user_id'], $data['url'], $data['name']);
        Response::success($result, 'Calendrier ajouté avec succès');
    }

    public function getCalendars() {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $calendars = $this->calendarSyncModel->getByUserId($_SESSION['user_id']);
        Response::success($calendars);
    }

    public function syncCalendar($id) {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $calendar = $this->calendarSyncModel->getById($id, $_SESSION['user_id']);
        if (!$calendar) {
            Response::error('Calendrier non trouvé', 404);
        }

        try {
            $events = ICalendar::parseICalUrl($calendar['url']);
            
            // Nettoyer les anciens événements
            $this->calendarSyncModel->deleteEventsBySyncId($id);
            
            // Ajouter les nouveaux événements
            foreach ($events as $event) {
                if (isset($event['SUMMARY']) && isset($event['DTSTART'])) {
                    $startDate = ICalendar::convertToDateTime($event['DTSTART']);
                    $endDate = isset($event['DTEND']) ? 
                        ICalendar::convertToDateTime($event['DTEND']) : 
                        $startDate;

                    $this->calendarSyncModel->addEvent(
                        $id,
                        $event['SUMMARY'],
                        substr($startDate, 0, 10),
                        strlen($startDate) > 10 ? substr($startDate, 11, 8) : null,
                        strlen($endDate) > 10 ? substr($endDate, 11, 8) : null
                    );
                }
            }

            Response::success(['synced' => count($events)], 'Synchronisation réussie');
        } catch (Exception $e) {
            Response::error('Erreur lors de la synchronisation: ' . $e->getMessage(), 500);
        }
    }

    public function deleteCalendar($id) {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $result = $this->calendarSyncModel->delete($id, $_SESSION['user_id']);
        if ($result) {
            Response::success([], 'Calendrier supprimé');
        } else {
            Response::error('Calendrier non trouvé', 404);
        }
    }

    public function getCalendarEvents($id) {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $calendar = $this->calendarSyncModel->getById($id, $_SESSION['user_id']);
        if (!$calendar) {
            Response::error('Calendrier non trouvé', 404);
        }

        $events = $this->calendarSyncModel->getEventsBySyncId($id);
        Response::success($events);
    }
}
?>
