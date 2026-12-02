<?php

declare(strict_types=1);

namespace App\Services;

final class CardSanitizer
{
    public static function summarize(?string $cardNumber): array
    {
        if ($cardNumber === null || trim($cardNumber) === '') {
            return ['brand' => null, 'last4' => null];
        }

        $digits = preg_replace('/\D+/', '', $cardNumber) ?? '';
        $last4 = strlen($digits) >= 4 ? substr($digits, -4) : null;

        $brand = 'Carte';
        if (preg_match('/^4/', $digits) === 1) {
            $brand = 'Visa';
        } elseif (preg_match('/^(5[1-5]|2[2-7])/', $digits) === 1) {
            $brand = 'Mastercard';
        } elseif (preg_match('/^3[47]/', $digits) === 1) {
            $brand = 'American Express';
        }

        return ['brand' => $brand, 'last4' => $last4];
    }
}

