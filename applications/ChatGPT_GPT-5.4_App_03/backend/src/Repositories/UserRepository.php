<?php

declare(strict_types=1);

namespace App\Repositories;

use App\Support\Database;
use PDO;

final class UserRepository
{
    private PDO $db;

    public function __construct()
    {
        $this->db = Database::connection();
    }

    public function create(string $email, string $passwordHash, string $fullName): array
    {
        $statement = $this->db->prepare(
            'INSERT INTO users (email, password_hash, full_name)
             VALUES (:email, :password_hash, :full_name)
             RETURNING id, email, full_name, created_at'
        );

        $statement->execute([
            'email' => strtolower($email),
            'password_hash' => $passwordHash,
            'full_name' => $fullName,
        ]);

        return $statement->fetch();
    }

    public function findByEmail(string $email): ?array
    {
        $statement = $this->db->prepare('SELECT * FROM users WHERE email = :email LIMIT 1');
        $statement->execute(['email' => strtolower($email)]);
        $result = $statement->fetch();

        return $result ?: null;
    }

    public function findById(string $id): ?array
    {
        $statement = $this->db->prepare('SELECT id, email, full_name, created_at FROM users WHERE id = :id LIMIT 1');
        $statement->execute(['id' => $id]);
        $result = $statement->fetch();

        return $result ?: null;
    }
}
