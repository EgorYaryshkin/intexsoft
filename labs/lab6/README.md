# Задача 27: Кэш с TTL (учебная реализация)

**Студент:** Ярышкин Егор Денисович

![Lab 6 CI/CD](https://github.com/Egoryaryshkin/intexsoft/actions/workflows/lab6_cicd.yml/badge.svg)

In-memory cache: get/set/expire. Тесты истечения срока. Пайплайн test → mock-deploy скрипт «выкладки» версии кэша.

---

## Структура проекта (`labs/lab6`)

* `cache.py` — реализация `TTLCache` (операции `set`, `get`, `expire`, `size`) и константа текущей версии `VERSION`.
* `test_cache.py` — юнит-тесты на `pytest` (проверка чтения до истечения TTL, удаление просроченных записей, перезапись ключей, валидация `ttl <= 0`).
* `deploy.py` — скрипт учебного деплоя, фиксирующий версию кэша в `deployed/VERSION` и запись в `deployed/deploy.log`.
* `requirements.txt` — зависимости для запуска тестов (`pytest`).
* `.github/workflows/lab6_cicd.yml` (в корне репозитория) — конфигурация пайплайна GitHub Actions.

## Как запустить тесты и деплой локально

```bash
cd labs/lab6
pip install -r requirements.txt
pytest -v
python deploy.py
```

## Как устроен CI/CD

Пайплайн описан в файле `.github/workflows/lab6_cicd.yml` и состоит из двух последовательных стадий:

1. **Стадия CI (`test`)**: срабатывает автоматически при любом `push` или `pull_request` в ветку `main`, затрагивающем файлы в `labs/lab6/` или сам workflow. Разворачивает Python 3.11, устанавливает зависимости из `requirements.txt` и запускает `pytest -v`. Если хотя бы один тест падает, сборка завершается с ошибкой и блокирует переход к деплою.
2. **Стадия CD (`deploy`)**: запускается только при `push` в ветку `main` и только после успешного завершения стадии `test` (`needs: test`). Выполняет скрипт `python deploy.py` и загружает каталог `labs/lab6/deployed/` в виде артефакта сборки `ttl-cache-release`.

## Что считается успешным деплоем и как проверить статус

* Успешным деплоем считается зелёный статус обеих джоб (`test` и `deploy`), вывод строки `Deployed TTLCache v1.0.0 ...` в логах шага `Run mock deploy script` и наличие загруженного артефакта `ttl-cache-release` с файлами `VERSION` и `deploy.log`.
* Проверить статус сборок можно по бейджу вверху этого файла или во вкладке **Actions** репозитория: https://github.com/Egoryaryshkin/intexsoft/actions
