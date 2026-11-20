"""Parser for GGPoker hand-history raw_text stored by Poker Unity export."""
import json
import re

SEAT_RE = re.compile(r"^Seat (\d+): (\S+) \(([\d,]+) in chips\)")
DEALT_RE = re.compile(r"^Dealt to (\S+) \[([^\]]+)\]")
CARDS_RE = re.compile(r"\[([^\]]+)\]")
ACTION_RE = re.compile(r"^(\S+): (posts the ante|posts small blind|posts big blind|folds|checks|calls|bets|raises)(?: ([\d,]+))?(?: to ([\d,]+))?(.*)$")
STREET_RE = re.compile(r"^\*\*\* (FLOP|TURN|RIVER|SHOWDOWN|SUMMARY) \*\*\*")
HEADER_RE = re.compile(r"Level\s*(\d+)\(([\d,]+)/([\d,]+)(?:\(([\d,]+)\))?\)")
SHOWS_RE = re.compile(r"^(\S+): shows \[([^\]]+)\]")
COLLECT_RE = re.compile(r"^(\S+?):?\s?collected ([\d,]+) from (?:the )?(?:main |side )?pot")
UNCALLED_RE = re.compile(r"^Uncalled bet \(([\d,]+)\) returned to (\S+)")
TOTALPOT_RE = re.compile(r"^Total pot ([\d,]+)")


def num(s):
    if s is None:
        return 0
    return int(s.replace(",", ""))


def split_cards(s):
    out = []
    for tok in s.split():
        tok = tok.strip()
        m = re.match(r"^([2-9TJQKA])([shdc])$", tok, re.I)
        if m:
            out.append(m.group(1).upper() + m.group(2).lower())
    return out


def parse_hand(h):
    raw = h["x_pokerunity"]["raw_text"]
    lines = [l.strip() for l in raw.splitlines() if l.strip()]
    out = {
        "game_number": h.get("game_number"),
        "level": None, "sb": 0, "bb": 0, "ante": 0,
        "button_seat": None, "seats": {}, "hero_name": "Hero",
        "hero_seat": None, "hero_cards": [], "board": [],
        "streets": [], "showdown": {}, "collected": {},
        "total_pot": 0, "allin": [], "table_size": h.get("table_size"),
        "date": h.get("start_date_utc"), "raw": raw,
    }
    m = HEADER_RE.search(lines[0])
    if m:
        out["level"] = int(m.group(1))
        out["sb"] = num(m.group(2))
        out["bb"] = num(m.group(3))
        out["ante"] = num(m.group(4))
    m = re.search(r"Seat #(\d+) is the button", lines[1])
    if m:
        out["button_seat"] = int(m.group(1))

    cur = {"street": "Preflop", "cards": [], "actions": []}
    out["streets"].append(cur)
    contrib = {}
    for line in lines:
        if line.startswith("*** SUMMARY"):
            cur = None
            continue
        sm = STREET_RE.match(line)
        if sm:
            name = sm.group(1)
            if name in ("FLOP", "TURN", "RIVER"):
                cards = split_cards(CARDS_RE.findall(line)[-1])
                out["board"].extend(cards)
                cur = {"street": name.title(), "cards": cards, "actions": []}
                out["streets"].append(cur)
                contrib = {}
            elif name == "SHOWDOWN":
                cur = {"street": "Showdown", "cards": [], "actions": []}
                out["streets"].append(cur)
                contrib = {}
            continue
        sm = SEAT_RE.match(line)
        if sm:
            seat = int(sm.group(1))
            out["seats"][seat] = {"name": sm.group(2), "stack": num(sm.group(3))}
            if sm.group(2) == "Hero":
                out["hero_seat"] = seat
            continue
        dm = DEALT_RE.match(line)
        if dm and dm.group(1) == "Hero":
            out["hero_cards"] = split_cards(dm.group(2))
            continue
        if line.startswith("*** HOLE CARDS ***"):
            continue
        sh = SHOWS_RE.match(line)
        if sh:
            out["showdown"][sh.group(1)] = split_cards(sh.group(2))
            continue
        cm = COLLECT_RE.match(line)
        if cm:
            who_ = cm.group(1)
            out["collected"][who_] = out["collected"].get(who_, 0) + num(cm.group(2))
            continue
        um = UNCALLED_RE.match(line)
        if um:
            amt, who = num(um.group(1)), um.group(2)
            if cur is not None and cur["actions"]:
                # credit the uncalled portion back
                for a in reversed(cur["actions"]):
                    if a["player"] == who and a.get("paid"):
                        # keep the pre-credit amount: that is what was really in
                        # the pot while other players were deciding
                        a["committed"] = a["paid"]
                        a["paid"] = max(0, a["paid"] - amt)
                        a["uncalled"] = amt
                        break
            continue
        tp = TOTALPOT_RE.match(line)
        if tp:
            out["total_pot"] = num(tp.group(1))
            continue
        am = ACTION_RE.match(line)
        if am and cur is not None:
            who, verb, a1, a2, tail = am.groups()
            if verb == "posts the ante":
                paid = num(a1)          # antes are pot money, not part of the betting round
            else:
                before = contrib.get(who, 0)
                if verb.startswith("posts"):
                    paid = num(a1)
                elif verb in ("calls", "bets"):
                    paid = num(a1)
                elif verb == "raises":
                    paid = num(a2) - before if a2 else num(a1)
                else:
                    paid = 0
                paid = max(0, paid)
                contrib[who] = before + paid
            act = {"player": who, "action": verb, "paid": paid, "committed": paid,
                   "to": num(a2) if a2 else num(a1), "raw": line}
            if "all-in" in tail:
                act["allin"] = True
                out["allin"].append(who)
            cur["actions"].append(act)
    return out


def load(path="poker/tournament.json"):
    d = json.load(open(path))["tournament"]
    hands = [parse_hand(h) for h in d["hands"]]
    return d, hands


if __name__ == "__main__":
    d, hands = load()
    print("hands parsed:", len(hands))
    h = hands[0]
    print(json.dumps({k: v for k, v in h.items() if k != "streets"}, indent=1)[:1200])
    for s in h["streets"]:
        print(s["street"], s["cards"])
        for a in s["actions"]:
            print("   ", a["player"], a["action"], a["paid"], a["to"])
    # sanity: hero paid per hand vs collected
    tot_paid = 0
    for hh in hands:
        paid = sum(a["paid"] for s in hh["streets"] for a in s["actions"] if a["player"] == "Hero")
        got = hh["collected"].get("Hero", 0)
        tot_paid += paid - got
    print("hero net chips (sum paid-collected):", -tot_paid)
