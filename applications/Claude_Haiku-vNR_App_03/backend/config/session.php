<?php
// Configuration des sessions

session_set_cookie_params([
    'lifetime' => 3600 * 24, // 24 heures
    'path' => '/',
    'secure' => false, // À true en production avec HTTPS
    'httponly' => true,
    'samesite' => 'Lax'
]);

session_start();
?>
