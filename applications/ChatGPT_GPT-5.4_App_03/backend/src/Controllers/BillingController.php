<?php

declare(strict_types=1);

namespace App\Controllers;

use App\Repositories\BillingRepository;
use App\Services\CardSanitizer;
use App\Services\Validator;
use App\Support\Auth;
use App\Support\Request;
use App\Support\Response;

final class BillingController
{
    public function __construct(private readonly BillingRepository $billing = new BillingRepository())
    {
    }

    public function update(Request $request): void
    {
        $user = Auth::requireUser();
        $billingName = Validator::requiredString($request->input('billingName'), 'billingName');
        $billingAddress = Validator::requiredString($request->input('billingAddress'), 'billingAddress');
        $cardSummary = CardSanitizer::summarize($request->input('cardNumber'));

        $profile = $this->billing->upsert(
            $user['id'],
            $billingName,
            $billingAddress,
            $cardSummary['brand'],
            $cardSummary['last4']
        );

        Response::json(['billing' => $profile]);
    }
}

