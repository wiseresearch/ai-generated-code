<?php
// Contrôleur User

class UserController {
    private $userModel;

    public function __construct($pdo) {
        $this->userModel = new User($pdo);
    }

    public function register() {
        $data = json_decode(file_get_contents('php://input'), true);

        if (!isset($data['email']) || !isset($data['password']) || !isset($data['name'])) {
            Response::error('Email, password et name sont requis', 400);
        }

        if ($this->userModel->emailExists($data['email'])) {
            Response::error('Cet email est déjà enregistré', 409);
        }

        $result = $this->userModel->create($data['email'], $data['password'], $data['name']);
        $_SESSION['user_id'] = $result['id'];
        $_SESSION['user_email'] = $data['email'];
        Response::success([
            'id' => $result['id'],
            'email' => $data['email'],
            'name' => $data['name']
        ], 'Utilisateur créé avec succès');
    }

    public function login() {
        $data = json_decode(file_get_contents('php://input'), true);

        if (!isset($data['email']) || !isset($data['password'])) {
            Response::error('Email et password sont requis', 400);
        }

        $user = $this->userModel->getByEmail($data['email']);
        if (!$user || !password_verify($data['password'], $user['password'])) {
            Response::error('Email ou mot de passe incorrect', 401);
        }

        $_SESSION['user_id'] = $user['id'];
        $_SESSION['user_email'] = $user['email'];

        Response::success([
            'id' => $user['id'],
            'email' => $user['email'],
            'name' => $user['name']
        ], 'Connexion réussie');
    }

    public function logout() {
        session_destroy();
        Response::success([], 'Déconnexion réussie');
    }

    public function getProfile() {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $user = $this->userModel->getById($_SESSION['user_id']);
        if (!$user) {
            Response::error('Utilisateur non trouvé', 404);
        }

        unset($user['password']);
        Response::success($user);
    }

    public function updateBilling() {
        if (!isset($_SESSION['user_id'])) {
            Response::error('Non authentifié', 401);
        }

        $data = json_decode(file_get_contents('php://input'), true);

        if (!isset($data['billing_name']) || !isset($data['billing_address']) || !isset($data['card_token'])) {
            Response::error('Les champs de facturation sont requis', 400);
        }

        $result = $this->userModel->updateBillingInfo(
            $_SESSION['user_id'],
            $data['billing_name'],
            $data['billing_address'],
            $data['card_token']
        );

        if ($result) {
            Response::success([], 'Informations de facturation mises à jour');
        } else {
            Response::error('Erreur lors de la mise à jour', 500);
        }
    }
}
?>
