<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Repositories\ReservationRepository;
use App\Services\Validator;
use App\Support\Auth;
use App\Support\HttpException;
use App\Support\Request;
use App\Support\Response;
use DateTimeImmutable;

final class ReservationController
{
    public function __construct(private readonly ReservationRepository $reservations = new ReservationRepository())
    {
    }

    public function mine(): void
    {
        $user = Auth::requireUser();
        Response::json([
            'reservations' => $this->reservations->findMine($user['id']),
        ]);
    }

    public function store(Request $request): void
    {
        $user = Auth::requireUser();
        $roomId = Validator::requiredString($request->input('roomId'), 'roomId');
        $startAt = Validator::datetime($request->input('startAt'), 'startAt');
        $endAt = Validator::datetime($request->input('endAt'), 'endAt');

        if (new DateTimeImmutable($endAt) <= new DateTimeImmutable($startAt)) {
            throw new HttpException('The end date must be after the start date.', 422);
        }

        if ($this->reservations->hasConflict($roomId, $startAt, $endAt)) {
            throw new HttpException('This room is no longer available for the selected period.', 409);
        }

        $reservation = $this->reservations->create($user['id'], $roomId, $startAt, $endAt);

        Response::json(['reservation' => $reservation], 201);
    }

    public function destroy(string $reservationId): void
    {
        $user = Auth::requireUser();

        if ($this->reservations->findOwned($reservationId, $user['id']) === null) {
            throw new HttpException('Reservation not found.', 404);
        }

        $this->reservations->delete($reservationId);
        Response::json(['message' => 'Reservation canceled.']);
    }
}

