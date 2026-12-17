from datetime import date, datetime, timedelta


def parse_date_range(
    tag: str,
    *,
    today: date | None = None,
    fallback_days: int = 7,
) -> tuple[date, date]:
    """Parse YYYYMMDD-YYYYMMDD or MMDD-MMDD; fall back to recent dates."""
    today = today or date.today()
    fallback_start = today - timedelta(days=fallback_days)

    try:
        start_text, end_text = tag.split("-", 1)
        year = str(today.year)

        if len(start_text) == 4 and len(end_text) == 4:
            start = datetime.strptime(year + start_text, "%Y%m%d").date()
            end = datetime.strptime(year + end_text, "%Y%m%d").date()
            if start > end:
                start = start.replace(year=start.year - 1)
        elif len(start_text) == 8 and len(end_text) == 8:
            start = datetime.strptime(start_text, "%Y%m%d").date()
            end = datetime.strptime(end_text, "%Y%m%d").date()
        else:
            raise ValueError

        if start > end:
            raise ValueError
        return start, end
    except (AttributeError, TypeError, ValueError):
        return fallback_start, today
