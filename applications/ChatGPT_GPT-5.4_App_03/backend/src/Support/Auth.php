<?php

declare(strict_types=1);

namespace App\Support;

use App\Repositories\UserRepository;

final class Auth
{
    public static function requireUser(): array
    {
        $userId = Session::userId();

        if ($userId === null) {
            throw new HttpException('Authentication required.', 401);
        }

        $user = (new UserRepository())->findById($userId);

        if ($user === null) {
            Session::logout();
            throw new HttpException('Session is no longer valid.', 401);
        }

        return $user;
    }
}

