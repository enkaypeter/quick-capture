"""Date ranges for the reports page and CSV export (SOTS-20).

Ranges are worked out in UTC, the same clock the interaction timestamps are
stored in. A range is a half-open window: ``start`` is included, ``end`` is not.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from typing import Mapping, Optional

ALL_TIME = "all_time"
THIS_MONTH = "this_month"
LAST_MONTH = "last_month"
LAST_12_MONTHS = "last_12_months"
CUSTOM = "custom"

PRESET_LABELS = {
    ALL_TIME: "All time",
    THIS_MONTH: "This month",
    LAST_MONTH: "Last month",
    LAST_12_MONTHS: "Last 12 months",
}


def _format_date(value: date) -> str:
    return f"{value.day} {value.strftime('%b %Y')}"


@dataclass(frozen=True)
class ReportRange:
    key: str
    label: str
    date_from: Optional[date] = None
    date_to: Optional[date] = None  # inclusive

    @property
    def start(self) -> Optional[datetime]:
        if self.date_from is None:
            return None
        return datetime.combine(self.date_from, time.min, tzinfo=UTC)

    @property
    def end(self) -> Optional[datetime]:
        """Exclusive upper bound: midnight at the start of the day after date_to."""
        if self.date_to is None:
            return None
        return datetime.combine(self.date_to + timedelta(days=1), time.min, tzinfo=UTC)

    @property
    def description(self) -> str:
        if self.date_from is None:
            return "Every interaction on record"
        return f"{_format_date(self.date_from)} to {_format_date(self.date_to)}"

    @property
    def query(self) -> dict:
        """URL parameters that reproduce this range."""
        if self.key == CUSTOM:
            return {"from": self.date_from.isoformat(), "to": self.date_to.isoformat()}
        if self.key == ALL_TIME:
            return {}
        return {"range": self.key}

    @property
    def csv_filename(self) -> str:
        if self.date_from is None:
            return "sots-report-all-time.csv"
        return f"sots-report-{self.date_from.isoformat()}_to_{self.date_to.isoformat()}.csv"


def parse_report_range(args: Mapping[str, str], today: Optional[date] = None) -> ReportRange:
    """Build a range from request arguments. Raises ValueError with a user-facing message."""
    today = today or datetime.now(UTC).date()

    raw_from = (args.get("from") or "").strip()
    raw_to = (args.get("to") or "").strip()
    if raw_from or raw_to:
        if not (raw_from and raw_to):
            raise ValueError("Choose both a start date and an end date.")
        try:
            date_from = date.fromisoformat(raw_from)
            date_to = date.fromisoformat(raw_to)
        except ValueError:
            raise ValueError("Enter the dates as day, month and year.") from None
        if date_from > date_to:
            raise ValueError("The start date must be on or before the end date.")
        return ReportRange(CUSTOM, "Custom range", date_from, date_to)

    key = (args.get("range") or ALL_TIME).strip()
    if key == ALL_TIME:
        return ReportRange(ALL_TIME, PRESET_LABELS[ALL_TIME])
    if key == THIS_MONTH:
        first = today.replace(day=1)
        return ReportRange(key, PRESET_LABELS[key], first, _end_of_month(first))
    if key == LAST_MONTH:
        first = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
        return ReportRange(key, PRESET_LABELS[key], first, _end_of_month(first))
    if key == LAST_12_MONTHS:
        # The 365 days up to and including today.
        return ReportRange(key, PRESET_LABELS[key], today - timedelta(days=364), today)
    raise ValueError("That date range is not recognised.")


def _end_of_month(first_of_month: date) -> date:
    next_month = (first_of_month + timedelta(days=32)).replace(day=1)
    return next_month - timedelta(days=1)
