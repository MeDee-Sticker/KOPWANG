"""Builds a street-by-street review: pot odds, equity, EV for hero decisions."""
import json
import statistics
from collections import Counter, defaultdict

import poker.equity as eqm
import poker.hh as hh

RANK_DATA = eqm.load_preflop_rank()

POS8 = ["BTN", "SB", "BB", "UTG", "UTG+1", "LJ", "HJ", "CO"]
POS_BY_N = {
    8: ["BTN", "SB", "BB", "UTG", "UTG+1", "LJ", "HJ", "CO"],
    7: ["BTN", "SB", "BB", "UTG", "UTG+1", "HJ", "CO"],
    6: ["BTN", "SB", "BB", "UTG", "HJ", "CO"],
    5: ["BTN", "SB", "BB", "UTG", "CO"],
    4: ["BTN", "SB", "BB", "CO"],
    3: ["BTN", "SB", "BB"],
    2: ["BTN", "BB"],
}

RFI = {"UTG": 0.14, "UTG+1": 0.16, "LJ": 0.18, "HJ": 0.22,
       "CO": 0.26, "BTN": 0.42, "SB": 0.45, "BB": 0.0}
CALL_VS_RAISE = 0.30
THREE_BET = 0.11


def position_name(hand, seat):
    occupied = sorted(hand["seats"].keys())
    n = len(occupied)
    names = POS_BY_N.get(n, POS8[-n:] if n < 8 else POS8)
    if seat not in occupied:
        return "?"
    btn = hand["button_seat"]
    order = []
    cur = btn
    for _ in range(n):
        order.append(cur)
        cur = cur + 1 if cur + 1 <= max(occupied) else min(occupied)
        while cur not in occupied:
            cur = cur + 1 if cur + 1 <= max(occupied) else min(occupied)
    idx = order.index(seat)
    if n == 2:
        return "BTN/SB" if idx == 0 else "BB"
    return names[idx] if idx < len(names) else f"P{idx}"


def hero_paid_in_street(street, player):
    return sum(a["paid"] for a in street["actions"] if a["player"] == player)


def preflop_range_for(villain_action, villain_pos, stack_bb):
    """(pct, label) of villain's entering range."""
    if villain_action in ("raises", "bets"):
        if villain_action == "raises" and stack_bb <= 15:
            return 0.30, f"shove-ish range {int(0.30*100)}%"
        p = RFI.get(villain_pos, 0.24)
        return p, f"RFI {villain_pos} ~{int(p*100)}%"
    if villain_action == "calls":
        return CALL_VS_RAISE, "call-vs-raise ~30%"
    return 0.45, "limp/wide ~45%"


def build_hands(path=None):
    d, hands = hh.load(path or "poker/tournament.json")
    for i, h in enumerate(hands, 1):
        h["no"] = i
        h["hero_pos"] = position_name(h, h["hero_seat"])
        h["hero_stack"] = h["seats"].get(h["hero_seat"], {}).get("stack", 0)
        h["stack_bb"] = h["hero_stack"] / h["bb"] if h["bb"] else 0
        paid = sum(a["paid"] for s in h["streets"] for a in s["actions"] if a["player"] == "Hero")
        got = h["collected"].get("Hero", 0)
        h["net_chips"] = got - paid
        h["net_bb"] = h["net_chips"] / h["bb"] if h["bb"] else 0
    return d, hands


def analyze(hands):
    spots = []
    stat = Counter()
    for h in hands:
        hero = "Hero"
        pot = 0.0
        board_so_far = []
        # villain entering ranges (preflop)
        villain_pct = {}
        preflop_agg = None
        for si, street in enumerate(h["streets"]):
            if street["street"] == "Showdown":
                continue
            board_so_far = board_so_far + list(street["cards"])
            run_board = list(board_so_far)
            contrib = {}
            for a in street["actions"]:
                before = contrib.get(a["player"], 0)
                snapshot = dict(contrib)
                # pot before this action
                pot_before = pot
                pot += a["paid"]
                if a["paid"]:
                    contrib[a["player"]] = before + a["paid"]
                # ---- hero decision ----
                if a["player"] == hero and a["action"] in ("folds", "calls", "checks", "bets", "raises"):
                    to_call = max(0, max(snapshot.values() or [0]) - snapshot.get(hero, 0))
                    street_name = street["street"]
                    rec = {
                        "hand": h["no"], "level": h["level"], "bb": h["bb"],
                        "stack_bb": round(h["stack_bb"], 1), "pos": h["hero_pos"],
                        "cards": " ".join(h["hero_cards"]), "street": street_name,
                        "board": " ".join(run_board),
                        "action": a["action"], "paid": a["paid"],
                        "pot_before": pot_before, "to_call": to_call,
                    }
                    # villain + range
                    agg = None
                    for b in street["actions"]:
                        if b is a:
                            break
                        if b["player"] != hero and b["action"] in ("bets", "raises", "calls"):
                            agg = b
                    if street_name == "Preflop":
                        if agg is not None:
                            vpos = position_name(h, [s for s, v in h["seats"].items() if v["name"] == agg["player"]][0]) if any(v["name"] == agg["player"] for v in h["seats"].values()) else "?"
                            pct, label = preflop_range_for(agg["action"], vpos, h["stack_bb"])
                            villain_pct[agg["player"]] = pct
                            rec["villain_range"] = label
                            combos = eqm.top_range(pct, RANK_DATA)
                        else:
                            rec["villain_range"] = "random (~50% of field)"
                            combos = eqm.top_range(0.5, RANK_DATA)
                        rec["eq"] = eqm.equity_preflop(h["hero_cards"], combos, 4000)
                    else:
                        if agg is None:
                            rec["villain_range"] = "no bet - range unfiltered"
                            combos = eqm.top_range(0.4, RANK_DATA)
                        else:
                            pct = villain_pct.get(agg["player"], 0.35)
                            filtered = []
                            for c1, c2 in eqm.top_range(pct, RANK_DATA):
                                if eqm.board_strength([c1, c2], run_board) >= 0.45:
                                    filtered.append((c1, c2))
                            combos = filtered or eqm.top_range(pct, RANK_DATA)
                            rec["villain_range"] = f"~{int(pct*100)}% Pf range, bet-filtered"
                        rec["eq"] = eqm.equity_board(h["hero_cards"], run_board, combos, 4000)
                    # money math
                    call_amt = rec["to_call"] if rec["action"] in ("calls", "folds") else rec["paid"]
                    if rec["action"] in ("bets", "raises"):
                        B = rec["paid"]
                        P = pot_before
                        eq = rec["eq"]
                        if P > 0:
                            c_star = P / (P - eq * (P + 2 * B) + B) if (P - eq * (P + 2 * B) + B) != 0 else 1
                            c_star = min(1, max(0, c_star))
                            rec["req_fold"] = max(0.0, 1 - c_star)
                            rec["ev_if_called"] = eq * (P + 2 * B) - B
                        rec["note"] = "bet/raise"
                    else:
                        P = pot_before
                        call = call_amt
                        if rec["action"] in ("calls", "folds") and call > 0:
                            rec["pot_odds"] = call / (P + call)
                            rec["ev_call"] = rec["eq"] * (P + call) - call
                            rec["ev_call_bb"] = rec["ev_call"] / h["bb"]
                        else:
                            rec["pot_odds"] = None
                            rec["ev_call"] = 0.0
                        rec["note"] = rec["action"]
                    spots.append(rec)
                    # stats bookkeeping
                    if street_name == "Preflop":
                        if a["action"] in ("calls", "raises", "bets"):
                            stat["vpip"] += 1
                        if a["action"] in ("raises", "bets"):
                            stat["pfr"] += 1
                            if agg is not None and agg["action"] == "raises":
                                stat["3bet"] += 1
                        if agg is not None and agg["action"] == "raises" and a["action"] == "folds":
                            stat["fold_to_raise"] += 1
                        if agg is not None and agg["action"] == "raises":
                            stat["faced_raise"] += 1
                        if h["hero_pos"] in ("CO", "BTN", "SB"):
                            stat["steal_spot"] += 1
                            if a["action"] in ("raises", "bets"):
                                stat["steal"] += 1
                        if agg is None and a["action"] == "folds":
                            stat["unopened_fold"] += 1
            # end street
        # per-hand flags
        flop = next((s for s in h["streets"] if s["street"] == "Flop"), None)
        pf = next((s for s in h["streets"] if s["street"] == "Preflop"), None)
        hero_raised_pf = any(a["player"] == hero and a["action"] in ("raises", "bets")
                             for a in (pf["actions"] if pf else []))
        if flop and hero_raised_pf:
            stat["cbet_spot"] += 1
            if any(a["player"] == hero and a["action"] in ("bets", "raises") for a in flop["actions"]):
                stat["cbet"] += 1
        if flop and "Hero" in h["showdown"]:
            stat["showdown"] += 1
            if any(v.get("Hero", 0) > 0 for v in [h["collected"]]):
                stat["won_sd"] += 1
        if any(a["player"] == hero and a.get("allin") for s in h["streets"] for a in s["actions"]):
            stat["allin"] += 1
        if any(a["player"] == hero and a["action"] == "folds" and s["street"] == "River" for s in h["streets"] for a in s["actions"]):
            stat["river_fold"] += 1
    return spots, stat


def main():
    d, hands = build_hands()
    spots, stat = analyze(hands)
    n = len(hands)
    print("=== SESSION ===")
    print(f"hands {n} | levels {d['levelFrom']}-{d['levelTo']} | net {d['netBb']}bb | "
          f"net chips {sum(h['net_chips'] for h in hands)}")
    print("VPIP %.1f%%  PFR %.1f%%  3bet %.1f%%  fold-vs-raise %.1f%%" % (
        100 * stat["vpip"] / n, 100 * stat["pfr"] / n,
        100 * stat["3bet"] / max(1, stat["faced_raise"]),
        100 * stat["fold_to_raise"] / max(1, stat["faced_raise"])))
    print("steal %d/%d  flop cbet %d/%d  WTSD %d  won SD %d/%d  allins %d" % (
        stat["steal"], stat["steal_spot"], stat["cbet"], stat["cbet_spot"],
        stat["showdown"], stat["won_sd"], stat["showdown"], stat["allin"]))
    print("spots:", len(spots))
    json.dump({"spots": spots, "stats": dict(stat), "n": n},
              open("poker/spots.json", "w"), indent=1)
    # biggest postflop call mistakes
    calls = [s for s in spots if s["street"] != "Preflop" and s.get("pot_odds") is not None and s["to_call"] > 0]
    calls.sort(key=lambda s: (s["eq"] - s["pot_odds"]))
    print("\n=== WORST CALLS (eq - pot odds) ===")
    for s in calls[:8]:
        print(f"#{s['hand']} {s['pos']} {s['cards']} | {s['street']} {s['board']} | "
              f"call {s['to_call']} into {s['pot_before']} | eq {s['eq']*100:.0f}% "
              f"req {s['pot_odds']*100:.0f}% | EVc {s['ev_call_bb']:+.2f}bb")
    good_folds = [s for s in spots if s["street"] != "Preflop" and s["action"] == "folds"
                  and s.get("pot_odds") and s["eq"] > s["pot_odds"] + 0.08]
    print("\n=== FOLDS THAT HAD THE PRICE ===")
    for s in good_folds[:8]:
        print(f"#{s['hand']} {s['pos']} {s['cards']} | {s['street']} {s['board']} | "
              f"fold vs {s['to_call']} into {s['pot_before']} | eq {s['eq']*100:.0f}% req {s['pot_odds']*100:.0f}%")


if __name__ == "__main__":
    main()
