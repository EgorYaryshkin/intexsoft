# Задача 27: Документация REST-эндпоинтов «Электронный пропуск»

**Студент:** Ярышкин Егор Денисович

OpenAPI/Swagger-фрагмент или Markdown API. Две ветки правят описание одного и того же эндпоинта (параметры, ответы). Разрешите конфликт спецификации и запушьте.

---

## Структура репозитория (папка `labs/lab5`)

* `openapi.yaml` — OpenAPI 3.0.3 спецификация REST-эндпоинтов сервиса «Электронный пропуск».
* `.gitignore` — правила исключения служебных и временных файлов.
* `README.md` — постановка задачи и отчёт по ветвлению и разрешению merge-конфликта.

## Список веток

1. `main` — основная ветка с базовой версией спецификации и итоговым согласованным вариантом после слияний.
2. `feature/pass-params` — ветка расширения входных параметров тела запроса для `POST /api/v1/passes` (добавлены поля `document_number`, `access_zone`, `valid_until` и обновлены `summary`/`description`).
3. `feature/pass-responses` — ветка детализации ответов для `POST /api/v1/passes` (добавлены коды ошибок `400`, `403`, `422`, поле `purpose` и обновлены те же строки `summary`/`description`).

## Сценарий возникновения и разрешения конфликта

1. В ветке `main` создана начальная спецификация `labs/lab5/openapi.yaml` с базовым описанием эндпоинта `POST /api/v1/passes`.
2. От `main` созданы две независимые ветки: `feature/pass-params` и `feature/pass-responses`.
3. В обеих ветках были изменены одни и те же строки блока `POST /api/v1/passes` (`summary`, `description`, схема `requestBody` и блок `responses`).
4. Сначала ветка `feature/pass-params` была влита в `main` без конфликтов (fast-forward / merge commit).
5. При попытке влить `feature/pass-responses` в обновлённую ветку `main` возник **merge-конфликт** в файле `labs/lab5/openapi.yaml`.

### Фрагмент конфликтных маркеров

```yaml
    post:
<<<<<<< HEAD
      summary: Create visitor pass with access zone
      description: Issue a pass with mandatory document check and zone restriction
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - full_name
                - document_number
                - access_zone
              properties:
                full_name:
                  type: string
                document_number:
                  type: string
                access_zone:
                  type: string
                  enum: [main_building, lab_wing, server_room]
                valid_until:
                  type: string
                  format: date-time
      responses:
        "201":
          description: Pass created
=======
      summary: Register electronic pass
      description: Register a new pass and return detailed status codes
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - full_name
              properties:
                full_name:
                  type: string
                purpose:
                  type: string
      responses:
        "201":
          description: Electronic pass successfully issued
        "400":
          description: Invalid request payload
        "403":
          description: Access denied for applicant
        "422":
          description: Validation error in pass fields
>>>>>>> feature/pass-responses
```

### Как разрешён конфликт

Конфликт разрешён путём объединения изменений из обеих веток:
* В `requestBody` сохранены обязательные поля (`full_name`, `document_number`, `access_zone`), ограничение срока действия `valid_until` из `feature/pass-params` и необязательное поле `purpose` из `feature/pass-responses`.
* В блоке `responses` оставлено уточнённое описание успешного ответа `201` и добавлены все коды ошибок (`400`, `403`, `422`) из `feature/pass-responses`.
* Версия API в блоке `info.version` повышена до `1.1.0`, маркеры `<<<<<<<`, `=======`, `>>>>>>>` удалены.

## Используемые команды Git (эквивалентный сценарий)

```bash
git checkout -b main
git add labs/lab5/openapi.yaml labs/lab5/.gitignore
git commit -m "feat(lab5): add base electronic pass OpenAPI spec"
git push -u origin main

git checkout -b feature/pass-params
git add labs/lab5/openapi.yaml
git commit -m "feat(lab5): add access zone and document fields to pass creation"
git push -u origin feature/pass-params

git checkout main
git checkout -b feature/pass-responses
git add labs/lab5/openapi.yaml
git commit -m "feat(lab5): add detailed HTTP error responses for pass creation"
git push -u origin feature/pass-responses

git checkout main
git merge feature/pass-params
git merge feature/pass-responses
git add labs/lab5/openapi.yaml
git commit -m "merge(lab5): resolve conflict between pass params and responses"
git push origin main
```
