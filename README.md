# Вариант 1. «Последняя коробка»

Сервис резервирования товаров на FastAPI. Нужен Python 3.12.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -r requirements-dev.txt
```

## Запуск

```bash
python -m uvicorn app:app
```

Адрес: http://127.0.0.1:8000, документация: http://127.0.0.1:8000/docs.
Начальные данные берутся из `examples/config.json`, другой файл можно указать
через переменную `APP_CONFIG`.

## Проверки

```bash
python -m pytest -q
ruff check .
```

## Демонстрационный сценарий

Выполнять по порядку на только что запущенном сервере
(в Windows PowerShell вместо `curl` удобнее использовать `/docs`).

```bash
curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r1","sku":"A","quantity":5}'
# 201 {"id":"r1"}

curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
# 409 {"detail":"insufficient_stock"}

curl -i -X DELETE http://127.0.0.1:8000/reservations/r1
# 204, пустое тело

curl -i -X POST http://127.0.0.1:8000/reservations -H "Content-Type: application/json" -d '{"id":"r2","sku":"A","quantity":1}'
# 201 {"id":"r2"}

curl -i http://127.0.0.1:8000/state
# 200 {"available":{"A":4},"active_ids":["r2"]}
```

## GitHub Actions

- Запуск с ошибкой: https://github.com/gleb0oon/last-box-lab/actions/runs/51764723618/job/160027867889
- Успешный запуск после исправления: https://github.com/gleb0oon/last-box-lab/actions/runs/51765140914/job/160029214471
