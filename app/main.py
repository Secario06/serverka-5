import os

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.routers import admin, tasks, users
from app.websocket import router as websocket_router

app = FastAPI(title="KR5 FastAPI Tasks")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)
app.include_router(websocket_router)


@app.get("/", response_class=HTMLResponse, tags=["health"])
def root() -> str:
    return """
    <!doctype html>
    <html lang="ru">
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>KR5 FastAPI</title>
        <style>
          body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f5f7fb;
            color: #1f2937;
          }
          main {
            max-width: 760px;
            margin: 64px auto;
            padding: 0 24px;
          }
          h1 {
            margin-bottom: 8px;
            font-size: 32px;
          }
          p {
            margin: 0 0 28px;
            color: #4b5563;
            line-height: 1.5;
          }
          .links {
            display: grid;
            gap: 12px;
          }
          a {
            display: block;
            padding: 16px 18px;
            border: 1px solid #d1d5db;
            border-radius: 8px;
            background: white;
            color: #0f766e;
            text-decoration: none;
            font-weight: 700;
          }
          a span {
            display: block;
            margin-top: 4px;
            color: #6b7280;
            font-weight: 400;
          }
          a:hover {
            border-color: #0f766e;
            background: #f0fdfa;
          }
        </style>
      </head>
      <body>
        <main>
          <h1>Контрольная работа №5</h1>
          <p>FastAPI-приложение запущено. Ниже ссылки для быстрой проверки проекта.</p>
          <div class="links">
            <a href="/docs">Swagger UI <span>Интерактивная документация и проверка всех HTTP-маршрутов</span></a>
            <a href="/health">Health check <span>Проверка состояния приложения</span></a>
            <a href="/tasks">Tasks API <span>Список задач, требуется заголовок X-User-Id</span></a>
            <a href="/rooms/python/users">Room users <span>Проверка активных пользователей WebSocket-комнаты python</span></a>
          </div>
        </main>
      </body>
    </html>
    """


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}
