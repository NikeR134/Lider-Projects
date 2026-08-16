# Первый запуск на VPS

На сервере в `/opt/lider-projects`:

1. Создать секреты:
   `openssl rand -base64 48`
   `openssl rand -base64 32`
2. Открыть `.env` и заменить `CHANGE_ME`:
   - `DB_PASSWORD` — длинная случайная строка;
   - `JWT_SECRET` — длинная случайная строка.
3. Проверить compose:
   `docker compose config`
4. Запустить:
   `docker compose up -d --build`
5. Проверить:
   `docker compose ps`
   `curl http://127.0.0.1:8000/health`
   `curl http://127.0.0.1:8080`
