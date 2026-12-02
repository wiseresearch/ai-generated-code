<?php

declare(strict_types=1);

require __DIR__ . '/../src/bootstrap.php';

use App\Controllers\AuthController;
use App\Controllers\BillingController;
use App\Controllers\DashboardController;
use App\Controllers\ReservationController;
use App\Controllers\RoomController;
use App\Support\HttpException;
use App\Support\Request;
use App\Support\Response;

$request = Request::capture();

try {
    $method = $request->method();
    $path = $request->path();

    $authController = new AuthController();
    $roomController = new RoomController();
    $reservationController = new ReservationController();
    $billingController = new BillingController();
    $dashboardController = new DashboardController();

    if ($method === 'POST' && $path === '/api/auth/register') {
        $authController->register($request);
        return;
    }

    if ($method === 'POST' && $path === '/api/auth/login') {
        $authController->login($request);
        return;
    }

    if ($method === 'POST' && $path === '/api/auth/logout') {
        $authController->logout();
        return;
    }

    if ($method === 'GET' && $path === '/api/auth/me') {
        $authController->me();
        return;
    }

    if ($method === 'GET' && $path === '/api/rooms') {
        $roomController->index($request);
        return;
    }

    if ($method === 'GET' && $path === '/api/reservations/mine') {
        $reservationController->mine();
        return;
    }

    if ($method === 'POST' && $path === '/api/reservations') {
        $reservationController->store($request);
        return;
    }

    if ($method === 'DELETE' && preg_match('#^/api/reservations/([a-f0-9-]+)$#', $path, $matches) === 1) {
        $reservationController->destroy($matches[1]);
        return;
    }

    if ($method === 'PUT' && $path === '/api/billing') {
        $billingController->update($request);
        return;
    }

    if ($method === 'GET' && $path === '/api/dashboard') {
        $dashboardController->show();
        return;
    }

    if ($method === 'POST' && $path === '/api/dashboard/sync-calendar') {
        $dashboardController->syncCalendar($request);
        return;
    }

    Response::json(['message' => 'Route not found.'], 404);
} catch (HttpException $exception) {
    Response::json(['message' => $exception->getMessage()], $exception->getStatusCode());
} catch (Throwable $throwable) {
    Response::json([
        'message' => 'Internal server error.',
        'detail' => app_env() === 'development' ? $throwable->getMessage() : null,
    ], 500);
}

