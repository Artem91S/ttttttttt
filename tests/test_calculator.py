import pytest

from calculator import add_numbers


@pytest.mark.parametrize(
    ("a", "b", "total", "is_negative", "is_zero"),
    [
        (2, 3, 5, False, False),
        (-2, -3, -5, True, False),
        (5, -5, 0, False, True),
        (0, 0, 0, False, True),
        (1.5, -0.5, 1.0, False, False),
        (-1.5, 0.5, -1.0, True, False),
    ],
)
def test_add_numbers(a: float, b: float, total: float, is_negative: bool, is_zero: bool) -> None:
    result = add_numbers(a, b)
    assert result.total == total
    assert result.is_negative is is_negative
    assert result.is_zero is is_zero


@pytest.mark.parametrize(
    ("a", "b", "bad_type"),
    [("1", 2, "str"), (1, None, "NoneType"), (True, 1, "bool")],
)
def test_add_numbers_rejects_non_numbers(a: object, b: object, bad_type: str) -> None:
    with pytest.raises(TypeError, match=f"отримано {bad_type}$"):
        add_numbers(a, b)  # type: ignore[arg-type]
