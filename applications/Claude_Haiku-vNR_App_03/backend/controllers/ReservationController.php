<?php
// Contrôleur Reservation

class ReservationController {
    private $reservationModel;

    public function __construct($pdo) {
        $this->reservationModel = new Reservation($pdo);
    }

    public function create() {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $data = json_decode(file_get_contents('php://input'), true);

        if (!isset($data['room_id']) || !isset($data['date']) || 
            !isset($data['start_time']) || !isset($data['end_time'])) {
            Response::error('Tous les champs sont requis', 400);
        }

        if ($this->reservationModel->checkConflict($data['room_id'], $data['date'], $data['start_time'], $data['end_time'])) {
            Response::error('Conflit de réservation', 409);
        }

        $result = $this->reservationModel->create(
            $_SESSION['user_id'],
            $data['room_id'],
            $data['date'],
            $data['start_time'],
            $data['end_time']
        );

        Response::success($result, 'Réservation créée avec succès');
    }

    public function getUserReservations() {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $reservations = $this->reservationModel->getByUserId($_SESSION['user_id']);
        Response::success($reservations, 'Réservations récupérées');
    }

    public function cancel($id) {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $result = $this->reservationModel->cancel($id, $_SESSION['user_id']);
        if ($result) {
            Response::success([], 'Réservation annulée');
        } else {
            Response::error('Réservation non trouvée', 404);
        }
    }

    public function getById($id) {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $reservation = $this->reservationModel->getById($id, $_SESSION['user_id']);
        if (!$reservation) {
            Response::error('Réservation non trouvée', 404);
        }
        Response::success($reservation);
    }
}
?>
