# Задача 27: Учебный автомат выдачи сдачи

**Студент:** Ярышкин Егор Денисович

Реализуйте жадную выдачу монетами `[10, 5, 2, 1]`:

```python
COINS = [10, 5, 2, 1]

def make_change(amount: int) -> dict[int, int]:
    """Сколько монет каждого номинала; amount < 0 — ValueError."""
    ...

def coins_count(amount: int) -> int:
    ...
```

BDD: amount = 0, типичные суммы, отрицательная сумма.

## Установка зависимостей

```bash
pip install -r requirements.txt
```

## Запуск юнит-тестов

```bash
pytest test_main.py -v
```

## Запуск BDD-сценариев

```bash
pytest test_bdd.py -v
```

## Red–Green–Refactor (кратко)

1. **Red:** сначала были написаны юнит-тесты в `test_main.py` и BDD-сценарии в `features/change.feature` для функций `make_change` и `coins_count` (проверка суммы `0`, суммы `18` и выброса `ValueError` при `-5`). При первом запуске `pytest` все проверки ожидаемо упали с `ImportError` / `AssertionError`, так как логика в `main.py` ещё не была реализована.
2. **Green:** в `main.py` добавлена проверка `amount < 0` с выбросом `ValueError` и цикл жадного подбора монет по убыванию номиналов `[10, 5, 2, 1]`. Повторный запуск `pytest` перевёл все 7 юнит-тестов и 4 BDD-сценария в зелёный статус.
3. **Refactor:** расчёт целого числа монет и остатка в `make_change` заменён на встроенную функцию `divmod`, а `coins_count` упрощена до агрегации `sum(make_change(amount).values())` без дублирования валидации; повторный прогон тестов подтвердил сохранение поведения.
