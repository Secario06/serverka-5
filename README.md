# Контрольная работа №5

FastAPI-приложение для управления задачами, проверки зависимостей и WebSocket-комнат.

## Локальный запуск

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API будет доступно по адресу `http://127.0.0.1:8000`.

Если виртуальное окружение `.venv` уже создано, не запускайте `python -m venv .venv`
повторно из интерпретатора `.venv`. На Windows используйте:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

В PyCharm можно запустить корневой файл `main.py`.

## Тесты

```bash
pytest
```

## Docker

```bash
docker compose up --build
```

Проверка после запуска:

```bash
curl http://localhost:8000/tasks -H "X-User-Id: 10"
```

Для пустого хранилища ответ:

```json
[]
```

Проверка состояния:

```bash
curl http://localhost:8000/health
```

В Docker ответ содержит окружение:

```json
{
  "status": "ok",
  "env": "docker"
}
```

## Основные маршруты

- `POST /tasks`
- `GET /tasks`
- `GET /tasks/{task_id}`
- `PATCH /tasks/{task_id}/status`
- `DELETE /tasks/{task_id}`
- `GET /users/me`
- `GET /users/{user_id}`
- `GET /admin/stats`
- `DELETE /admin/tasks/{task_id}`
- `GET /rooms/{room_id}/users`
- `WS /ws/rooms/{room_id}?username=alice`

Для HTTP-маршрутов пользователя используется заголовок `X-User-Id`, для роли администратора дополнительно `X-User-Role: admin`.
