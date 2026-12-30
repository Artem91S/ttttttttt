"""Просте додавання чисел з перевіркою знаку та нуля.

Мутаційне тестування (mutmut)
=============================
mutmut створює «мутанти» — копії цього файлу, в яких один фрагмент коду
навмисно змінено (наприклад, `<` замінено на `<=`, або `a + b` на `a - b`).
Для кожного мутанта запускаються тести з `tests/test_calculator.py`:

- killed (вбитий) — хоча б один тест впав. Це добре: тести помічають зміну.
- survived (вижилий) — усі тести пройшли. Це сигнал, що тестів бракує.

Запуск і перегляд результатів:

    .venv/bin/mutmut run               # згенерувати мутанти і протестувати їх
    .venv/bin/mutmut results           # список: killed / survived
    .venv/bin/mutmut show <назва>      # diff конкретного мутанта

Назви мутантів мають вигляд `calculator.x_<функція>__mutmut_<N>`.
Функції, які мутуються: `add_numbers` і `_ensure_number`.

Мутанти `_ensure_number` (перевірка типу):
  mutmut_1  `or` → `and` в умові `isinstance(value, bool) or not ...`
            — bool більше не відхиляється або відхиляється некоректно.
  mutmut_2  `not isinstance(...)` прибрано (`or isinstance(...)`)
            — нечислові значення вважаються правильними.
  mutmut_3  текст помилки замінено на `None` — перевіряється повідомлення.
  mutmut_4  у тексті помилки `type(value)` замінено на `type(None)`.

Мутанти `add_numbers` (додавання і результат):
  mutmut_1  `_ensure_number(a)` → `_ensure_number(None)` — перевірка першого аргументу.
  mutmut_2  `_ensure_number(b)` → `_ensure_number(None)` — перевірка другого аргументу.
  mutmut_3  `total = a + b` → `total = None` — сума втрачена.
  mutmut_4  `total = a + b` → `total = a - b` — неправильна операція.
  mutmut_5  `total=total` → `total=None` в AddResult — поле суми зіпсовано.
  mutmut_6  `is_negative=...` → `None` — поле «від'ємне» зіпсовано.
  mutmut_7  `is_zero=...` → `None` — поле «нуль» зіпсовано.
  mutmut_8  аргумент `total=` прибрано з `AddResult(...)`.
  mutmut_9  аргумент `is_negative=` прибрано з `AddResult(...)`.
  mutmut_10 аргумент `is_zero=` прибрано з `AddResult(...)`.
  mutmut_11 `total < 0` → `total <= 0` — нуль помилково «від'ємний».
  mutmut_12 `total < 0` → `total < 1` — дрібні від'ємні числа не визначаються.
  mutmut_13 `total == 0` → `total != 0` — поле «нуль» інвертовано.
  mutmut_14 `total == 0` → `total == 1` — перевірка на нуль зіпсована.
"""

from typing import NamedTuple


class AddResult(NamedTuple):
    total: float
    is_negative: bool
    is_zero: bool


def _ensure_number(value: object) -> None:
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise TypeError(f"Очікується число, отримано {type(value).__name__}")


def add_numbers(a: float, b: float) -> AddResult:
    """Додає два числа і повертає суму разом із перевірками.

    is_negative — чи від'ємна сума; is_zero — чи сума дорівнює нулю.
    Викидає TypeError, якщо один з аргументів не є числом.
    """
    _ensure_number(a)
    _ensure_number(b)
    total = a + b
    return AddResult(total=total, is_negative=total < 0, is_zero=total == 0)
