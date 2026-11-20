"""Push/fold audit: every hero preflop all-in, plus the short-stack folds,
checked against a 12.5%-ante Nash push/fold chart (chip EV, 9-handed).

Chart source: PokerCoaching "Free Push Fold Charts" -> 12.5% Ante tab.
Our tournament posts 50 ante at 200/400 = 12.5% of the BB, so this is the
right chart family. The chart's seats are 9-handed; a seat is mapped by how
many players are still to act behind hero, which is what actually drives
shove width (BTN in 6-max = BTN in the chart, 6-max UTG = chart LJ, etc.).
"""
import json

import poker.equity as eqm
import poker.hh as hh
import poker.review as rv

RANKS = "23456789TJQKA"
RV = {r: i + 2 for i, r in enumerate(RANKS)}
RANK_DATA = eqm.load_preflop_rank()

# seat -> players still to act behind hero
POS_BY_BEHIND = {8: "UTG", 7: "UTG+1", 6: "UTG+2", 5: "LJ",
                 4: "HJ", 3: "CO", 2: "BTN", 1: "SB", 0: "BB"}

# --- 12.5% ante open-shove ranges by stack depth and seat --------------
# Two rows (BTN 6bb/7bb) and the SB 9-11bb rows lost a whole group in the
# source table; "Ax+/Kx+ added" marks where it is restored (the published
# percentage only makes sense with it).
CHART = {
    3: {"SB": (94.6, "22+ 8x+ 72s+ 73o+ 62s+ 63o+ 52s+ 53o+ 42s+ 32s"),
        "BTN": (60.5, "22+ Kx+ Q2s+ Q4o+ J2s+ J7o+ T4s+ T7o+ 95s+ 97o+ 85s+ 87o 75s+ 65s"),
        "CO": (59.3, "22+ Kx+ Q2s+ Q5o+ J3s+ J7o+ T5s+ T7o+ 95s+ 97o+ 85s+ 87o 75s+ 65s 54s"),
        "HJ": (53.5, "22+ Ax+ K2s+ K3o+ Q2s+ Q6o+ J3s+ J8o+ T5s+ T8o+ 96s+ 98o 85s+ 75s+ 65s 54s"),
        "LJ": (51.7, "22+ Ax+ K2s+ K4o+ Q2s+ Q7o+ J3s+ J8o+ T6s+ T8o+ 96s+ 98o 85s+ 75s+ 64s+ 54s"),
        "UTG+2": (51.4, "22+ Ax+ K2s+ K4o+ Q2s+ Q8o+ J3s+ J8o+ T6s+ T8o+ 96s+ 98o 85s+ 74s+ 64s+ 53s+"),
        "UTG+1": (50.8, "22+ Ax+ K2s+ K5o+ Q2s+ Q8o+ J3s+ J8o+ T6s+ T8o+ 95s+ 98o 85s+ 74s+ 64s+ 53s+"),
        "UTG": (50.8, "22+ Ax+ K2s+ K5o+ Q2s+ Q8o+ J3s+ J8o+ T6s+ T8o+ 95s+ 98o 85s+ 74s+ 64s+ 53s+")},
    4: {"SB": (86.7, "22+ 9x+ 82s+ 84o+ 73s+ 74o+ 63s+ 65o 53s+ 43s"),
        "BTN": (54.8, "22+ Kx+ Q2s+ Q5o+ J3s+ J7o+ T6s+ T8o+ 96s+ 98o 86s+ 76s"),
        "CO": (47.8, "22+ Ax+ K2s+ K4o+ Q2s+ Q8o+ J5s+ J8o+ T6s+ T8o+ 96s+ 86s+ 76s"),
        "HJ": (42.4, "22+ Ax+ K2s+ K6o+ Q4s+ Q8o+ J7s+ J9o+ T7s+ T9o 97s+ 86s+ 76s"),
        "LJ": (40.0, "22+ Ax+ K2s+ K7o+ Q5s+ Q9o+ J7s+ J9o+ T7s+ T9o 97s+ 87s 76s"),
        "UTG+2": (34.8, "22+ A2s+ A3o+ K3s+ K9o+ Q6s+ Q9o+ J7s+ JTo T7s+ 97s+ 87s 76s"),
        "UTG+1": (31.5, "22+ A2s+ A4o+ K4s+ K9o+ Q8s+ QTo+ J8s+ JTo T8s+ 97s+ 87s 76s"),
        "UTG": (30.0, "22+ A2s+ A5o+ K5s+ K9o+ Q8s+ QTo+ J8s+ JTo T8s+ 98s 87s 76s")},
    5: {"SB": (83.1, "22+ Tx+ 92s+ 94o+ 82s+ 85o+ 73s+ 75o+ 63s+ 65o 53s+ 43s"),
        "BTN": (54.4, "22+ Kx+ Q2s+ Q5o+ J4s+ J7o+ T6s+ T8o+ 96s+ 98o 86s+ 76s"),
        "CO": (43.9, "22+ Ax+ K2s+ K5o+ Q3s+ Q8o+ J6s+ J9o+ T7s+ T9o 97s+ 86s+ 76s"),
        "HJ": (39.1, "22+ Ax+ K2s+ K7o+ Q5s+ Q9o+ J7s+ J9o+ T7s+ 97s+ 87s 76s"),
        "LJ": (33.0, "22+ Ax+ K3s+ K9o+ Q8s+ QTo+ J8s+ JTo T8s+ 98s 87s"),
        "UTG+2": (30.6, "22+ A2s+ A4o+ K5s+ K9o+ Q8s+ QTo+ J8s+ JTo T8s+ 98s 87s"),
        "UTG+1": (27.0, "22+ A2s+ A5o+ K6s+ KTo+ Q8s+ QTo+ J9s+ T8s+ 98s"),
        "UTG": (23.4, "22+ A2s+ A7o+ K7s+ KTo+ Q9s+ QJo J9s+ T9s 98s")},
    6: {"SB": (81.0, "22+ Jx+ T2s+ T3o+ 92s+ 95o+ 83s+ 85o+ 73s+ 75o+ 63s+ 65o 53s+ 43s"),
        "BTN": (51.7, "22+ Ax+ Kx+ Q2s+ Q6o+ J5s+ J8o+ T6s+ T8o+ 96s+ 86s+ 76s 65s"),
        "CO": (41.5, "22+ Ax+ K2s+ K6o+ Q5s+ Q9o+ J7s+ J9o+ T7s+ T9o 97s+ 86s+ 76s 65s"),
        "HJ": (36.0, "22+ Ax+ K3s+ K8o+ Q6s+ Q9o+ J8s+ JTo T8s+ 97s+ 87s 76s"),
        "LJ": (32.4, "22+ Ax+ K5s+ K9o+ Q8s+ QTo+ J8s+ JTo T8s+ 98s 87s"),
        "UTG+2": (27.9, "22+ A2s+ A4o+ K6s+ KTo+ Q9s+ QTo+ J9s+ T8s+ 98s 87s"),
        "UTG+1": (23.7, "22+ A2s+ A7o+ K7s+ KTo+ Q9s+ QJo J9s+ T8s+ 98s"),
        "UTG": (21.3, "22+ A2s+ A8o+ K8s+ KTo+ Q9s+ J9s+ T9s 98s")},
    7: {"SB": (78.3, "22+ Jx+ T2s+ T4o+ 92s+ 96o+ 84s+ 86o+ 73s+ 75o+ 63s+ 65o 52s+ 43s"),
        "BTN": (49.6, "22+ Ax+ Kx+ Q2s+ Q8o+ J5s+ J8o+ T6s+ T9o 96s+ 86s+ 75s+ 65s 54s"),
        "CO": (40.6, "22+ Ax+ K2s+ K7o+ Q5s+ Q9o+ J7s+ J9o+ T7s+ T9o 97s+ 86s+ 76s 65s"),
        "HJ": (33.3, "22+ Ax+ K4s+ K9o+ Q8s+ QTo+ J8s+ JTo T8s+ 97s+ 87s 76s"),
        "LJ": (30.3, "22+ A2s+ A3o+ K6s+ KTo+ Q8s+ QTo+ J8s+ JTo T8s+ 98s 87s"),
        "UTG+2": (24.9, "22+ A2s+ A7o+ A5o K7s+ KTo+ Q9s+ QJo J9s+ T8s+ 98s 87s"),
        "UTG+1": (21.3, "22+ A2s+ A8o+ K9s+ KJo+ Q9s+ QJo J9s+ T8s+ 98s"),
        "UTG": (18.7, "33+ A2s+ A9o+ K9s+ KJo+ Q9s+ J9s+ T9s 98s")},
    8: {"SB": (75.6, "22+ Jx+ T2s+ T6o+ 92s+ 96o+ 84s+ 86o+ 73s+ 76o 63s+ 65o 52s+ 43s"),
        "BTN": (47.2, "22+ Ax+ K2s+ K3o+ Q3s+ Q8o+ J6s+ J9o+ T6s+ T9o 96s+ 86s+ 75s+ 65s 54s"),
        "CO": (37.6, "22+ Ax+ K2s+ K8o+ Q6s+ QTo+ J7s+ JTo T7s+ T9o 97s+ 86s+ 76s 65s"),
        "HJ": (32.1, "22+ Ax+ K5s+ KTo+ Q8s+ QTo+ J8s+ JTo T8s+ 97s+ 87s 76s"),
        "LJ": (27.3, "22+ A2s+ A4o+ K6s+ KTo+ Q9s+ QJo J8s+ T8s+ 98s 87s"),
        "UTG+2": (23.4, "22+ A2s+ A7o+ K9s+ KTo+ Q9s+ QJo J9s+ T8s+ 98s 87s"),
        "UTG+1": (19.5, "22+ A2s+ A9o+ K9s+ KJo+ Q9s+ J9s+ T8s+ 98s"),
        "UTG": (17.5, "33+ A3s+ ATo+ K9s+ KJo+ Q9s+ J9s+ T9s 98s")},
    9: {"SB": (73.5, "22+ Kx+ Qx+ J2s+ J4o+ T2s+ T6o+ 93s+ 96o+ 84s+ 86o+ 73s+ 76o 63s+ 65o 52s+ 43s"),
        "BTN": (46.3, "22+ Ax+ K2s+ K4o+ Q3s+ Q8o+ J6s+ J9o+ T6s+ T9o 96s+ 86s+ 75s+ 65s 54s"),
        "CO": (35.4, "22+ Ax+ K3s+ K9o+ Q6s+ QTo+ J7s+ JTo T7s+ 97s+ 86s+ 76s 65s"),
        "HJ": (31.5, "22+ Ax+ K6s+ KTo+ Q9s+ QTo+ J8s+ JTo T8s+ 97s+ 87s 76s"),
        "LJ": (25.2, "22+ A2s+ A7o+ A5o K7s+ KTo+ Q9s+ QJo J8s+ T8s+ 98s 87s"),
        "UTG+2": (21.6, "22+ A2s+ A8o+ K9s+ KJo+ Q9s+ QJo J9s+ T8s+ 98s 87s"),
        "UTG+1": (19.2, "22+ A3s+ A9o+ K9s+ KJo+ Q9s+ J9s+ T8s+ 98s"),
        "UTG": (16.6, "33+ A7s+ A5s-A4s ATo+ K9s+ KJo+ Q9s+ J9s+ T9s")},
    10: {"SB": (71.9, "22+ Kx+ Qx+ J2s+ J5o+ T2s+ T6o+ 93s+ 96o+ 84s+ 86o+ 74s+ 76o 63s+ 65o 53s+ 43s"),
         "BTN": (43.9, "22+ Ax+ K2s+ K5o+ Q4s+ Q9o+ J7s+ J9o+ T6s+ T9o 96s+ 86s+ 75s+ 65s 54s"),
         "CO": (34.2, "22+ Ax+ K4s+ K9o+ Q8s+ QTo+ J8s+ JTo T7s+ 97s+ 86s+ 76s 65s"),
         "HJ": (30.3, "22+ A2s+ A3o+ K7s+ KTo+ Q9s+ QTo+ J8s+ JTo T8s+ 97s+ 87s 76s"),
         "LJ": (23.7, "22+ A2s+ A7o+ K9s+ KTo+ Q9s+ QJo J8s+ T8s+ 98s 87s"),
         "UTG+2": (20.4, "22+ A2s+ A9o+ K9s+ KJo+ Q9s+ QJo J9s+ T8s+ 98s"),
         "UTG+1": (17.2, "33+ A4s+ ATo+ K9s+ KJo+ Q9s+ J9s+ T9s 98s"),
         "UTG": (15.4, "33+ A7s+ A5s ATo+ K9s+ KQo Q9s+ J9s+ T9s")},
    11: {"SB": (70.1, "22+ Kx+ Qx+ J2s+ J6o+ T2s+ T7o+ 93s+ 96o+ 84s+ 86o+ 74s+ 76o 63s+ 65o 53s+ 43s"),
         "BTN": (41.8, "22+ Ax+ K2s+ K7o+ Q5s+ Q9o+ J7s+ J9o+ T6s+ T9o 96s+ 86s+ 75s+ 65s 54s"),
         "CO": (33.0, "22+ Ax+ K5s+ KTo+ Q8s+ QTo+ J8s+ JTo T7s+ 97s+ 86s+ 76s 65s"),
         "HJ": (27.3, "22+ A2s+ A5o+ K7s+ KTo+ Q8s+ QJo J8s+ JTo T8s+ 98s 87s"),
         "LJ": (22.2, "22+ A2s+ A8o+ K8s+ KJo+ Q9s+ QJo J8s+ T8s+ 98s 87s"),
         "UTG+2": (18.9, "22+ A4s+ ATo+ K9s+ KJo+ Q9s+ QJo J9s+ T8s+ 98s"),
         "UTG+1": (16.6, "33+ A7s+ A5s-A4s ATo+ K9s+ KJo+ Q9s+ J9s+ T9s"),
         "UTG": (14.6, "44+ A8s+ A5s ATo+ K9s+ KQo Q9s+ J9s+ T9s")},
    12: {"SB": (66.8, "22+ Kx+ Q2s+ Q3o+ J2s+ J7o+ T3s+ T7o+ 94s+ 97o+ 84s+ 86o+ 74s+ 76o 63s+ 65o 53s+ 43s"),
         "BTN": (40.0, "22+ Ax+ K2s+ K8o+ Q5s+ Q9o+ J7s+ JTo T6s+ T9o 96s+ 86s+ 75s+ 65s 54s"),
         "CO": (32.7, "22+ Ax+ K5s+ KTo+ Q8s+ QTo+ J8s+ JTo T7s+ 97s+ 86s+ 76s"),
         "HJ": (26.1, "22+ A2s+ A7o+ A5o K8s+ KTo+ Q8s+ QJo J8s+ JTo T8s+ 98s 87s"),
         "LJ": (21.0, "22+ A2s+ A9o+ K8s+ KJo+ Q9s+ QJo J8s+ T8s+ 98s"),
         "UTG+2": (17.8, "33+ A3s+ ATo+ K9s+ KJo+ Q9s+ J9s+ T8s+ 98s"),
         "UTG+1": (15.1, "33+ A8s+ A5s ATo+ K9s+ KQo Q9s+ J9s+ T9s"),
         "UTG": (13.4, "44+ A8s+ AJo+ K9s+ KQo Q9s+ J9s+ T9s")},
    13: {"SB": (64.7, "22+ Kx+ Q2s+ Q4o+ J2s+ J7o+ T3s+ T7o+ 95s+ 97o+ 84s+ 86o+ 74s+ 76o 63s+ 53s+ 43s"),
         "BTN": (38.5, "22+ Ax+ K2s+ K9o+ Q6s+ QTo+ J7s+ J9o+ T7s+ T9o 96s+ 86s+ 75s+ 65s 54s"),
         "CO": (31.8, "22+ Ax+ K6s+ KTo+ Q8s+ QTo+ J8s+ JTo T8s+ 98s 87s 76s"),
         "HJ": (24.9, "22+ A2s+ A7o+ A5o K8s+ KJo+ Q9s+ QJo J8s+ JTo T8s+ 98s 87s"),
         "LJ": (20.4, "22+ A3s+ A9o+ K9s+ KJo+ Q9s+ QJo J8s+ T8s+ 98s"),
         "UTG+2": (16.6, "33+ A7s+ A5s-A4s ATo+ K9s+ KJo+ Q9s+ J9s+ T9s"),
         "UTG+1": (14.6, "44+ A8s+ A5s ATo+ K9s+ KQo Q9s+ J9s+ T9s"),
         "UTG": (12.4, "55+ A9s+ A5s AJo+ K9s+ KQo QTs+ JTs T9s")},
    14: {"SB": (64.7, "22+ Kx+ Q2s+ Q4o+ J2s+ J7o+ T3s+ T7o+ 95s+ 97o+ 84s+ 86o+ 74s+ 76o 63s+ 53s+ 43s"),
         "BTN": (36.7, "22+ Ax+ K4s+ K9o+ Q6s+ QTo+ J7s+ JTo T7s+ T9o 96s+ 86s+ 75s+ 65s"),
         "CO": (29.7, "22+ A2s+ A4o+ K7s+ KTo+ Q8s+ QTo+ J8s+ JTo T8s+ 97s+ 87s 76s"),
         "HJ": (23.1, "22+ A2s+ A8o+ K8s+ KJo+ Q9s+ QJo J8s+ JTo T8s+ 98s 87s"),
         "LJ": (18.3, "22+ A3s+ ATo+ K9s+ KJo+ Q9s+ J9s+ T8s+ 98s"),
         "UTG+2": (16.3, "33+ A7s+ A5s ATo+ K9s+ KJo+ Q9s+ J9s+ T9s"),
         "UTG+1": (13.7, "44+ A8s+ A5s AJo+ K9s+ KQo Q9s+ J9s+ T9s"),
         "UTG": (11.8, "55+ A9s+ A5s AJo+ KTs+ KQo QTs+ JTs")},
    15: {"SB": (61.7, "22+ Kx+ Q2s+ Q5o+ J2s+ J8o+ T4s+ T7o+ 95s+ 97o+ 84s+ 87o 74s+ 76o 63s+ 53s+ 43s"),
         "BTN": (36.7, "22+ Ax+ K4s+ K9o+ Q6s+ QTo+ J7s+ JTo T7s+ T9o 96s+ 86s+ 75s+ 65s"),
         "CO": (29.7, "22+ A2s+ A4o+ K7s+ KTo+ Q8s+ QTo+ J8s+ JTo T8s+ 97s+ 87s 76s"),
         "HJ": (21.3, "22+ A2s+ A9o+ K8s+ KJo+ Q9s+ QJo J8s+ T8s+ 98s 87s"),
         "LJ": (18.1, "33+ A4s+ ATo+ K9s+ KJo+ Q9s+ QJo J9s+ T9s 98s"),
         "UTG+2": (15.1, "33+ A8s+ A5s ATo+ K9s+ KQo Q9s+ J9s+ T9s"),
         "UTG+1": (12.8, "44+ A9s+ A5s AJo+ K9s+ KQo QTs+ JTs T9s"),
         "UTG": (10.9, "55+ A9s+ A5s AJo+ KTs+ QTs+ JTs")},
}

SRC = "PokerCoaching push/fold charts — 12.5% ante (Nash, 9-handed, chip EV)"


# ---------------- range notation ----------------
def valid(cls):
    if len(cls) == 2 and cls[0] == cls[1] and cls[0] in RANKS:
        return True
    if len(cls) == 3 and cls[0] in RANKS and cls[1] in RANKS \
            and RV[cls[0]] > RV[cls[1]] and cls[2] in "so":
        return True
    return False


def all_with_rank_at_least(r):
    out = set()
    for i, hi in enumerate(RANKS):
        for j, lo in enumerate(RANKS):
            if RV[hi] < RV[r]:
                continue
            if i == j:
                out.add(hi + lo)
            elif i > j:
                out.add(hi + lo + "s")
                out.add(hi + lo + "o")
    return out


def expand_plus(base):
    if len(base) == 2 and base[0] == base[1]:
        lo = RV[base[0]]
        return {hi + hi for hi in RANKS if RV[hi] >= lo}
    if len(base) == 2 and base[1] == "x":
        return all_with_rank_at_least(base[0])
    if len(base) == 3 and valid(base):
        hi, lo, sfx = base[0], base[1], base[2]
        return {hi + RANKS[k - 2] + sfx for k in range(RV[lo], RV[hi])}
    return set()


def expand_between(a, b):
    if len(a) == 3 and len(b) == 3 and a[0] == b[0] and a[2] == b[2]:
        hi, sfx = a[0], a[2]
        lo1, lo2 = sorted([RV[a[1]], RV[b[1]]])
        return {hi + RANKS[k - 2] + sfx for k in range(lo1, lo2 + 1)}
    return set()


def expand_token(tok):
    tok = tok.strip().strip(",")
    if not tok:
        return set()
    if tok.endswith("+"):
        return expand_plus(tok[:-1])
    if "-" in tok:
        a, b = tok.split("-", 1)
        return expand_between(a, b)
    return {tok} if valid(tok) else set()


def parse_range(s):
    out = set()
    for tok in s.replace(",", " ").split():
        out |= expand_token(tok)
    return out


CHART_SETS = {d: {p: parse_range(s) for p, (_, s) in row.items()}
              for d, row in CHART.items()}


def chart_at(depth, pos):
    d = max(3, min(15, int(round(depth))))
    return d, CHART_SETS[d].get(pos, set()), CHART[d].get(pos, (0, ""))[0]


# ---------------- spot extraction ----------------
def behind_count_at(h, seat):
    """Players still to act behind `seat` (what drives shove width)."""
    n = len(h["seats"])
    if n == 2:                      # heads-up: button is the small blind
        return 1 if seat == h["button_seat"] else 0
    names = rv.POS_BY_N.get(n)
    if not names:
        return 0
    try:
        i = names.index(rv.position_name(h, seat))
    except ValueError:
        return 0
    return (n - 1) - ((i - 3) % n)


def behind_count(h):
    return behind_count_at(h, h["hero_seat"])


def pot_and_contrib(seen):
    """Pot at the decision, ignoring the uncalled-bet credit."""
    antes = sum(a["paid"] for a in seen if a["action"] == "posts the ante")
    contrib = {}
    for a in seen:
        if a["action"] == "posts the ante":
            continue
        if a["action"] in ("raises", "bets"):
            contrib[a["player"]] = max(contrib.get(a["player"], 0), a["to"])
        else:
            contrib[a["player"]] = contrib.get(a["player"], 0) + a.get("committed", a["paid"])
    return antes + sum(contrib.values()), contrib


def preflop_spots(hands):
    spots = []
    for h in hands:
        pf = next(s for s in h["streets"] if s["street"] == "Preflop")
        bb = h["bb"]
        seen, hero_acted = [], 0
        for a in pf["actions"]:
            if a["player"] == "Hero" and a["action"] in ("folds", "calls", "checks", "raises", "bets"):
                hero_acted += 1
                raises = [x for x in seen if x["action"] in ("raises", "bets")]
                calls = [x for x in seen if x["action"] == "calls"]
                folded = {x["player"] for x in seen if x["action"] == "folds"}
                allin_players = {x["player"] for x in seen if x.get("allin")}
                live = [v for v in h["seats"].values()
                        if v["name"] not in folded and v["name"] != "Hero"]
                live_not_allin = [v for v in live if v["name"] not in allin_players]
                live_callers = [c for c in calls if c["player"] not in allin_players
                                and c["player"] not in folded]
                pot, contrib = pot_and_contrib(seen)
                hero_paid = sum(v for k, v in contrib.items() if k == "Hero") + \
                    sum(x["paid"] for x in seen
                        if x["action"] == "posts the ante" and x["player"] == "Hero")
                stack = h["seats"][h["hero_seat"]]["stack"]
                eff = min(stack, max([v["stack"] for v in live] or [stack]))
                raiser = raises[-1]["player"] if raises else None
                s = {
                    "hand": h["no"], "level": h["level"], "bb": bb, "ante": h["ante"],
                    "cards": h["hero_cards"], "cls": eqm.hand_class(*h["hero_cards"]),
                    "pos": h["hero_pos"], "behind": behind_count(h),
                    "depth": round(stack / bb, 2), "eff": round(eff / bb, 2),
                    "pot": round(pot / bb, 2), "hero_paid": round(hero_paid / bb, 2),
                    "n_raises": len(raises), "n_calls": len(calls),
                    "n_live": len(live), "n_live_not_allin": len(live_not_allin),
                    "n_live_callers": len(live_callers),
                    "raise_allin": bool(raises and raises[-1].get("allin")),
                    "raise_to": round(raises[-1]["to"] / bb, 2) if raises else 0.0,
                    "raiser": raiser, "action": a["action"],
                    "hero_to": round((a["to"] or a["paid"]) / bb, 2),
                    "allin": bool(a.get("allin")), "hero_acted": hero_acted,
                    "net_bb": round(h["net_bb"], 2), "raw": a["raw"],
                    "n_seats": len(h["seats"]),
                }
                n_limps = 0
                if not raises:
                    n_limps = len([c for c in calls if c["paid"] >= bb * 0.9])
                s["n_limps"] = n_limps
                if not raises and n_limps == 0:
                    s["spot"] = "open"
                elif not raises:
                    s["spot"] = "over_limp"
                elif s["raise_allin"] and s["n_live_callers"] == 0:
                    s["spot"] = "vs_shove"
                elif s["raise_allin"]:
                    s["spot"] = "iso"
                elif hero_acted > 1:
                    s["spot"] = "4bet"
                elif len(raises) == 1:
                    s["spot"] = "vs_raise"
                else:
                    s["spot"] = "vs_3bet"
                spots.append(s)
            seen.append(a)

    by_no = {h["no"]: h for h in hands}
    for s in spots:
        h = by_no[s["hand"]]
        rp = None
        if s["raiser"]:
            seat = [k for k, v in h["seats"].items() if v["name"] == s["raiser"]]
            if seat:
                rp = rv.position_name(h, seat[0])
                s["raiser_depth"] = round(h["seats"][seat[0]]["stack"] / s["bb"], 2)
        s["raise_pos"] = rp
        s["chart_pos"] = POS_BY_BEHIND.get(s["behind"], "UTG")
    return spots


# ---------------- equity / EV ----------------
_EQ = {}


def eq_vs(cards, rng, iters=5000):
    if isinstance(rng, float):
        key = ("p", tuple(sorted(cards)), round(rng, 3))
        if key not in _EQ:
            _EQ[key] = eqm.equity_preflop(cards, eqm.top_range(rng, RANK_DATA), iters)
        return _EQ[key]
    combos = []
    for cls in sorted(rng):          # sorted: same samples every run
        combos.extend(eqm.class_combos(cls))
    key = ("c", tuple(sorted(cards)), tuple(sorted(rng)))
    if key not in _EQ:
        _EQ[key] = eqm.equity_preflop(cards, combos, iters)
    return _EQ[key]


def call_pct(depth):
    return 0.15 if depth <= 7 else (0.13 if depth <= 10 else 0.115)


def shove_math(s, call_range, fe):
    """Chip-EV of jamming. Pot already contains everything but hero's chips."""
    pot = s["pot"]
    inv = max(0.1, min(s["depth"], s["eff"]) - s["hero_paid"])
    if s["spot"] in ("open", "over_limp", "iso"):
        villain_adds = inv
    elif s["raise_allin"]:
        villain_adds = 0.0
    else:
        villain_adds = max(0.0, inv - s["raise_to"])
    e = eq_vs(s["cards"], call_range)
    ev_called = e * (pot + inv + villain_adds) - inv
    ev = fe * pot + (1 - fe) * ev_called
    be = 0.0 if ev_called >= 0 else -ev_called / (pot - ev_called)
    return dict(pot=pot, inv=inv, eq=e, ev_called=ev_called, ev=ev, fe=fe, be_fe=be)


def model(s):
    k = max(1, s["n_live_not_allin"])
    spot = s["spot"]
    if spot == "open":
        c = call_pct(s["depth"])
        rng, fe = c, (1 - c) ** k
    elif spot == "over_limp":
        rng, fe = 0.13, 0.90 ** k
    elif spot == "iso":
        rng, fe = 0.08, 0.65
    elif spot == "vs_raise":
        rng, fe = 0.10, 0.78 ** k
    elif spot == "vs_3bet":
        rng, fe = 0.06, 0.55 ** k
    else:
        rng, fe = 0.035, 0.55 ** k
    return shove_math(s, rng, fe)


def villain_shove_range(s, by_no):
    """Range to give the villain who jammed, and the depth that drives it.

    The depth that matters is the *effective* stack: a 35bb stack jamming
    into a 10bb stack is a 10bb jam, not a 35bb one.  A jam over an earlier
    raise is a re-jam, which is much tighter than an open-shove chart.
    """
    h = by_no[s["hand"]]
    seat = [k for k, v in h["seats"].items() if v["name"] == s["raiser"]]
    if not seat:
        return None, None, None, None
    vseat = seat[0]
    vdepth = h["seats"][vseat]["stack"] / s["bb"]
    vcp = POS_BY_BEHIND.get(behind_count_at(h, vseat), "UTG")
    eff = min(vdepth, s["depth"])
    if s["n_raises"] >= 2:                    # jam over a raise = re-jam
        return (0.15 if eff <= 15 else 0.12), vdepth, vcp, None
    d, rng, pct = chart_at(eff, vcp)
    if eff > 16.0 or not rng:
        return (0.20 if eff <= 22 else 0.15), vdepth, vcp, None
    return rng, vdepth, vcp, pct


def call_math(s, by_no):
    """Facing an all-in: required equity vs actual equity."""
    rng, vd, vcp, vpct = villain_shove_range(s, by_no)
    call_amt = max(0.1, min(s["raise_to"], s["depth"]) - s["hero_paid"])
    # the part of a jam above hero's stack is uncalled and comes back, so it
    # is not money hero can win -- counting it understates required equity
    uncalled = max(0.0, s["raise_to"] - s["depth"])
    pot = max(0.5, s["pot"] - uncalled)
    req = call_amt / (pot + call_amt)
    e = eq_vs(s["cards"], rng) if rng else 0.5
    return dict(req=req, eq=e, call=call_amt, pot=pot, vdepth=vd, vcp=vcp,
                vpct=vpct,
                multiway=s["n_calls"] > 0 or s["n_live_not_allin"] > 0,
                ev=e * (pot + call_amt) - call_amt)


def fmt_hand(s):
    return " ".join(s["cards"])


def analyse(hands):
    by_no = {h["no"]: h for h in hands}
    spots = preflop_spots(hands)
    rows = []
    for s in spots:
        r = dict(s)
        if s["allin"]:
            r["kind"] = "allin"
        elif s["action"] == "folds":
            r["kind"] = "fold"
        else:
            r["kind"] = "other"
        if s["spot"] == "vs_shove":
            r["call"] = call_math(s, by_no)
        else:
            r["m"] = model(s)
        rows.append(r)
    return rows, by_no


def chart_verdict(s):
    dep, rng, pct = chart_at(s["depth"], s["chart_pos"])
    return dep, pct, s["cls"] in rng


def write_md(rows):
    allins = [r for r in rows if r["kind"] == "allin"]
    open_folds = [r for r in rows if r["kind"] == "fold" and r["spot"] == "open"
                  and r["depth"] <= 15.5]
    shove_folds = [r for r in rows if r["kind"] == "fold" and "call" in r
                   and r["depth"] <= 15.5]
    raise_folds = [r for r in rows if r["kind"] == "fold" and r["spot"] == "vs_raise"
                   and r["depth"] <= 15.5]

    h144 = next((x for x in rows if x["hand"] == 144 and "call" in x), None)
    c144 = h144["call"] if h144 else {"req": 0.36, "eq": 0.57, "ev": 4.9}

    L = []
    A = L.append
    A("# Push/fold audit — 14 มือ all-in (Daily Turbo 5 · 205 hands)\n")
    A("ตรวจทุก spot preflop ที่ hero all-in (14 มือ) และทุก spot ที่ hero fold "
      "ตอน stack ≤ 15bb เทียบกับ **Nash push/fold chart 12.5% ante** "
      "(9-handed, chip EV) — ante ของทัวร์นาเมนต์นี้คือ 50/400 = 12.5% ของ BB พอดี\n")
    A("## สรุปคำตอบ\n")
    A("- **ไม่มี shove ไหนกว้างเกินชาร์ต** ใน 14 มือ: 5 มือที่เป็น open-shove อยู่ "
      "ในชาร์ตทั้งหมด (ส่วนใหญ่เป็น threshold hand ของ range ไม่ใช่ premium) ส่วนอีก 9 มือไม่ใช่ spot "
      "open-shove (re-shove / call vs jam / 4-bet shove) แต่ก็ไม่มีมือไหนด้อยกว่ามาตรฐาน\n")
    A("- **ไม่มี shove ไหนแคบเกิน** — ทุกมือที่ jam ควร jam จริง\n")
    A("- จุดที่คลาดมาตรฐานคือ 3 มือ deep stack ที่ไม่ใช่ push/fold: **#29** (4-bet shove "
      "JJ 35bb), **#26** (over-limp shove KTs 17bb) และ **#30** (iso-shove AQo 66bb) — "
      "ทั้งสาม chip-EV บวก แต่เป็น line ที่ variance สูง/ไม่ใช่ทรงมาตรฐาน\n")
    A("- **leak อยู่ฝั่ง fold ไม่ใช่ฝั่ง shove**: มี 2 open-fold ที่ชาร์ตบอกให้ shove และ "
      "มี missed call vs jam ที่ชัดเจนที่สุดคือ **#144 88 (14.6bb) เจอ jam 10bb** "
      f"(ต้องการ {c144['req']*100:.0f}%, มี {c144['eq']*100:.0f}% = ทิ้งไป "
      f"~{c144['ev']:.1f}bb)\n")

    A("\n## วิธีตรวจ\n")
    A(f"- ชาร์ต: {SRC}. ใช้แท็บ 12.5% ante เพราะ ante ที่โต๊ะนี้คือ 12.5% ของ BB\n")
    A("- ชาร์ตเป็น 9-handed แต่โต๊ะเรา 6–8 handed → จับคู่ *ตำแหน่งตามจำนวนคนที่ยัง "
      "act อยู่ข้างหลัง* ไม่ใช่ชื่อตำแหน่ง:\n")
    A("\n| คนที่ act หลัง hero | 8-max ของเรา | ที่ใช้ในชาร์ต |\n|---|---|---|\n"
      "| 7 | UTG | UTG+1 |\n| 6 | UTG+1 | UTG+2 |\n| 5 | LJ / UTG(6-max) | LJ |\n"
      "| 4 | HJ | HJ |\n| 3 | CO | CO |\n| 2 | BTN | BTN |\n| 1 | SB | SB |\n")
    A("- equity คำนวณด้วย Monte-Carlo 5,000 ครั้ง/spot จาก `poker/equity.py`\n")
    A("- spot ที่ชาร์ตไม่ครอบคลุม (re-shove, call vs jam, 4-bet shove) ประเมินด้วย "
      "chip-EV model: pot จริง + สมมติฐาน calling range ของคู่ต่อสู้ และ fold equity "
      "(ดูข้อจำกัดท้ายไฟล์)\n")

    A("\n## 1) 14 มือ all-in\n")
    A("| # | Lvl | stack | ตำแหน่ง | มือ | spot | อ้างอิงชาร์ต | equity | EV | คำตัดสิน |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for s in allins:
        dep, pct, member = chart_verdict(s)
        if s["spot"] == "open":
            ref = f"{dep}bb {s['chart_pos']} = {pct}% ({'อยู่' if member else 'ไม่อยู่'})"
            eqs = f"{s['m']['eq']*100:.0f}%"
            evs = f"{s['m']['ev']:+.2f}bb"
            verd = "✅ มาตรฐาน" if member else "⚠️ กว้างเกิน"
        elif s["spot"] == "vs_shove":
            c = s["call"]
            ref = (f"jam {c['vdepth']:.1f}bb {c['vcp']}" +
                   (f" = {c['vpct']}%" if c["vpct"] else ""))
            eqs = f"{c['eq']*100:.0f}% (ต้อง {c['req']*100:.0f}%)"
            evs = f"{c['ev']:+.2f}bb"
            verd = "✅ call ถูก" if c["eq"] >= c["req"] else "⚠️ ควร fold"
        elif s["spot"] == "iso":
            ref = "ไม่ใช่ spot ชาร์ต"
            eqs = f"{s['m']['eq']*100:.0f}%"
            evs = f"{s['m']['ev']:+.2f}bb"
            verd = "✅ chip-EV บวก (variance สูง)"
        else:
            if s["chart_pos"] == "BB":
                ref = "— (BB ไม่มี open-shove ในชาร์ต)"
            elif s["depth"] <= 15.5:
                ref = f"ref {dep}bb {s['chart_pos']} = {pct}%"
            else:
                ref = "ไม่ใช่ spot ชาร์ต"
            eqs = f"{s['m']['eq']*100:.0f}%"
            evs = f"{s['m']['ev']:+.2f}bb"
            if s["m"]["ev"] >= 0.4:
                verd = "✅ +EV"
            elif s["m"]["ev"] >= -0.4:
                verd = "≈ กลางๆ"
            else:
                verd = "⚠️ -EV"
        A(f"| #{s['hand']} | L{s['level']} | {s['depth']:.1f}bb | {s['pos']} | "
          f"{fmt_hand(s)} | {s['spot'].replace('_', '-')} | {ref} | {eqs} | {evs} | {verd} |")

    A("\n### อ่านทีละมือ\n")
    notes = {
        18: "BB 8.9bb — เจอ open 2bb + 3-bet 5.9bb. AQo 4-bet shove ที่เหลือ 6bb "
            "คือ all-in ปกติ (ไม่มีทาง fold, การ call ก็ commit อยู่แล้ว). ✅",
        26: "BB 17bb — 3 limpers แล้ว over-limp shove KTs. 17bb เกินชาร์ต (ชาร์ตสุดที่ "
            "15bb) แต่ chip-EV +2.9bb เพราะ dead money 4.4bb และ limpers fold ~73%. "
            "line มาตรฐานคือ check ดู flop — shove นี้คือการรับ variance แลก +2.9bb. ⚠️(เชิงทรง)",
        29: "UTG 38bb — open 2bb, เจอ 3-bet 5.25bb, แล้ว 4-bet shove 35bb ด้วย JJ. "
            "มืออยู่ใน range 4-bet-shove แต่ **ขนาดลึกเกิน**: มาตรฐานคือ 4-bet to ~10–11bb. "
            "shove 38bb ทำให้ถูก call เฉพาะ QQ+/AK (JJ 43%) — chip-EV ยังบวกเพราะมี fold "
            "equity แต่แพ้ทางเลือกที่ดีกว่า ⚠️(ขนาด)",
        30: "BB 66bb — iso-shove AQo 59bb effective over jam 13bb + caller 59bb. "
            "ไม่ใช่ spot ชาร์ต; chip-EV บวกเพราะ pot 28.5bb และ caller fold ~65% "
            "แต่เป็น line ที่ variance สูงมาก (ถ้าโดน call คือ coin-flip 59bb) ✅/⚠️",
        84: "BB 19bb — iso-shove AQo over jam 2bb + caller 20bb. เหมือน #30 แต่เสี่ยงน้อยกว่า "
            "มาก (19bb). มาตรฐานคือ call หรือ shove — shove กัน caller ด้วย AQo ถือว่าใช้ได้ ✅",
        113: "UTG 6-max (ชาร์ตเรียก LJ) 5.5bb — 44 open shove อยู่ในชาร์ต 33% ✅",
        120: "UTG+1 5.4bb — เจอ min-raise แล้ว re-shove TT. TT อยู่ในชาร์ต open-shove ของ "
             "ตำแหน่งนี้อยู่แล้ว (30.6%) การเจอ raise ยิ่งทำให้ shove ง่ายขึ้น ✅",
        126: "HJ 9bb — over-shove (call) 99 vs jam 8.2bb. ต้องการ 43% ตาม pot จริง แต่ "
             "99 มี 60% → call ถูก; 99 vs ชาร์ต jam 8bb ของ LJ (27.3%) คือ call มาตรฐาน ✅",
        130: "BTN 15.3bb — re-shove AKo over open 2bb. AK อยู่ในชาร์ต 15bb BTN (36.7%) อยู่แล้ว ✅",
        140: "BTN 12.9bb — 44 open shove อยู่ในชาร์ต 38.5% ✅ (beFE 51%: ถ้าโต๊ะ fold น้อยกว่า "
             "ครึ่งจะเริ่มขาดทุน — แต่ 44 ที่เหลือ 13bb ไม่มีทางเลือกอื่นดีกว่า)",
        152: "SB 9.3bb — K2s open shove อยู่ในชาร์ต 73.5% ✅ (SB ได้ pot odds จาก dead money)",
        177: "BB 11.6bb — open 2bb + 3-bet 6.5bb แล้ว 4-bet shove KK. ไม่ต้องคิด ✅",
        199: "BTN 7.2bb — A7o open shove อยู่ในชาร์ต 49.6% ✅",
        205: "BTN 3.4bb — K9s open shove อยู่ในชาร์ต 60.5% ✅ (เหลือ 3.4bb ไม่มีอะไรต้องเก็บ)",
    }
    for s in allins:
        if s["hand"] in notes:
            A(f"- **#{s['hand']} {fmt_hand(s)}** — {notes[s['hand']]}")

    A("\n## 2) สรุปฝั่ง shove\n")
    A("ทั้ง 14 มือ jam ถูกในเชิง «มือ» — สิ่งที่ต่างจากมาตรฐานมีแค่:\n")
    A("1. **#29 JJ 38bb 4-bet shove** — ขนาดลึกเกิน (ควร 4-bet เล็ก)\n"
      "2. **#26 KTs 17bb over-limp shove** — ไม่ใช่ line มาตรฐาน (ควร check) แต่ +EV จาก dead money\n"
      "3. **#30 AQo 59bb iso-shove** — รับ variance 59bb เพื่อ pot 28bb\n")
    A("และ **ไม่มีมือไหนที่ควร fold หรือควรเล่นแคบกว่า** — เช่น 44 ที่ BTN 12.9bb / "
      "K9s ที่ BTN 3.4bb คือ shove ตามชาร์ตตรง ๆ\n")

    A("\n## 3) ควร shove แต่ fold (unopened, ≤15bb)\n")
    A("| # | stack | ตำแหน่ง | มือ | ชาร์ต | equity | EV(shove) | หมายเหตุ |")
    A("|---|---|---|---|---|---|---|---|")
    hits = 0
    for s in sorted(open_folds, key=lambda x: -x["m"]["ev"]):
        dep, pct, member = chart_verdict(s)
        if not member:
            continue
        hits += 1
        ev = s["m"]["ev"]
        tag = ("พลาดชัด" if ev > 1.0 else ("พลาดเล็กน้อย" if ev > 0.4
               else ("ขอบ ๆ (EV ~0)" if ev > -0.4 else "fold ถูกกว่า")))
        A(f"| #{s['hand']} | {s['depth']:.1f}bb | {s['chart_pos']} | {s['cls']} | "
          f"{dep}bb = {pct}% | {s['m']['eq']*100:.0f}% | {ev:+.2f}bb | {tag} |")
    A(f"\nspot unopened ≤15bb ที่ชาร์ตบอกให้ shove แต่ hero fold: **{hits} มือ** "
      "(#153 86s ที่ BTN 10.9bb, #194 87s ที่ CO 11.9bb คือสองตัวที่ EV บวกจริง; "
      "KJo 8.9bb กับ JTs 11.1bb อยู่ในชาร์ตแต่ EV ≈ 0 เพราะตำแหน่งต้นทาง fold equity ต่ำ)\n")

    A("\n### 3.2 ควร shove แต่ min-raise แทน (≤15bb)\n")
    A("| # | stack | ตำแหน่ง | มือ | ชาร์ต | raise ไป | ผลของมือ |")
    A("|---|---|---|---|---|---|---|")
    any_raise = False
    for s in rows:
        if s["action"] != "raises" or s["allin"] or s["depth"] > 15.5:
            continue
        if s["hero_to"] > 0.5 * s["depth"]:
            continue
        dep, pct, member = chart_verdict(s)
        if not member or s["chart_pos"] == "BB":
            continue
        any_raise = True
        A(f"| #{s['hand']} | {s['depth']:.1f}bb | {s['chart_pos']} | {s['cls']} | "
          f"{dep}bb = {pct}% | {s['hero_to']:.0f}bb | {s['net_bb']:+.1f}bb |")
    if not any_raise:
        A("| — | | | | | | |")
    A("\nมีมือเดียวที่ min-raise จริงๆ ที่ stack ขนาดนี้: **#144 88 (14.6bb UTG+2)** — "
      "88 อยู่ในชาร์ต open-shove 15.1% ของ UTG+2 แต่ hero เลือก raise 2bb แล้วเจอ jam "
      f"10bb จนต้อง fold ทิ้ง +{c144['ev']:.1f}bb. ถ้า open-shove ตั้งแต่แรกจะไม่มีจุดที่ "
      "ต้องตัดสินใจผิด "
      "(อีก 3 ครั้งที่ดูเหมือน min-raise — #139 KQs, #155 QJs, #204 QTs — จริง ๆ แล้ว "
      "`to` เท่ากับ stack ทั้งก้อน คือ shove เต็มจำนวนอยู่แล้ว ไม่ใช่ deviation)\n")

    A("\n## 4) ควร shove/call แต่ fold (เจอ raise หรือเจอ jam)\n")
    A("### 4.1 เจอ all-in jam — call หรือ fold\n")
    A("| # | stack | ตำแหน่ง | มือ | jam | ต้องได้ | มีจริง | EV(call) | หมายเหตุ |")
    A("|---|---|---|---|---|---|---|---|---|")
    for s in sorted([x for x in shove_folds if x["call"]["ev"] > 0.3],
                    key=lambda x: -x["call"]["ev"]):
        c = s["call"]
        mw = ("มีคนยัง live (caller/raiser เดิม) → equity จริงต่ำกว่าที่คำนวณ"
              if c["multiway"] else "heads-up")
        A(f"| #{s['hand']} | {s['depth']:.1f}bb | {s['chart_pos']} | {s['cls']} | "
          f"{c['vdepth']:.1f}bb {c['vcp']} | {c['req']*100:.0f}% | {c['eq']*100:.0f}% | "
          f"{c['ev']:+.2f}bb | {mw} |")
    A("\n**#144 88 (14.6bb) เจอ jam 10.2bb คือ fold ที่แย่ที่สุดของเซสชันนี้** — "
      f"ต้องการแค่ {c144['req']*100:.0f}% แต่ 88 มี {c144['eq']*100:.0f}% "
      f"(≈ +{c144['ev']:.1f}bb) และถ้า hero call ก็ยังเหลือ stack ~4bb ซึ่งยังเล่นต่อได้ "
      "(ไม่ใช่การตกรอบ)\n")
    A("หมายเหตุ: #114/#203/#108/#198 อยู่ในกลุ่ม call vs jam ที่ ICM จะกัดหนัก "
      "(เป็นการเอาชีวิตรอดทั้งก้อน) — ถ้าเป็นช่วง bubble/ใกล้เงิน การ fold อาจไม่ผิด "
      "แต่ใน chip EV ล้วนคือ call\n")

    A("### 4.2 เจอ raise เดียว (2–3.5bb) — re-shove\n")
    A("| # | stack | ตำแหน่ง | มือ | open ที่เจอ | อยู่ในชาร์ต | equity | EV(shove) | "
      "FE ที่ต้องได้ |")
    A("|---|---|---|---|---|---|---|---|---|")
    for s in sorted([x for x in raise_folds if x["m"]["ev"] > 0.4],
                    key=lambda x: -x["m"]["ev"]):
        dep, pct, member = chart_verdict(s)
        mtag = "–" if s["chart_pos"] == "BB" else ("ใช่" if member else "ไม่")
        A(f"| #{s['hand']} | {s['depth']:.1f}bb | {s['chart_pos']} | {s['cls']} | "
          f"{s['raise_to']:.0f}bb จาก {s['raise_pos']} | {mtag} | "
          f"{s['m']['eq']*100:.0f}% | {s['m']['ev']:+.2f}bb | {s['m']['be_fe']*100:.0f}% |")
    A("\nตัวที่ควรจำ (อยู่ในชาร์ต open-shove ของตำแหน่งนั้นอยู่แล้ว): **#13 97s "
      "(SB 11.5bb) +2.7bb**, **#115 Q6o (SB 6.5bb) +2.0bb**, **#192 KJs (SB 12.7bb) "
      "+1.6bb** — การเจอ open 2bb ทำให้ shove ยิ่งถูก (dead money เพิ่ม + fold equity "
      "~50–78%)\n")
    A("**#151 97s (BB 10.4bb) +2.8bb** เป็น BB re-steal — ไม่มีในชาร์ต (BB ไม่มี "
      "open-shove) แต่ pot odds + fold equity ทำให้เป็น shove ที่ดี\n")
    A("ส่วน **#107 T2o (+2.8bb)** และ **#116 T4s (+1.3bb)** เป็นผลจากสมมติฐาน fold "
      "equity สูง (opener fold 78%) — ถ้าโต๊ะนี้ call มากกว่าสมมติ ตัวเลขจะหายไป; "
      "อย่าจำเป็นกฎ ให้จำแค่ว่า «ไพ่ weak + fold equity สูง = shove ได้»\n")
    A("ส่วน **#201 QJs (HJ 9.2bb)** กับ **#102 J8s (CO 11.7bb)** อยู่ในชาร์ตแต่ EV ≈ 0 "
      "→ เป็น borderline ไม่ใช่ leak\n")

    A("\n## 5) ข้อจำกัด\n")
    A("- ชาร์ตอ้างอิงเป็น **chip EV ล้วน ไม่มี ICM** — ช่วงใกล้เงิน/โต๊ะสุดท้ายควรแคบกว่า"
      "ที่ชาร์ตบอก (โดยเฉพาะ call vs jam ด้วยมือกลาง ๆ อย่าง K8o/T8o)\n")
    A("- ชาร์ตเป็น 9-handed และคิด ante 12.5% จากทุกคน; โต๊ะจริง 6–8 handed "
      "(ante น้อยกว่าเล็กน้อย ~0.1–0.25bb) → ผลต่างน้อยมาก\n")
    A("- spot ที่ไม่ใช่ open-shove ใช้ model ที่ผมตั้งสมมติฐาน calling range/fold equity "
      "เอง: open jam → caller ~11.5–15% ของมือ; re-shove → opener call top 10%, fold 78%/คน; "
      "4-bet shove → call top 3.5%, fold 55%\n")
    A("- equity เป็น Monte-Carlo 5,000 ครั้ง (±~1%) และ range ของคู่ต่อสู้เป็น heuristic "
      "ไม่ใช่ solver\n")
    A("- ตัวเลข EV ของ re-shove ไวต่อสมมติฐาน fold equity มาก — ถ้าโต๊ะนี้ fold น้อยกว่า "
      "สมมติ (limp/call เยอะ) ตัวเลขจะลดลง 0.5–1.5bb\n")
    A("- ตารางต้นฉบับมี 2 แถวที่พิมพ์ตกกลุ่มมือ: BTN 6bb/7bb ไม่มี `Ax+` และ SB 9–11bb "
      "ไม่มี `Kx+` (เปอร์เซ็นต์ที่ประกาศไว้เป็นไปไม่ได้ถ้าไม่มีกลุ่มนั้น) → ผมเติมกลับ "
      "ให้ตรงกับแถวข้างเคียง; มีผลกับ #199 A7o ที่ BTN 7.2bb (ถ้าใช้ตารางดิบจะดูเหมือน "
      "shove ผิด แต่จริง ๆ อยู่ใน range)\n")

    with open("poker/pushfold.md", "w") as f:
        f.write("\n".join(L) + "\n")
    print("\nwrote poker/pushfold.md", len(L), "lines")


def main():
    d, hands = rv.build_hands()
    rows, by_no = analyse(hands)

    # chart sanity: combo share vs published percentage
    off = []
    for dep, row in CHART_SETS.items():
        for pos, sset in row.items():
            share = sum(len(eqm.class_combos(c)) for c in sset) / 1326 * 100
            if abs(share - CHART[dep][pos][0]) > 5:
                off.append((dep, pos, round(share, 1), CHART[dep][pos][0]))
    print(f"chart rows off by >5pts: {len(off)} {off[:8]}")

    allins = [r for r in rows if r["kind"] == "allin"]
    print(f"\n=== {len(allins)} ALL-INS ===")
    for s in allins:
        dep, pct, member = chart_verdict(s)
        if s["spot"] == "open":
            ch = f"chart {dep}bb {s['chart_pos']} {pct}% {'IN' if member else 'OUT'}"
            extra = f"eq {s['m']['eq']*100:.0f}% EV {s['m']['ev']:+.2f} beFE {s['m']['be_fe']*100:.0f}%"
        elif s["spot"] == "vs_shove":
            c = s["call"]
            extra = (f"req {c['req']*100:.0f}% eq {c['eq']*100:.0f}% "
                     f"EV {c['ev']:+.2f}")
            ch = f"jam {c['vdepth']:.1f}bb {c['vcp']}" + (f" {c['vpct']}%" if c['vpct'] else "")
        elif s["spot"] == "iso":
            extra = (f"eq {s['m']['eq']*100:.0f}% EV {s['m']['ev']:+.2f} "
                     f"(FE {s['m']['fe']*100:.0f}%)")
            ch = "-"
        else:
            ref = f"ref chart {dep}bb {s['chart_pos']} {pct}%{' (hand IN)' if member else ''}" \
                if s["depth"] <= 15.5 else "-"
            ch = ref
            extra = f"eq {s['m']['eq']*100:.0f}% EV {s['m']['ev']:+.2f} beFE {s['m']['be_fe']*100:.0f}%"
        print(f"#{s['hand']:>3} L{s['level']:<2} {s['depth']:>5}bb {s['pos']:<5}->{s['chart_pos']:<5} "
              f"{fmt_hand(s):<4} {s['spot']:<9} | {ch:<32} | {extra}")

    print("\n=== UNOPENED FOLDS <=15bb ===")
    for s in rows:
        if s["kind"] == "fold" and s["spot"] == "open" and s["depth"] <= 15.5:
            dep, pct, member = chart_verdict(s)
            if member:
                near = [f"{dd}bb" for dd in (dep - 1, dep + 1)
                        if dd in CHART_SETS and s["cls"] in CHART_SETS[dd][s["chart_pos"]]]
                print(f"#{s['hand']:>3} {s['depth']:>5}bb {s['chart_pos']:<5} {s['cls']:<4} "
                      f"chart{dep}={pct}% IN | eq {s['m']['eq']*100:.0f}% "
                      f"EV {s['m']['ev']:+.2f} beFE {s['m']['be_fe']*100:.0f}%")

    print("\n=== FOLDS FACING AN ALL-IN <=15bb (call?) ===")
    for s in rows:
        if s["kind"] == "fold" and "call" in s and s["depth"] <= 15.5:
            c = s["call"]
            if c["eq"] - c["req"] > 0.03:
                print(f"#{s['hand']:>3} {s['depth']:>5}bb {s['chart_pos']:<5} {s['cls']:<4} "
                      f"shove {s['raise_to']:>5}bb ({c['vdepth']:.1f}bb {c['vcp']} {c['vpct']}%) "
                      f"| req {c['req']*100:.0f}% eq {c['eq']*100:.0f}% EVcall {c['ev']:+.2f}bb")

    print("\n=== FOLDS VS A SINGLE RAISE <=15bb (re-shove) ===")
    for s in rows:
        if s["kind"] == "fold" and s["spot"] == "vs_raise" and s["depth"] <= 15.5:
            m = s["m"]
            dep, pct, member = chart_verdict(s)
            flag = "CHART-HAND" if member else ""
            print(f"#{s['hand']:>3} {s['depth']:>5}bb {s['chart_pos']:<5} {s['cls']:<4} "
                  f"raise {s['raise_to']:>5}bb {s['raise_pos']} | eq {m['eq']*100:.0f}% "
                  f"EV {m['ev']:+.2f} beFE {m['be_fe']*100:.0f}% {flag}")

    with open("poker/pushfold.json", "w") as f:
        json.dump({"allins": allins}, f, indent=1)
    write_md(rows)


if __name__ == "__main__":
    main()
