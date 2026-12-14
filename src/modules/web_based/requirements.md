Запустите SearXNG из корня проекта (по умолчанию http://localhost:8080):
```bash
docker compose up -d searxng
```

Установите зависимости и браузер для Playwright:
```bash
uv sync
uv run playwright install chromium
```
