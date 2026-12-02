<?php
// Modèle User

class User {
    private $pdo;

    public function __construct($pdo) {
        $this->pdo = $pdo;
    }

    public function create($email, $password, $name) {
        $hashedPassword = password_hash($password, PASSWORD_BCRYPT);
        $stmt = $this->pdo->prepare('
            INSERT INTO users (email, password, name, created_at)
            VALUES (:email, :password, :name, NOW())
            RETURNING id
        ');
        $stmt->execute([
            ':email' => $email,
            ':password' => $hashedPassword,
            ':name' => $name
        ]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function getByEmail($email) {
        $stmt = $this->pdo->prepare('SELECT * FROM users WHERE email = :email');
        $stmt->execute([':email' => $email]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function getById($id) {
        $stmt = $this->pdo->prepare('SELECT * FROM users WHERE id = :id');
        $stmt->execute([':id' => $id]);
        return $stmt->fetch(PDO::FETCH_ASSOC);
    }

    public function updateBillingInfo($userId, $name, $address, $cardToken) {
        $stmt = $this->pdo->prepare('
            UPDATE users 
            SET billing_name = :name, billing_address = :address, card_token = :card_token
            WHERE id = :id
        ');
        return $stmt->execute([
            ':name' => $name,
            ':address' => $address,
            ':card_token' => $cardToken,
            ':id' => $userId
        ]);
    }

    public function emailExists($email) {
        $stmt = $this->pdo->prepare('SELECT COUNT(*) FROM users WHERE email = :email');
        $stmt->execute([':email' => $email]);
        return $stmt->fetchColumn() > 0;
    }
}
?>
