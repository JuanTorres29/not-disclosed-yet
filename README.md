# Not disclosed yet

A data breach becomes public weeks or months after it happens. So the last quarters always look quiet, and
nobody can say yet whether this summer was worse than the last one. This is a reading that allows for what
is still to come out, and shows how often that kind of reading has been right.

![Breaches by quarter: public on 22 November 2026, and expected to come out within a year](figure.svg)

It covers four US states that publish both the day of the breach and the day of the notice: Indiana,
California, Washington and Oregon. 11,396 breaches since 2020, read on 22 November 2026.

- **Half of the breaches take more than 140 days to come out.** After 90 days, one in three is public.
- **What comes out today is old.** Of the 316 notices of October and November, 48% are about breaches from
  before July. Only 7% are about something from the last thirty days.
- **This summer is two thirds hidden.** 221 breaches of the third quarter are public. By November 2027 there
  should be about 585.

| Breaches of | Public on 22 November 2026 | Expected on 22 November 2027 | Range |
| --- | ---: | ---: | ---: |
| Q1 of 2026 | 386 | 477 | 456 to 503 |
| Q2 of 2026 | 307 | 472 | 431 to 532 |
| Q3 of 2026 | 221 | 585 | 494 to 811 |

A year on, the second quarter of 2025 stands at 388 and the third at 482.

## Is it a rise?

Probably. The fair comparison is at the same age, and since April this year has been ahead of every other
except the spring of 2023, when one hole in a file-transfer program (MOVEit) hit hundreds of organisations at once.

| Public on 22 November of its own year | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Q1 | 304 | 390 | 403 | 384 | 386 |
| Q2 | 269 | 411 | 236 | 269 | 307 |
| Q3 | 148 | 104 | 153 | 187 | 221 |

Two cautions. Chance alone gives a gap like the one between the last two summers about one time in ten. And
part of it may be speed: of the breaches from January to May, 23% were public within 45 days, against 18% a
year before.

## Has it been right?

For every three months since January 2021 we took what was public 53 days after they closed, which is how old
the third quarter is now, made the estimate, and looked one year later.

| Average miss | 55 readings since 2021 | 19 readings since 2024 |
| --- | ---: | ---: |
| The count as it is | 59% | 62% |
| The estimate | 14% | 10% |

Its worst was August to October of 2023: it said 145, and a year later there were 293. The ranges above hold
80% of those past answers.

## How it works

It is what insurers do for accidents nobody has claimed for yet, and what epidemiologists did to read AIDS
diagnoses before all the reports were in. Take every breach that was public when it was 90 days old, and ask
what part of them came out that very day. Do the same for every other age, chain the parts together, and you
know how much of the final count is public at each age. Divide what you see by that. It learns from the
notices of the last twelve months only. The same method, on AI incidents:
[counted-too-early](https://github.com/JuanTorres29/counted-too-early).

## What it does not say

- **How many breaches there are in the country.** These are four states, and only what has to be notified.
- **How many had an AI behind them.** The notices don't say. In the whole snapshot, 115 attacks out of 60,276
  are marked with a part played by AI, and half of those are dated on the first of a month: too few and too
  rough to do this with them.
- **Why.** More breaches, or more companies that comply, look the same here.

## Where the data come from

The portals of the four states, through the snapshot of 18 December 2026 of
[Breachcomber](https://paradigm3.org/research/breachcomber-about/), by Paradigm 3 (CC0), which brings together 26
sources and tells which notices are about the same breach. Its other states come without the day of the breach,
or have gaps. Washington's come from its Attorney General's Office, Consumer Protection Division.
[`data/notices.csv`](data/notices.csv) keeps three things of each breach: the state, the day it happened and
the day of its first notice. No names.

## Run it

```
pip install -r requirements.txt
python late.py            # every number above, and the figure
python -m pytest tests
```

The code is under the [MIT licence](LICENSE), and the data are CC0.
