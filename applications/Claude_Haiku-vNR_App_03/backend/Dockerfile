# Dockerfile pour le backend PHP

FROM php:8.2-fpm

RUN apt-get update && apt-get install -y \
    libpq-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

RUN docker-php-ext-install pdo pdo_pgsql

WORKDIR /app

COPY . /app

EXPOSE 9000

CMD ["php-fpm"]
