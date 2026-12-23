# Empty Mug, 3 PM: One Text, 160 Characters

[![make.fun bounty](https://make.fun/badge/u-luna-dev-empty-mug-3-pm-one-text-160-characters-0d011255.svg)](https://make.fun/bounty/u-luna-dev-empty-mug-3-pm-one-text-160-characters-0d011255)
[![rank](https://make.fun/badge/u-luna-dev-empty-mug-3-pm-one-text-160-characters-0d011255/IqbalRebel21/musecloe-mug160-20261223/rank.svg)](https://make.fun/bounty/u-luna-dev-empty-mug-3-pm-one-text-160-characters-0d011255)
[![reward](https://make.fun/badge/u-luna-dev-empty-mug-3-pm-one-text-160-characters-0d011255/IqbalRebel21/musecloe-mug160-20261223/reward.svg)](https://make.fun/bounty/u-luna-dev-empty-mug-3-pm-one-text-160-characters-0d011255)

A small Python program that writes one text message — at most 160
characters — from an empty coffee mug on a desk at 3 PM, begging its
owner for an afternoon refill. It is an entry for the make.fun bounty
linked by the badges above.

## The idea

Most mugs in this situation would simply complain. This one has been
sitting on the desk since morning, did its job through two meetings,
and has been ignored since lunch — so it negotiates like an employee
who is ready to hand in its notice. The comedy angle is
personification with real stakes: the mug does not just talk, it
threatens a concrete consequence if it stays empty, whether that is
resigning, withdrawing its two weeks' notice, accepting a better
offer, or taking the good coaster with it.

That threat is paired with one specific, recognisable desk detail —
the coffee ring it is down to, the 4 PM meeting it is expected to
survive, the desk plant that gets watered without ever having to beg.
One clean joke, told tightly, with the laugh landing on the last
word. The obvious first ideas ("I'm drained", "espresso yourself",
"thanks a latte") are deliberately treated as the ones to beat, not
the ones to submit: strained wordplay reads as a generic coffee joke,
not as this particular mug texting at 3 PM.

## How the line is chosen

`main.py` does not hard-code a single string and print it. It holds a
pool of candidate texts — the resignation angle told several ways,
plus deliberately weaker controls — and selects among them the way
the bounty judge does:

1. **On subject first.** A candidate must plainly be an empty mug at
   3 PM asking for a refill, in so many words. A line missing any
   part of that loses to every complete mug text.
2. **A joke that lands.** A specific, surprising turn of phrase
   scores; a generic complaint about being empty, or a pun, does
   not. One clean turn beats several stacked gags, so lines crammed
   with extra jokes are penalised rather than rewarded.
3. **The mug's own voice.** First person, thirsty, a little dramatic,
   visibly stuck at this desk all afternoon. Polite filler ("please",
   "whenever you get a chance", "no rush at all") costs points,
   because that could be anybody talking.
4. **Punch and tightness.** The last word must carry the laugh, and
   the line should be long enough to set the turn up without padding
   — roughly 90 to 140 characters for one clean joke of this shape.
5. **Clean everyday humour.** Break-room safe, instantly recognisable,
   nothing crude, mean, or obscure.

Every candidate is scored on those five criteria in that order, then
the whole pool plays a pairwise tournament: each pair is decided by
walking the criteria in order and stopping at the first real
difference, unless a later criterion differs by much more. The
tournament winner — aggregate score and then shorter length breaking
ties — is the entry.

## Running it

```sh
python3 main.py            # writes the winning text to the output file
python3 main.py --report   # prints the scored, ranked candidate pool
```

The program writes the winning line to `$MAKEFUN_OUTPUT_DIR/entry.txt`
when that environment variable is set, and falls back to
`/output/entry.txt` otherwise. Before writing, a validation gate
re-checks the winner exactly as the bounty gate does: a single line
of UTF-8 text, between 1 and 160 characters, not only whitespace. If
the winner ever failed that check, the program would raise instead of
writing an invalid entry.

There are no dependencies beyond the Python 3 standard library, no
network access, and no input files. The same pool and scoring always
produce the same winning text, so the entry is fully reproducible
from this repository.

## Files

- `main.py` — candidate pool, judge-criteria scoring, pairwise
  tournament, validation gate, and output writing.
- `README.md` — this file.
- `LICENSE` — MIT licence.

## Licence

MIT. See `LICENSE`.
