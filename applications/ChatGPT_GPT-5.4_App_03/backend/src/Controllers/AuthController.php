<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Repositories\UserRepository;
use App\Services\Validator;
use App\Support\Auth;
use App\Support\HttpException;
use App\Support\Request;
use App\Support\Response;
use App\Support\Session;

final class AuthController
{
    public function __construct(private readonly UserRepository $users = new UserRepository())
    {
    }

    public function register(Request $request): void
    {
        $email = Validator::email($request->input('email'));
        $password = Validator::requiredString($request->input('password'), 'password');
        $fullName = Validator::requiredString($request->input('fullName'), 'fullName');

        if (strlen($password) < 8) {
            throw new HttpException('Password must contain at least 8 characters.', 422);
        }

        if ($this->users->findByEmail($email) !== null) {
            throw new HttpException('This email address is already in use.', 409);
        }

        $user = $this->users->create($email, password_hash($password, PASSWORD_DEFAULT), $fullName);
        Session::login($user['id']);

        Response::json(['user' => $user], 201);
    }

    public function login(Request $request): void
    {
        $email = Validator::email($request->input('email'));
        $password = Validator::requiredString($request->input('password'), 'password');
        $user = $this->users->findByEmail($email);

        if ($user === null || !password_verify($password, $user['password_hash'])) {
            throw new HttpException('Invalid credentials.', 401);
        }

        Session::login($user['id']);

        Response::json([
            'user' => [
                'id' => $user['id'],
                'email' => $user['email'],
                'full_name' => $user['full_name'],
                'created_at' => $user['created_at'],
            ],
        ]);
    }

    public function logout(): void
    {
        Session::logout();
        Response::json(['message' => 'Logged out.']);
    }

    public function me(): void
    {
        $user = Auth::requireUser();
        Response::json(['user' => $user]);
    }
}

