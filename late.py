"""How many data breaches have already happened and are not public yet?

    python late.py                    the tables of the README, and figure.svg
    python late.py --take FOLDER      rebuild data/notices.csv from a Breachcomber snapshot

A breach is disclosed weeks or months after it happens, so the last quarters always look quiet.
The correction is the one that insurers use for accidents nobody has claimed for yet. Take every
breach that was public when it was 90 days old, and ask what part of them came out that very day.
Do the same for every other age, chain the parts together, and you know how much of the final
count is public at each age. Divide what you see by that.
"""
import csv
import datetime as dt
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
READ_ON = dt.date(2026, 11, 22).toordinal()  # the last full week in the list of Indiana
LONGEST = 1460                               # four years: later notices are left out of every estimate
WINDOW, YEAR = 365, 365                      # learn from the notices of the last twelve months only


class Notices:
    """The day each breach happened and the day the first notice about it came out."""

    def __init__(self, happened, out):
        self.happened, self.out = np.asarray(happened, dtype=int), np.asarray(out, dtype=int)

    def count(self, first, after, today):
        """Breaches from day `first` until the day before `after` that were public on `today`."""
        return int(((self.happened >= first) & (self.happened < after) & (self.out <= today)).sum())


def read(states=None):
    with open(HERE / "data" / "notices.csv", encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if states is None or r["state"] in states]
    number = lambda text: dt.date.fromisoformat(text).toordinal()  # noqa: E731
    return Notices([number(r["happened"]) for r in rows], [number(r["disclosed"]) for r in rows])


def curve(notices, today):
    """share[d]: part of the breaches public at four years old that were already public at d days old."""
    since = today - WINDOW
    seen = notices.out <= today
    happened, out = notices.happened[seen], notices.out[seen]
    delay, new = out - happened, out > since
    part = np.zeros(LONGEST + 1)
    for d in np.unique(delay[new & (delay > 0) & (delay <= LONGEST)]):
        turned_d = (happened + d > since) & (happened + d <= today)
        part[d] = min((new & (delay == d)).sum() / (turned_d & (delay <= d)).sum(), 0.99)
    later = np.cumsum(np.log1p(-part)[::-1])[::-1]
    return np.exp(np.append(later[1:], 0.0))


def expected(notices, first, after, today, later):
    """What will be public on `later` about the breaches of those days, judged only from what is public on `today`."""
    share, days = curve(notices, today), np.arange(first, after)
    at = lambda day: share[np.minimum(day - days, LONGEST)].sum()  # noqa: E731
    return notices.count(first, after, today) * at(later) / at(today)


def month(year, m):
    """First day of a month; month 13 is January of the next year."""
    return dt.date(year + (m - 1) // 12, (m - 1) % 12 + 1, 1).toordinal()


def past_answers(notices, wait, until=READ_ON):
    """The same estimate for every three months since 2021, read `wait` days after they closed:
    (first day, public that day, estimate, public one year later)."""
    rows = []
    for m in range(1, 80):
        first, after = month(2021, m), month(2021, m + 3)
        today = after - 1 + wait
        if today + YEAR > until:
            return rows
        rows.append((first, notices.count(first, after, today), expected(notices, first, after, today, today + YEAR),
                     notices.count(first, after, today + YEAR)))


def reading(notices, year, quarter, today=READ_ON):
    """A quarter of 2025 or 2026: public today, expected a year from now, and the range of 80% of the past answers."""
    first, after = month(year, 3 * quarter - 2), month(year, 3 * quarter + 1)
    guess = expected(notices, first, after, today, today + YEAR)
    ratios = [real / g for _, _, g, real in past_answers(notices, today - after + 1)]
    low, high = np.quantile(ratios, 0.1, method="lower"), np.quantile(ratios, 0.9, method="higher")
    seen = notices.count(first, after, today)
    return dict(quarter=f"{year} Q{quarter}", public=seen, expected=round(guess),
                low=max(seen, round(guess * low)), high=round(guess * high), times=len(ratios))


def same_age(notices, quarter, years=range(2021, 2027)):
    """That quarter of each year, as it stood on 22 November of its own year."""
    return {y: notices.count(month(y, 3 * quarter - 2), month(y, 3 * quarter + 1), dt.date(y, 11, 22).toordinal()) for y in years}


def figure(rows):
    """Bars by quarter of the breach: public today, and what is still to come out."""
    w, h, left, right, top, bottom, most = 720, 380, 40, 12, 58, 42, 800
    ink, soft, rule, dark, pale = "#14181d", "#4b5560", "#dfe4ea", "#1b5fa8", "#b9d0e8"
    y = lambda v: h - bottom - v / most * (h - top - bottom)  # noqa: E731
    out = []

    def text(x, at, words, color=ink, size=11, anchor="middle", bold=False):
        out.append(f'<text x="{x:.1f}" y="{at:.1f}" fill="{color}" font-size="{size}" text-anchor="{anchor}" '
                   f'font-weight="{600 if bold else 400}">{words}</text>')

    for v in range(0, most + 1, 200):
        out.append(f'<line x1="{left}" x2="{w - right}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{rule if v else soft}"/>')
        text(left - 6, y(v) + 4, v, soft, 10.5, "end")
    text(4, 15, "Breaches, by the quarter in which they happened", ink, 12, "start", True)
    for x, color, words in ((4, dark, "public on 22 November 2026"), (200, pale, "expected to come out within a year")):
        out.append(f'<rect x="{x}" y="27" width="11" height="11" rx="2" fill="{color}"/>')
        text(x + 17, 37, words, soft, 11, "start")
    out.append(f'<line x1="430" x2="430" y1="26" y2="39" stroke="{ink}" stroke-width="1.5"/>')
    text(438, 37, "80% of the past answers fell inside", soft, 11, "start")
    step = (w - left - right) / len(rows)
    for i, r in enumerate(rows):
        x, wide = left + step * i + step * 0.17, step * 0.66
        middle = x + wide / 2
        out.append(f'<rect x="{x:.1f}" y="{y(r["public"]):.1f}" width="{wide:.1f}" height="{y(0) - y(r["public"]):.1f}" fill="{dark}"/>')
        if r["expected"] - r["public"] > 4:
            out.append(f'<path d="M{x:.1f} {y(r["public"]) - 2:.1f}V{y(r["expected"]) + 4:.1f}q0 -4 4 -4h{wide - 8:.1f}q4 0 4 4'
                       f'V{y(r["public"]) - 2:.1f}z" fill="{pale}"/>')
        if r["high"] - r["low"] > 25:
            out.append(f'<line x1="{middle:.1f}" x2="{middle:.1f}" y1="{y(r["low"]):.1f}" y2="{y(r["high"]):.1f}" stroke="{ink}" stroke-width="1.5"/>')
        text(middle, y(max(r["high"] if r["high"] - r["low"] > 25 else 0, r["expected"])) - 7, r["expected"], ink, 11, bold=True)
        if r["public"] < r["expected"] - 4:
            text(middle, y(r["public"]) + 15, r["public"], "#fff", 11)
        text(middle, h - bottom + 16, r["quarter"][5:], soft, 11)
        if r["quarter"].endswith("Q1") or i == 0:
            text(middle, h - bottom + 32, r["quarter"][:4], ink, 11, bold=True)
    (HERE / "figure.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="IBM Plex Sans, Segoe UI, Helvetica, Arial, '
        f'sans-serif" role="img" aria-label="Breaches by quarter: public today and expected within a year">\n'
        f'<rect width="{w}" height="{h}" fill="#fff"/>\n' + "\n".join(out) + "\n</svg>\n", encoding="utf-8", newline="\n")


def take(folder):
    """Breachcomber's page carries its data. `records.pkl` is one row per notice: source, incident and the two days."""
    import pandas as pd
    rows = pd.read_pickle(Path(folder) / "records.pkl")
    states = {"in_ag": "Indiana", "ca_ag": "California", "wa_ag": "Washington", "or_doj": "Oregon"}
    rows = rows[rows.source.isin(states) & rows.event.notna() & rows.reported.notna()].sort_values(["reported", "incident"])
    first = rows.groupby("incident").agg(state=("source", "first"), happened=("event", "first"), disclosed=("reported", "first"))
    first = first[first.disclosed >= first.happened].sort_values(["disclosed", "happened", "state"])
    with open(HERE / "data" / "notices.csv", "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(("state", "happened", "disclosed"))
        out.writerows((states[r.state], r.happened.date(), r.disclosed.date()) for r in first.itertuples())
    print(len(first), "breaches")


def main():
    notices = read()
    share = curve(notices, READ_ON)
    print("Public after 30, 60, 90, 180 and 365 days:", *(f"{share[d]:.0%}" for d in (30, 60, 90, 180, 365)),
          "- half of them after", int(np.argmax(share >= 0.5)), "days")
    rows = [reading(notices, y, q) for y in (2024, 2025, 2026) for q in (1, 2, 3, 4) if (y, q) != (2026, 4)]
    for r in rows:
        print("  {quarter}: {public} public, {expected} expected within a year, {low} to {high} ({times} past answers)".format(**r))
    for q in (1, 2, 3):
        print(f"  Q{q} of each year, on 22 November of that year:", same_age(notices, q))
    for name, a, b in (("2025", (2025, 10, 1), (2025, 11, 22)), ("2026", (2026, 10, 1), (2026, 11, 22))):
        a, b = dt.date(*a).toordinal(), dt.date(*b).toordinal()
        new = (notices.out >= a) & (notices.out <= b)
        old = new & (notices.happened < dt.date(int(name), 7, 1).toordinal())
        print(f"  Notices from 1 October to 22 November {name}: {new.sum()}, {old.sum() / new.sum():.0%} about breaches from before July, "
              f"{(new & (notices.out - notices.happened <= 30)).sum() / new.sum():.0%} about the last 30 days")
    answers = past_answers(notices, 53)
    for name, part in (("since 2021", answers), ("since 2024", [a for a in answers if a[0] >= month(2024, 1)])):
        miss = lambda k: np.mean([abs(a[k] / a[3] - 1) for a in part])  # noqa: E731
        print(f"  Read 53 days after the quarter closes, {len(part)} times {name}: the count misses by {miss(1):.0%}, the estimate by {miss(2):.0%}")
    figure(rows)


if __name__ == "__main__":
    take(sys.argv[2]) if sys.argv[1:2] == ["--take"] else main()
