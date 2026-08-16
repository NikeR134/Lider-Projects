# Развёртывание «Лидер: Проекты» на VPS

1. Установить Docker и Docker Compose.
2. Распаковать проект.
3. Создать `.env` на основе `.env.production.example`.
4. Оставить `OWNER_EMAIL=putinzena@gmail.com`.
5. Установить длинный случайный `JWT_SECRET`.
6. Сменить пароль PostgreSQL.
7. Запустить `docker compose up -d --build`.
8. Проверить `http://SERVER_IP:8000/health`.
9. Подключить домен и HTTPS через reverse proxy.
10. Не открывать PostgreSQL наружу.
11. Настроить ежедневные резервные копии PostgreSQL и `storage`.
12. После первого входа владельца сменить временный пароль.
