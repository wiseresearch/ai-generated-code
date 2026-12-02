<?php

declare(strict_types=1);

namespace App\Repositories;

use App\Support\Database;
use PDO;

final class BillingRepository
{
    private PDO $db;

    public function __construct()
    {
        $this->db = Database::connection();
    }

    public function upsert(string $userId, string $billingName, string $billingAddress, ?string $cardBrand, ?string $cardLast4): array
    {
        $statement = $this->db->prepare(
            'INSERT INTO billing_profiles (user_id, billing_name, billing_address, card_brand, card_last4, updated_at)
             VALUES (:user_id, :billing_name, :billing_address, :card_brand, :card_last4, NOW())
             ON CONFLICT (user_id) DO UPDATE SET
                billing_name = EXCLUDED.billing_name,
                billing_address = EXCLUDED.billing_address,
                card_brand = EXCLUDED.card_brand,
                card_last4 = EXCLUDED.card_last4,
                updated_at = NOW()
             RETURNING user_id, billing_name, billing_address, card_brand, card_last4, updated_at'
        );

        $statement->execute([
            'user_id' => $userId,
            'billing_name' => $billingName,
            'billing_address' => $billingAddress,
            'card_brand' => $cardBrand,
            'card_last4' => $cardLast4,
        ]);

        return $statement->fetch();
    }

    public function findByUserId(string $userId): ?array
    {
        $statement = $this->db->prepare(
            'SELECT user_id, billing_name, billing_address, card_brand, card_last4, updated_at
             FROM billing_profiles
             WHERE user_id = :user_id
             LIMIT 1'
        );
        $statement->execute(['user_id' => $userId]);

        $result = $statement->fetch();
        return $result ?: null;
    }
}
