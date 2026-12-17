from datetime import date

from campanya.dates import parse_date_range


def test_full_date_range():
    start, end = parse_date_range(
        "20250131-20250202",
        today=date(2025, 3, 1),
    )
    assert start == date(2025, 1, 31)
    assert end == date(2025, 2, 2)


def test_four_digit_range_crosses_year():
    start, end = parse_date_range(
        "1201-0105",
        today=date(2025, 3, 1),
    )
    assert start == date(2024, 12, 1)
    assert end == date(2025, 1, 5)


def test_invalid_range_uses_fallback():
    start, end = parse_date_range(
        "invalid",
        today=date(2025, 3, 1),
        fallback_days=7,
    )
    assert start == date(2025, 2, 22)
    assert end == date(2025, 3, 1)
