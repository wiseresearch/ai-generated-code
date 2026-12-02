<?php

declare(strict_types=1);

function env_value(string $key, ?string $default = null): ?string
{
    return App\Support\Config::get($key, $default);
}

function app_env(): string
{
    return env_value('APP_ENV', 'production') ?? 'production';
}

