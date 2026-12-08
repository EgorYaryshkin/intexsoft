# Задача 27: Система тестирования знаний (квизы)

**Студент:** Ярышкин Егор Денисович

API квизов + PostgreSQL. Compose: `api` и `db`. Создать квиз с вопросами, отправить ответы, получить балл. Изоляция: приложение не слушает БД с хоста напрямую в инструкции «правильного» запуска — только через Compose-сеть (порт БД наружу — по желанию, с пояснением).

---

## Структура проекта (`labs/lab7`)

* `app/main.py` — REST API на FastAPI для создания квизов, получения вопросов и проверки ответов с сохранением в PostgreSQL.
* `Dockerfile` — сборка образа Python-приложения с настройкой `HEALTHCHECK`.
* `compose.yaml` — описание многосервисного запуска (`api` и `db`), внутренней сети `quiz_network` и тома `postgres_data`.
* `.env.example` — шаблон переменных окружения без реальных секретов.
* `requirements.txt` — зависимости Python (`fastapi`, `uvicorn`, `psycopg2-binary`).

## Изоляция базы данных

В `compose.yaml` у сервиса `db` намеренно отсутствует секция `ports`. База данных PostgreSQL доступна только внутри изолированной bridge-сети `quiz_network` по имени хоста `db:5432`, а наружу на хост проброшен только порт `8000` сервиса `api`.

## Запуск с нуля

1. Перейдите в каталог лабораторной работы и при необходимости создайте файл `.env` на основе `.env.example`:

```bash
cd labs/lab7
cp .env.example .env
```

2. Соберите образ и запустите оба контейнера:

```bash
docker compose up --build -d
```

3. Убедитесь, что оба контейнера запущены и прошли проверку состояния (`healthy`):

```bash
docker compose ps
```

## Проверка работоспособности

1. Проверка healthcheck-эндпоинта API и подключения к БД:

```bash
curl http://localhost:8000/health
```

2. Создание нового квиза с двумя вопросами:

```bash
curl -X POST http://localhost:8000/quizzes \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Основы Python",
    "questions": [
      {
        "text": "Какой тип данных в Python является неизменяемым?",
        "options": ["list", "dict", "tuple", "set"],
        "correct_option": "tuple"
      },
      {
        "text": "Какое ключевое слово используется для создания функции?",
        "options": ["func", "def", "lambda", "fn"],
        "correct_option": "def"
      }
    ]
  }'
```

3. Получение списка вопросов созданного квиза (без правильных ответов):

```bash
curl http://localhost:8000/quizzes/1
```

4. Отправка ответов и получение итогового балла:

```bash
curl -X POST http://localhost:8000/quizzes/1/submit \
  -H "Content-Type: application/json" \
  -d '{
    "answers": [
      {"question_id": 1, "selected_option": "tuple"},
      {"question_id": 2, "selected_option": "func"}
    ]
  }'
```

5. Остановка контейнеров после проверки:

```bash
docker compose down
```
