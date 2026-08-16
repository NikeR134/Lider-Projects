# Финальный запуск «Лидер: Проекты»

## 1. VPS
Нужен VPS с Ubuntu 24.04 LTS, минимум 2 ГБ RAM и 30+ ГБ SSD.

## 2. DNS
Создать A-запись:
`projects.example.ru -> IP_VPS`

## 3. Secrets
Скопировать `.env.example` в `.env` и заменить:
- DATABASE_URL / пароль БД;
- JWT_SECRET;
- OWNER_EMAIL уже установлен: `putinzena@gmail.com`;
- CORS_ORIGINS на реальный домен.

## 4. Запуск
`docker compose up -d --build`

## 5. Проверка
Открыть:
`https://projects.example.ru/health`

Ожидаемый ответ:
`{"status":"ok","service":"lider-projects"}`

## 6. HTTPS
Подключить Nginx и Let's Encrypt.

## 7. Первый вход
Войти владельцем `putinzena@gmail.com`.
Сразу заменить временный пароль владельца.

## 8. После запуска
Создать второго администратора для резервного доступа.
Зарегистрировать научных руководителей.
Назначить им филиалы.
Настроить направления, классы и учебные годы.

## 9. Backup
Ежедневно сохранять:
- PostgreSQL;
- каталог `storage`.

Периодически проверять восстановление backup.
