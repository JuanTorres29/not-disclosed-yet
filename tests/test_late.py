"""The data are whole, the method finds the truth in a made-up world, and the README says what the code gives."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from late import READ_ON, YEAR, Notices, expected, month, past_answers, read, reading, same_age  # noqa: E402

README = (Path(__file__).resolve().parent.parent / "README.md").read_text(encoding="utf-8")


def test_every_breach_comes_out_after_it_happens():
    notices = read()
    assert len(notices.out) == 11396
    assert (notices.out >= notices.happened).all()
    assert dt.date.fromordinal(int(notices.out.min())).year == 2020


def test_a_made_up_world():
    """Ten breaches a day, disclosed after 120 days on average: the last quarter must come back whole."""
    rng = np.random.default_rng(7)
    happened = np.repeat(np.arange(month(2020, 1), month(2026, 1)), 10)
    notices = Notices(happened, happened + rng.exponential(120, len(happened)).astype(int))
    first, after = month(2024, 7), month(2024, 10)
    today = after + 52
    truth = notices.count(first, after, today + YEAR)
    assert notices.count(first, after, today) < 0.6 * truth
    assert abs(expected(notices, first, after, today, today + YEAR) / truth - 1) < 0.06


def test_nothing_from_after_the_reading_is_used():
    notices = read()
    today = dt.date(2025, 11, 22).toordinal()
    before = Notices(notices.happened[notices.out <= today], notices.out[notices.out <= today])
    first, after = month(2025, 7), month(2025, 10)
    assert expected(notices, first, after, today, today + YEAR) == expected(before, first, after, today, today + YEAR)


def test_the_readme_says_what_the_code_gives():
    notices = read()
    for quarter in (1, 2, 3):
        r = reading(notices, 2026, quarter)
        assert f"| Q{quarter} of 2026 | {r['public']} | {r['expected']} | {r['low']} to {r['high']} |" in README
        years = same_age(notices, quarter)
        assert f"| Q{quarter} | " + " | ".join(str(years[y]) for y in range(2022, 2027)) + " |" in README


def test_it_does_better_than_the_plain_count():
    answers = past_answers(read(), READ_ON - month(2026, 10) + 1)
    assert len(answers) == 55
    miss = [np.mean([abs(a[k] / a[3] - 1) for a in answers]) for k in (1, 2)]
    assert round(miss[0], 2) == 0.59 and round(miss[1], 2) == 0.14
