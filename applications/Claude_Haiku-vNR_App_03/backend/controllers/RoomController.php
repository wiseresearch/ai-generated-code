<?php
// Contrôleur Room

class RoomController {
    private $roomModel;

    public function __construct($pdo) {
        $this->roomModel = new Room($pdo);
    }

    public function getAll() {
        $rooms = $this->roomModel->getAll();
        Response::success($rooms, 'Salles récupérées');
    }

    public function getAvailable() {
        $data = json_decode(file_get_contents('php://input'), true);

        if (!isset($data['date'])) {
            Response::error('La date est requise', 400);
        }

        $startTime = $data['start_time'] ?? null;
        $endTime = $data['end_time'] ?? null;

        $rooms = $this->roomModel->getAvailable($data['date'], $startTime, $endTime);
        Response::success($rooms, 'Salles disponibles récupérées');
    }

    public function getById($id) {
        $room = $this->roomModel->getById($id);
        if (!$room) {
            Response::error('Salle non trouvée', 404);
        }
        Response::success($room);
    }
}
?>
