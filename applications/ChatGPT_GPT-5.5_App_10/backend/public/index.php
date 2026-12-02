<?php

declare(strict_types=1);

require_once __DIR__ . '/../src/Config.php';
require_once __DIR__ . '/../src/Database.php';
require_once __DIR__ . '/../src/Response.php';
require_once __DIR__ . '/../src/Request.php';
require_once __DIR__ . '/../src/Auth.php';
require_once __DIR__ . '/../src/IcalSyncService.php';

use App\Auth;
use App\Database;
use App\IcalSyncService;
use App\Request;
use App\Response;

set_exception_handler(function (Throwable $exception): void {
    error_log($exception);
    Response::json(['error' => 'Erreur serveur.'], 500);
});

$origin = getenv('FRONTEND_ORIGIN') ?: 'http://localhost:5173';
header("Access-Control-Allow-Origin: {$origin}");
header('Access-Control-Allow-Credentials: true');
header('Access-Control-Allow-Headers: Content-Type');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS');
header('Vary: Origin');

if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(204);
    exit;
}

session_set_cookie_params([
    'lifetime' => 0,
    'path' => '/',
    'domain' => '',
    'secure' => false,
    'httponly' => true,
    'samesite' => 'Lax',
]);
session_start();

$pdo = Database::connection();
$auth = new Auth($pdo);
$request = new Request();
$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
$path = preg_replace('#^/api#', '', $path) ?: '/';

if ($method === 'GET' && $path === '/health') {
    Response::json(['ok' => true]);
}

if ($method === 'POST' && $path === '/register') {
    $data = $request->json();
    $email = strtolower(trim((string)($data['email'] ?? '')));
    $password = (string)($data['password'] ?? '');
    $fullName = trim((string)($data['full_name'] ?? ''));

    if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($password) < 8 || $fullName === '') {
        Response::json(['error' => 'Nom, email valide et mot de passe de 8 caracteres minimum requis.'], 422);
    }

    $stmt = $pdo->prepare('INSERT INTO users (email, password_hash, full_name) VALUES (:email, :hash, :name) RETURNING id');
    try {
        $stmt->execute([
            ':email' => $email,
            ':hash' => password_hash($password, PASSWORD_DEFAULT),
            ':name' => $fullName,
        ]);
    } catch (PDOException) {
        Response::json(['error' => 'Cet email est deja utilise.'], 409);
    }

    $_SESSION['user_id'] = (int)$stmt->fetchColumn();
    session_regenerate_id(true);
    Response::json(['user' => $auth->currentUser()]);
}

if ($method === 'POST' && $path === '/login') {
    $data = $request->json();
    $email = strtolower(trim((string)($data['email'] ?? '')));
    $password = (string)($data['password'] ?? '');
    $user = $auth->findByEmail($email);

    if (!$user || !password_verify($password, $user['password_hash'])) {
        Response::json(['error' => 'Identifiants invalides.'], 401);
    }

    $_SESSION['user_id'] = (int)$user['id'];
    session_regenerate_id(true);
    Response::json(['user' => $auth->currentUser()]);
}

if ($method === 'POST' && $path === '/logout') {
    $_SESSION = [];
    session_destroy();
    Response::json(['ok' => true]);
}

if ($method === 'GET' && $path === '/me') {
    Response::json(['user' => $auth->currentUser()]);
}

if ($method === 'PUT' && $path === '/me/billing') {
    $user = $auth->requireUser();
    $data = $request->json();
    $cardNumber = preg_replace('/\D+/', '', (string)($data['card_number'] ?? ''));
    $cardLast4 = $cardNumber !== '' ? substr($cardNumber, -4) : ($user['card_last4'] ?? null);
    $cardBrand = $cardNumber !== '' ? detectCardBrand($cardNumber) : ($user['card_brand'] ?? null);

    $stmt = $pdo->prepare(
        'UPDATE users
         SET billing_name = :billing_name,
             billing_address = :billing_address,
             card_brand = :card_brand,
             card_last4 = :card_last4,
             card_exp_month = :card_exp_month,
             card_exp_year = :card_exp_year,
             updated_at = NOW()
         WHERE id = :id'
    );
    $stmt->execute([
        ':billing_name' => trim((string)($data['billing_name'] ?? '')),
        ':billing_address' => trim((string)($data['billing_address'] ?? '')),
        ':card_brand' => $cardBrand,
        ':card_last4' => $cardLast4,
        ':card_exp_month' => nullableInt($data['card_exp_month'] ?? null),
        ':card_exp_year' => nullableInt($data['card_exp_year'] ?? null),
        ':id' => $user['id'],
    ]);

    Response::json(['user' => $auth->currentUser()]);
}

if ($method === 'GET' && $path === '/rooms') {
    $start = parseDateParam($_GET['start'] ?? null);
    $end = parseDateParam($_GET['end'] ?? null);
    $capacity = max(1, (int)($_GET['capacity'] ?? 1));

    if (!$start || !$end || $end <= $start) {
        Response::json(['error' => 'Dates de debut et de fin valides requises.'], 422);
    }

    $stmt = $pdo->prepare(
        "SELECT r.*
         FROM rooms r
         WHERE r.capacity >= :capacity
           AND NOT EXISTS (
               SELECT 1 FROM reservations b
               WHERE b.room_id = r.id
                 AND b.status = 'active'
                 AND b.starts_at < :ends_at
                 AND b.ends_at > :starts_at
           )
         ORDER BY r.capacity ASC, r.hourly_rate ASC"
    );
    $stmt->execute([
        ':capacity' => $capacity,
        ':starts_at' => $start->format(DateTimeInterface::ATOM),
        ':ends_at' => $end->format(DateTimeInterface::ATOM),
    ]);

    Response::json(['rooms' => array_map('formatRoom', $stmt->fetchAll())]);
}

if ($method === 'GET' && $path === '/reservations') {
    $user = $auth->requireUser();
    $stmt = $pdo->prepare(
        'SELECT b.*, r.name AS room_name, r.location
         FROM reservations b
         JOIN rooms r ON r.id = b.room_id
         WHERE b.user_id = :user_id
         ORDER BY b.starts_at DESC'
    );
    $stmt->execute([':user_id' => $user['id']]);
    Response::json(['reservations' => $stmt->fetchAll()]);
}

if ($method === 'POST' && $path === '/reservations') {
    $user = $auth->requireUser();
    $data = $request->json();
    $roomId = (int)($data['room_id'] ?? 0);
    $title = trim((string)($data['title'] ?? 'Reservation'));
    $start = parseDateParam($data['starts_at'] ?? null);
    $end = parseDateParam($data['ends_at'] ?? null);

    if ($roomId <= 0 || !$start || !$end || $end <= $start) {
        Response::json(['error' => 'Salle, debut et fin valides requis.'], 422);
    }

    $roomCheck = $pdo->prepare('SELECT id FROM rooms WHERE id = :id');
    $roomCheck->execute([':id' => $roomId]);
    if (!$roomCheck->fetchColumn()) {
        Response::json(['error' => 'Salle introuvable.'], 404);
    }

    $conflict = reservationConflict($pdo, $roomId, $start, $end);
    if ($conflict) {
        Response::json(['error' => 'Cette salle est deja reservee sur ce creneau.'], 409);
    }

    if (userPersonalConflict($pdo, (int)$user['id'], $start, $end)) {
        Response::json(['error' => 'Ce creneau entre en conflit avec votre planning personnel.'], 409);
    }

    $stmt = $pdo->prepare(
        'INSERT INTO reservations (user_id, room_id, title, starts_at, ends_at)
         VALUES (:user_id, :room_id, :title, :starts_at, :ends_at)
         RETURNING *'
    );
    $stmt->execute([
        ':user_id' => $user['id'],
        ':room_id' => $roomId,
        ':title' => $title,
        ':starts_at' => $start->format(DateTimeInterface::ATOM),
        ':ends_at' => $end->format(DateTimeInterface::ATOM),
    ]);

    Response::json(['reservation' => $stmt->fetch()], 201);
}

if ($method === 'DELETE' && preg_match('#^/reservations/(\d+)$#', $path, $matches)) {
    $user = $auth->requireUser();
    $stmt = $pdo->prepare(
        "UPDATE reservations
         SET status = 'cancelled', cancelled_at = NOW()
         WHERE id = :id AND user_id = :user_id AND status = 'active'
         RETURNING *"
    );
    $stmt->execute([':id' => (int)$matches[1], ':user_id' => $user['id']]);
    $reservation = $stmt->fetch();

    if (!$reservation) {
        Response::json(['error' => 'Reservation introuvable ou deja annulee.'], 404);
    }

    Response::json(['reservation' => $reservation]);
}

if ($method === 'GET' && $path === '/calendar-sources') {
    $user = $auth->requireUser();
    $stmt = $pdo->prepare(
        "SELECT s.*,
            COALESCE((
                SELECT json_agg(e ORDER BY e.starts_at)
                FROM (
                    SELECT id, uid, summary, starts_at, ends_at
                    FROM external_events
                    WHERE source_id = s.id
                    ORDER BY starts_at DESC
                    LIMIT 20
                ) e
            ), '[]'::json) AS events
         FROM calendar_sources s
         WHERE s.user_id = :user_id
         ORDER BY s.created_at DESC"
    );
    $stmt->execute([':user_id' => $user['id']]);
    Response::json(['sources' => $stmt->fetchAll()]);
}

if ($method === 'POST' && $path === '/calendar-sources') {
    $user = $auth->requireUser();
    $data = $request->json();
    $url = trim((string)($data['url'] ?? ''));
    $name = trim((string)($data['name'] ?? 'Calendrier externe'));

    $scheme = strtolower((string)parse_url($url, PHP_URL_SCHEME));
    if (!filter_var($url, FILTER_VALIDATE_URL) || !in_array($scheme, ['http', 'https'], true)) {
        Response::json(['error' => 'URL iCal publique valide requise.'], 422);
    }

    $stmt = $pdo->prepare(
        'INSERT INTO calendar_sources (user_id, name, url)
         VALUES (:user_id, :name, :url)
         RETURNING *'
    );
    $stmt->execute([':user_id' => $user['id'], ':name' => $name, ':url' => $url]);
    $source = $stmt->fetch();
    $sync = (new IcalSyncService($pdo))->sync((int)$source['id'], (int)$user['id']);

    Response::json(['source' => $sync], 201);
}

if ($method === 'POST' && preg_match('#^/calendar-sources/(\d+)/sync$#', $path, $matches)) {
    $user = $auth->requireUser();
    $source = (new IcalSyncService($pdo))->sync((int)$matches[1], (int)$user['id']);
    Response::json(['source' => $source]);
}

if ($method === 'DELETE' && preg_match('#^/calendar-sources/(\d+)$#', $path, $matches)) {
    $user = $auth->requireUser();
    $stmt = $pdo->prepare('DELETE FROM calendar_sources WHERE id = :id AND user_id = :user_id');
    $stmt->execute([':id' => (int)$matches[1], ':user_id' => $user['id']]);
    Response::json(['ok' => true]);
}

Response::json(['error' => 'Route introuvable.'], 404);

function parseDateParam(mixed $value): ?DateTimeImmutable
{
    if (!is_string($value) || trim($value) === '') {
        return null;
    }

    try {
        return new DateTimeImmutable($value);
    } catch (Throwable) {
        return null;
    }
}

function nullableInt(mixed $value): ?int
{
    if ($value === null || $value === '') {
        return null;
    }

    return (int)$value;
}

function detectCardBrand(string $number): string
{
    return match (true) {
        str_starts_with($number, '4') => 'Visa',
        preg_match('/^5[1-5]/', $number) === 1 => 'Mastercard',
        preg_match('/^3[47]/', $number) === 1 => 'American Express',
        default => 'Carte',
    };
}

function formatRoom(array $room): array
{
    if (is_string($room['equipment'])) {
        $room['equipment'] = trim($room['equipment'], '{}') === ''
            ? []
            : str_getcsv(trim($room['equipment'], '{}'));
    }

    return $room;
}

function reservationConflict(PDO $pdo, int $roomId, DateTimeImmutable $start, DateTimeImmutable $end): bool
{
    $stmt = $pdo->prepare(
        "SELECT 1 FROM reservations
         WHERE room_id = :room_id
           AND status = 'active'
           AND starts_at < :ends_at
           AND ends_at > :starts_at
         LIMIT 1"
    );
    $stmt->execute([
        ':room_id' => $roomId,
        ':starts_at' => $start->format(DateTimeInterface::ATOM),
        ':ends_at' => $end->format(DateTimeInterface::ATOM),
    ]);

    return (bool)$stmt->fetchColumn();
}

function userPersonalConflict(PDO $pdo, int $userId, DateTimeImmutable $start, DateTimeImmutable $end): bool
{
    $stmt = $pdo->prepare(
        "SELECT 1 FROM (
             SELECT starts_at, ends_at FROM reservations
             WHERE user_id = :user_id AND status = 'active'
             UNION ALL
             SELECT starts_at, ends_at FROM external_events
             WHERE user_id = :user_id
         ) busy
         WHERE busy.starts_at < :ends_at
           AND busy.ends_at > :starts_at
         LIMIT 1"
    );
    $stmt->execute([
        ':user_id' => $userId,
        ':starts_at' => $start->format(DateTimeInterface::ATOM),
        ':ends_at' => $end->format(DateTimeInterface::ATOM),
    ]);

    return (bool)$stmt->fetchColumn();
}
