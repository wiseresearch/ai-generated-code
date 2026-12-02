<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Repositories\RoomRepository;
use App\Services\Validator;
use App\Support\Request;
use App\Support\Response;
use DateTimeImmutable;

final class RoomController
{
    public function __construct(private readonly RoomRepository $rooms = new RoomRepository())
    {
    }

    public function index(Request $request): void
    {
        $startAt = Validator::datetime($request->query('start'), 'start');
        $endAt = Validator::datetime($request->query('end'), 'end');

        if (new DateTimeImmutable($endAt) <= new DateTimeImmutable($startAt)) {
            Response::json(['message' => 'The end date must be after the start date.'], 422);
            return;
        }

        Response::json([
            'rooms' => $this->rooms->availableBetween($startAt, $endAt),
        ]);
    }
}

