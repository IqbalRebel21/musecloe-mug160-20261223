#!/usr/bin/env python3
"""Empty Mug, 3 PM: One Text, 160 Characters (make.fun one-liner entry).

The program writes a single text message, at most 160 characters, in the
first person of an empty coffee mug stuck on a desk at 3 PM, begging its
owner for an afternoon refill.

How the line was chosen
-----------------------
The house judge compares two mug texts at a time and weighs them, most
important first:

  1. On subject: it plainly IS a text from an empty mug at 3 PM asking
     for a refill. Anything that is not a mug asking for a drink loses
     to any mug text that is.
  2. A joke that actually lands, with a specific and surprising turn of
     phrase rather than a generic complaint about being empty.
  3. A voice that sounds like the mug itself: thirsty, a little
     dramatic, and stuck at a desk all afternoon.
  4. Punch and tightness: every word earns its place inside the
     160-character limit and the last words carry the laugh.
  5. Clean everyday humour that would get a smile in a break room,
     with nothing crude, mean, or obscure.

The brief also warns that a text stuffed with extra jokes is not better
than one clean joke told well, and that length for its own sake does not
count. So the pool below is built around ONE angle, told several ways,
instead of stacking unrelated gags into a single line.

The angle: the mug negotiates like an employee
----------------------------------------------
The first three ideas anyone writes for this prompt -- "I'm drained",
"espresso yourself", "thanks a latte" -- are in the pool only as
controls that must lose. The working angle gives the mug the one
motivation a desk object would really have by 3 PM: it has done its
job all morning, it has been ignored since lunch, and it is ready to
hand in its notice. Personification alone is not the joke; the joke
needs stakes, so the mug does not merely talk, it threatens a concrete
consequence -- resigning, withdrawing its notice, accepting a better
offer, taking the good coaster with it.

Two comedy levers are stacked, per winner analysis of one-liner
bounties: personification with real stakes (the mug can quit, and
quitting costs the owner something) and one specific, recognisable
desk detail (the coffee-ring stain it is down to, the 4 PM meeting it
is supposed to survive, the desk plant that gets watered without ever
having to beg, the good coaster). The setup must stay honest -- empty
mug, 3 PM, refill requested in so many words -- while the last word
carries the punch, because a laugh that lands mid-sentence lets the
reader stop listening before the line ends.

Selection method
----------------
Every candidate is scored against the judge's five criteria, in the
judge's order, with the earlier criteria weighted heaviest. The scored
pool then plays a full pairwise tournament: each pair is decided by
walking the criteria in order and stopping at the first real
difference, exactly as the brief instructs the judge to do, unless a
later criterion differs by much more. The tournament winner is checked
against the gate (one line, UTF-8, 1-160 characters, not only
whitespace) and written to $MAKEFUN_OUTPUT_DIR/entry.txt, falling back
to /output/entry.txt.
"""

import os
import re
import sys
from itertools import combinations

MAX_CHARS = 160

# ---------------------------------------------------------------------------
# Candidate pool. One angle -- the mug as an employee negotiating its
# resignation -- told several ways, plus weaker controls (generic coffee
# puns and plain pleas) that must lose. If a control ever wins, the
# scoring below is broken and the run should be investigated, not shipped.
# ---------------------------------------------------------------------------
CANDIDATES = [
    # Resignation threats with a concrete, visual consequence.
    "It's 3pm, I'm empty, and I'm resigning to join the desk plant. "
    "Refill me — it gets water daily.",
    "3pm, empty, and opening negotiations: refill me now, or I accept "
    "the desk plant's offer. It never has to beg.",
    "It's 3pm and I'm empty. This is my two weeks' notice; refill me "
    "and I'll withdraw it before your 4pm meeting.",
    "Refill me: it's 3pm, I'm empty, and my severance demand is one "
    "coffee. Refuse, and I resign to the sink.",
    "It's 3pm, I'm empty — down to a coffee ring and regrets. Refill "
    "me or I resign before your 4pm meeting, taking the good coaster.",
    "3pm. I'm empty, and the desk plant just got watered again. "
    "Refill me or I'm transferring to its department.",
    # Negotiation / counter-offer framings.
    "It's 3pm, I'm empty, and here's my counter-offer: one refill, "
    "and I won't tell the other mugs you drink decaf.",
    "Refill me. It's 3pm, I'm empty, and I've unionised with the "
    "teaspoons. Our first demand is coffee.",
    "It's 3pm and I'm empty. Refill me, or my performance review "
    "mentions you by name.",
    "3pm, still empty. I'm not asking for a raise, just a refill — "
    "the plant gets water for doing nothing.",
    # The mug keeping score of the afternoon.
    "It's 3pm, I'm empty, and I've watched you refill your water "
    "bottle twice. Refill me before I file that under favouritism.",
    "Refill me: it's 3pm, I'm empty, and all that's left of me is a "
    "stain shaped like your 4pm meeting.",
    "It's 3pm and I'm empty. Refill me, or I spend your 4pm meeting "
    "being the only one here who's honest about it.",
    # Deliberately weaker controls: puns and plain pleas.
    "I'm empty and it's 3pm, please refill me, I'm feeling drained.",
    "Espresso yourself: it's 3pm, I'm empty, refill me a latte.",
    "Please refill me, it is 3pm and I am an empty mug on your desk.",
    "Coffee now. It's 3pm. I'm empty. You know what to do.",
    "It's 3pm, I'm empty, and I would really like some more coffee "
    "please, whenever you get a chance, no rush at all.",
]

# --- Feature vocabularies ---------------------------------------------------
# Words that can only belong to this mug's physical desk life.
MUG_SPECIFIC = (
    "desk plant", "coaster", "coffee ring", "stain", "sink",
    "teaspoons", "other mugs", "water bottle", "down to",
)
# Recognisable slow-afternoon office details.
OFFICE_EVERYDAY = (
    "4pm meeting", "performance review", "unionised", "severance",
    "two weeks' notice", "counter-offer", "negotiations", "department",
    "favouritism", "decaf", "raise",
)
# The surprising turn: the mug acting on its threat, not just complaining.
TURN_MARKERS = (
    "resigning", "resign", "join the desk plant", "accept the desk "
    "plant's offer", "withdraw it", "severance demand", "transferring",
    "unionised", "counter-offer", "opening negotiations",
    "taking the good coaster", "mentions you by name",
)
# Last words that pay the joke off instead of trailing away.
PAYOFF_LAST_WORDS = {
    "daily", "beg", "meeting", "sink", "coaster", "department",
    "decaf", "coffee", "name", "nothing", "favouritism", "it",
}
# Strained wordplay and filler the brief devalues.
STRAINED_PUNS = ("drained", "espresso yourself", "a latte",
                 "brew-tiful", "mug-nificent", "depresso")
FILLER = ("please", "really", "whenever", "no rush", "just",
          "would like", "at all")


def _contains(text, phrases):
    return sum(1 for phrase in phrases if phrase in text)


def score(text):
    """Score one candidate on the judge's five criteria, in order.

    Returns a tuple of five floats, one per criterion, so pairwise
    comparison can walk them in the judge's order. Higher is better.
    """
    low = text.lower()
    words = re.findall(r"[a-z0-9']+", low)
    last_word = words[-1] if words else ""

    # 1. On subject: empty mug, 3 PM, refill asked for in so many words.
    #    This is a gate in disguise -- a line missing any leg of the
    #    tripod should lose to every complete mug text.
    subject = 0.0
    if "3pm" in low or "3 pm" in low:
        subject += 3.0
    if "empty" in low or "down to" in low:
        subject += 3.0
    if "refill" in low:
        subject += 3.0
    if low.startswith(("it's 3pm", "3pm", "refill me")):
        subject += 1.0  # reads like a text that just buzzed in

    # 2. A joke that lands: a specific surprising turn, not a generic
    #    complaint. One clean turn beats several stacked gags, so the
    #    second and third turn markers add progressively less, and a
    #    line crammed with them is penalised as stuffed.
    turns = _contains(low, TURN_MARKERS)
    specific = _contains(low, MUG_SPECIFIC) + _contains(low, OFFICE_EVERYDAY)
    joke = 0.0
    if turns >= 1:
        joke += 4.0
    if turns >= 2:
        joke += 1.5
    if turns >= 4:
        joke -= 2.0  # stuffed with extra jokes, per the brief
    joke += min(specific, 3) * 1.2
    joke -= _contains(low, STRAINED_PUNS) * 4.0

    # 3. The mug's own voice: first person, thirsty, a little dramatic,
    #    stuck at the desk. Threats and demands read as this mug;
    #    polite requests read as anybody.
    voice = 0.0
    voice += min(low.count(" i'") + low.count(" i'm") + low.count(" i "),
                 4) * 0.8
    if any(marker in low for marker in
           ("resign", "notice", "demand", "negotiat", "counter-offer",
            "unionised", "or i", "or my")):
        voice += 2.5  # dramatic, with something at stake
    if "desk" in low or "plant" in low or "coaster" in low:
        voice += 1.0  # visibly stuck at this desk all afternoon
    voice -= _contains(low, FILLER) * 1.2

    # 4. Punch and tightness: the last word carries the laugh, and the
    #    line is long enough to set the turn up but not padded. The
    #    sweet spot for one clean joke here is roughly 90-140 chars;
    #    far shorter starves the setup, far longer trails off.
    punch = 0.0
    if last_word in PAYOFF_LAST_WORDS:
        punch += 4.0
    length = len(text)
    if 90 <= length <= 140:
        punch += 3.0
    elif 70 <= length <= 155:
        punch += 1.5
    punch -= _contains(low, FILLER) * 0.8
    # A punch buried mid-line, with a flat tail after it, loses force.
    if text.rstrip().endswith((".", "!")) and len(words) >= 14:
        punch += 0.5

    # 5. Clean everyday humour: break-room safe, nothing crude, mean,
    #    or obscure. The whole pool is clean; this criterion mostly
    #    rewards the instantly recognisable desk scene.
    clean = 2.0
    clean += min(_contains(low, OFFICE_EVERYDAY), 2) * 0.7
    clean -= _contains(low, STRAINED_PUNS) * 1.5

    return (subject, joke, voice, punch, clean)


# Criterion weights for the aggregate ranking: the judge's order, with
# on-subject dominant and the joke next, as the brief insists.
WEIGHTS = (5.0, 4.0, 2.5, 2.0, 1.0)


def total(scores):
    return sum(weight * value for weight, value in zip(WEIGHTS, scores))


def beats(a_scores, b_scores):
    """Decide one pairwise game the way the brief tells the judge to.

    Walk the criteria in order; the first real difference decides,
    unless a later criterion differs by much more (here: a later gap
    at least three times the first gap overturns it).
    """
    first_gap = None
    first_winner = None
    for a_value, b_value in zip(a_scores, b_scores):
        gap = a_value - b_value
        if abs(gap) < 0.25:
            continue
        if first_gap is None:
            first_gap = abs(gap)
            first_winner = gap > 0
        elif (gap > 0) != first_winner and abs(gap) >= 3 * first_gap:
            return gap > 0
    if first_winner is not None:
        return first_winner
    return total(a_scores) >= total(b_scores)


def choose(candidates):
    """Score the pool, run the pairwise tournament, return the winner."""
    scored = [(text, score(text)) for text in candidates]
    wins = {text: 0 for text, _ in scored}
    for (a_text, a_scores), (b_text, b_scores) in combinations(scored, 2):
        if beats(a_scores, b_scores):
            wins[a_text] += 1
        else:
            wins[b_text] += 1
    # Tournament wins first; aggregate weighted score breaks ties, then
    # the shorter text, mirroring the competition's own tie-break.
    ranked = sorted(
        scored,
        key=lambda item: (-wins[item[0]], -total(item[1]), len(item[0])),
    )
    return ranked, wins


def validate(text):
    """The gate: one line of UTF-8, 1-160 characters, not only space."""
    if not isinstance(text, str):
        raise ValueError("entry is not text")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if not text.strip():
        raise ValueError("entry is only whitespace")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, limit is {MAX_CHARS}")
    text.encode("utf-8")  # raises if not encodable
    return text


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    ranked, wins = choose(CANDIDATES)
    winner = validate(ranked[0][0])

    if "--report" in argv:
        for text, scores in ranked:
            print(f"{wins[text]:2d} wins  {total(scores):6.1f}  "
                  f"{len(text):3d} chars  {text}")
        print(f"\nWinner ({len(winner)} chars): {winner}")
        return 0

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(winner + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
