<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Repositories\BillingRepository;
use App\Repositories\ExternalCalendarRepository;
use App\Repositories\ReservationRepository;
use App\Services\IcalService;
use App\Services\Validator;
use App\Support\Auth;
use App\Support\Request;
use App\Support\Response;

final class DashboardController
{
    public function __construct(
        private readonly ReservationRepository $reservations = new ReservationRepository(),
        private readonly BillingRepository $billing = new BillingRepository(),
        private readonly ExternalCalendarRepository $externalCalendars = new ExternalCalendarRepository(),
        private readonly IcalService $ical = new IcalService()
    ) {
    }

    public function show(): void
    {
        $user = Auth::requireUser();

        Response::json([
            'user' => $user,
            'billing' => $this->billing->findByUserId($user['id']),
            'reservations' => $this->reservations->findMine($user['id']),
            'externalCalendar' => $this->externalCalendars->findByUserId($user['id']),
            'externalEvents' => $this->externalCalendars->listEventsForUser($user['id']),
        ]);
    }

    public function syncCalendar(Request $request): void
    {
        $user = Auth::requireUser();
        $url = Validator::url($request->input('url'), 'url');

        $raw = $this->ical->download($url);
        $events = $this->ical->parse($raw);
        $calendar = $this->externalCalendars->upsertCalendar($user['id'], $url);
        $this->externalCalendars->replaceEvents($calendar['id'], $events);

        Response::json([
            'calendar' => $calendar,
            'events' => $this->externalCalendars->listEventsForUser($user['id']),
            'message' => 'Calendar synchronized successfully.',
        ]);
    }
}

