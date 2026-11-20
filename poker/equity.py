"""7-card hand evaluator, Monte-Carlo equity and simple range models."""
import itertools
import json
import os
import random
from collections import Counter

RANKS = "23456789TJQKA"
RV = {r: i + 2 for i, r in enumerate(RANKS)}
SUITS = "shdc"
DECK = [r + s for s in SUITS for r in RANKS]
CACHE = "poker/preflop_rank.json"


def straight_high(ranks):
    rs = sorted(set(ranks), reverse=True)
    if 14 in rs:
        rs = rs + [1]
    run = 1
    for i in range(1, len(rs)):
        if rs[i - 1] - 1 == rs[i]:
            run += 1
            if run >= 5:
                return rs[i] + 4
        elif rs[i - 1] == rs[i]:
            continue
        else:
            run = 1
    return 0


def eval7(cards):
    """cards: list of 7 (or 5-6) 'As' strings. Returns comparable tuple."""
    ranks = [RV[c[0]] for c in cards]
    suits = [c[1] for c in cards]
    sc = Counter(suits)
    flush_suit = None
    for s, n in sc.items():
        if n >= 5:
            flush_suit = s
            break
    rc = Counter(ranks)
    if flush_suit:
        fr = sorted([RV[c[0]] for c in cards if c[1] == flush_suit], reverse=True)
        sf = straight_high(fr)
        if sf:
            return (8, sf)
        return (5, tuple(fr[:5]))
    counts = sorted(rc.items(), key=lambda kv: (-kv[1], -kv[0]))
    quad = [r for r, n in counts if n == 4]
    trips = [r for r, n in counts if n == 3]
    pairs = [r for r, n in counts if n == 2]
    if quad:
        q = quad[0]
        kick = max(r for r in ranks if r != q)
        return (7, q, kick)
    if trips and (len(trips) > 1 or pairs):
        t = max(trips)
        p = max([r for r in pairs] + [r for r in trips if r != t])
        return (6, t, p)
    st = straight_high(ranks)
    if st:
        return (4, st)
    if trips:
        t = trips[0]
        ks = sorted([r for r in ranks if r != t], reverse=True)[:2]
        return (3, t, ks[0], ks[1])
    if len(pairs) >= 2:
        p = sorted(pairs, reverse=True)[:2]
        ks = sorted([r for r in ranks if r not in p], reverse=True)
        return (2, p[0], p[1], ks[0])
    if pairs:
        p = pairs[0]
        ks = sorted([r for r in ranks if r != p], reverse=True)[:3]
        return (1, p, ks[0], ks[1], ks[2])
    ks = sorted(ranks, reverse=True)[:5]
    return (0, ks[0], ks[1], ks[2], ks[3], ks[4])


def show(t):
    names = {8: "Straight flush", 7: "Quads", 6: "Full house", 5: "Flush",
             4: "Straight", 3: "Trips", 2: "Two pair", 1: "One pair", 0: "High card"}
    return names[t[0]]


# ---------- ranges ----------

def hand_class(a, b):
    r1, r2 = sorted([RV[a[0]], RV[b[0]]], reverse=True)
    n1 = RANKS[r1 - 2]
    n2 = RANKS[r2 - 2]
    if r1 == r2:
        return n1 + n2
    suited = a[1] == b[1]
    return n1 + n2 + ("s" if suited else "o")


def class_combos(cls):
    """All concrete combos for a 169 class."""
    hi, lo = cls[0], cls[1]
    out = []
    if hi == lo:
        for s1, s2 in itertools.combinations(SUITS, 2):
            out.append((hi + s1, lo + s2))
    elif len(cls) == 2:  # e.g. AK (unspecified) -> suited + offsuit
        out.extend(class_combos(hi + lo + "s"))
        out.extend(class_combos(hi + lo + "o"))
    elif cls[2] == "s":
        for s in SUITS:
            out.append((hi + s, lo + s))
    else:
        for s1 in SUITS:
            for s2 in SUITS:
                if s1 != s2:
                    out.append((hi + s1, lo + s2))
    return out


def equity_preflop(hero, villain_combos, iters=6000, seed=7):
    rnd = random.Random(seed)
    dead = set(hero)
    combos = [c for c in villain_combos if c[0] not in dead and c[1] not in dead]
    if not combos:
        return 0.5
    wins = ties = 0
    for _ in range(iters):
        v = rnd.choice(combos)
        used = dead | {v[0], v[1]}
        deck = [c for c in DECK if c not in used]
        board = rnd.sample(deck, 5)
        h = eval7(hero + board)
        k = eval7([v[0], v[1]] + board)
        if h > k:
            wins += 1
        elif h == k:
            ties += 1
    return (wins + ties / 2) / iters


def equity_board(hero, board, villain_combos, iters=6000, seed=11):
    rnd = random.Random(seed)
    dead = set(hero) | set(board)
    combos = [c for c in villain_combos if c[0] not in dead and c[1] not in dead]
    if not combos:
        return 0.5
    need = 5 - len(board)
    wins = ties = 0
    for _ in range(iters):
        v = rnd.choice(combos)
        used = dead | {v[0], v[1]}
        run = [c for c in DECK if c not in used]
        full = board + (rnd.sample(run, need) if need else [])
        h = eval7(hero + full)
        k = eval7([v[0], v[1]] + full)
        if h > k:
            wins += 1
        elif h == k:
            ties += 1
    return (wins + ties / 2) / iters


def board_strength(hand_cards, board):
    """0..1 rough made-hand/draw strength used to filter a betting range."""
    ev = eval7(hand_cards + board)
    base = {0: 0.0, 1: 0.45, 2: 0.7, 3: 0.85, 4: 0.9, 5: 0.95, 6: 0.97, 7: 0.99, 8: 1.0}[ev[0]]
    # draws
    allc = hand_cards + board
    suits = Counter(c[1] for c in allc)
    for s, n in suits.items():
        if n == 4 and any(c[1] == s for c in hand_cards):
            base = max(base, 0.4)
    return base


def load_preflop_rank():
    if os.path.exists(CACHE):
        return json.load(open(CACHE))
    classes = []
    for i, hi in enumerate(RANKS):
        for j, lo in enumerate(RANKS):
            if i > j:
                classes.append(hi + lo + "s")
                classes.append(hi + lo + "o")
            elif i == j:
                classes.append(hi + lo)
    scores = {}
    for cls in classes:
        c = class_combos(cls)[0]
        scores[cls] = _equity_vs_random(list(c), iters=1500)
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    data = {"order": [c for c, _ in ranked], "scores": scores}
    json.dump(data, open(CACHE, "w"))
    return data


def _equity_vs_random(hero, iters=1500, seed=3):
    rnd = random.Random(seed)
    dead = set(hero)
    wins = ties = 0
    for _ in range(iters):
        deck = [c for c in DECK if c not in dead]
        v = rnd.sample(deck, 2)
        used = dead | set(v)
        rest = [c for c in DECK if c not in used]
        board = rnd.sample(rest, 5)
        h = eval7(hero + board)
        k = eval7(v + board)
        if h > k:
            wins += 1
        elif h == k:
            ties += 1
    return (wins + ties / 2) / iters


def top_range(pct, rank_data=None):
    """Combos of the top `pct` (0-1) of hands by preflop equity vs random."""
    rank_data = rank_data or load_preflop_rank()
    order = rank_data["order"]
    n = max(1, int(round(len(order) * pct)))
    combos = []
    for cls in order[:n]:
        combos.extend(class_combos(cls))
    return combos


def pct_of(hand, rank_data=None):
    """Percentile (0=best) of a starting hand class."""
    rank_data = rank_data or load_preflop_rank()
    order = rank_data["order"]
    cls = hand_class(hand[0], hand[1])
    idx = order.index(cls)
    return (idx + 1) / len(order)


if __name__ == "__main__":
    print("AA vs KK:", round(equity_preflop(["As", "Ah"], class_combos("KK"), 20000), 3))
    print("AKs vs QQ:", round(equity_preflop(["As", "Ks"], class_combos("QQ"), 20000), 3))
    print("72o vs random:", round(_equity_vs_random(["7c", "2d"], 20000), 3))
    print("eval royal:", show(eval7(["As", "Ks", "Qs", "Js", "Ts", "2c", "3d"])))
    print("eval boat:", show(eval7(["As", "Ah", "Ad", "Kc", "Kd", "2c", "3d"])))
