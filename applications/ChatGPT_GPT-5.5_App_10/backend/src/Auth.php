<?php

declare(strict_types=1);

namespace App;

use PDO;

final class Auth
{
    public function __construct(private PDO $pdo)
    {
    }

    public function findByEmail(string $email): ?array
    {
        $stmt = $this->pdo->prepare('SELECT * FROM users WHERE email = :email');
        $stmt->execute([':email' => $email]);
        $user = $stmt->fetch();

        return $user ?: null;
    }

    public function currentUser(): ?array
    {
        $id = $_SESSION['user_id'] ?? null;
        if (!$id) {
            return null;
        }

        $stmt = $this->pdo->prepare(
            'SELECT id, email, full_name, billing_name, billing_address,
                    card_brand, card_last4, card_exp_month, card_exp_year, created_at
             FROM users
             WHERE id = :id'
        );
        $stmt->execute([':id' => (int)$id]);
        $user = $stmt->fetch();

        return $user ?: null;
    }

    public function requireUser(): array
    {
        $user = $this->currentUser();
        if (!$user) {
            Response::json(['error' => 'Authentification requise.'], 401);
        }

        return $user;
    }
}

