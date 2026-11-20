"""Convert a GGPoker / Poker Unity .txt export into the tournament.json shape."""
import glob
import json
import os
import re
import sys

HAND_RE = re.compile(r"^Poker Hand #(\S+):.*-\s*(?:Level)?(\d+)\(([\d,]+)/([\d,]+)(?:\(([\d,]+)\))?\).*-\s*(\d{4}/\d{1,2}/\d{1,2} \d{2}:\d{2}:\d{2})")
TITLE_RE = re.compile(r"Tournament #\d+, (.+?) Hold'em")
TABLESIZE_RE = re.compile(r"(\d)-max")
SEATLINE_RE = re.compile(r"^Seat (\d+): (\S+) \(([\d,]+) in chips\)")
HERO_PAY_RE = None


def num(s):
    return int(s.replace(",", "")) if s else 0


def split_hands(text):
    blocks, cur = [], []
    for line in text.splitlines():
        if line.startswith("Poker Hand #"):
            if cur:
                blocks.append("\n".join(cur).strip())
            cur = [line]
        elif cur:
            cur.append(line)
    if cur:
        blocks.append("\n".join(cur).strip())
    return blocks


def hero_net_chips(block):
    """paid - collected for Hero, using the raw text only (no full parse)."""
    paid = 0
    got = 0
    uncalled = 0
    for line in block.splitlines():
        m = re.match(r"^Hero: (posts the ante|calls|bets) ([\d,]+)", line)
        if m:
            paid += num(m.group(2))
            continue
        m = re.match(r"^Hero: raises ([\d,]+) to ([\d,]+)", line)
        if m:
            paid += num(m.group(1))
            continue
        m = re.match(r"^Uncalled bet \(([\d,]+)\) returned to Hero", line)
        if m:
            uncalled += num(m.group(1))
            continue
        m = re.match(r"^Hero:? collected ([\d,]+) from", line)
        if m:
            got += num(m.group(1))
    return paid - uncalled - got


def convert(txt_path, out_path, title=None):
    text = open(txt_path, encoding="utf-8", errors="replace").read()
    blocks = split_hands(text)
    hands = []
    first_ts = last_ts = None
    levels = []
    bb_last = 160
    net_bb = 0.0
    for i, b in enumerate(blocks, 1):
        lines = b.splitlines()
        m = HAND_RE.match(lines[0])
        gid = re.match(r"^Poker Hand #(\S+?):", lines[0]).group(1)
        ts = m.group(6) if m else None
        lvl = int(m.group(2)) if m else None
        bb = num(m.group(4)) if m else 0
        if ts:
            first_ts = first_ts or ts
            last_ts = ts
        if lvl:
            levels.append(lvl)
        if bb:
            bb_last = bb
        tsn = TABLESIZE_RE.search(lines[1]) if len(lines) > 1 else None
        net = hero_net_chips(b)
        if bb:
            net_bb += net / bb
        hands.append({
            "game_number": gid,
            "table_size": int(tsn.group(1)) if tsn else None,
            "start_date_utc": ts,
            "x_pokerunity": {"raw_text": b},
            "_net_chips": net,
        })
    if title is None:
        tm = TITLE_RE.search(text)
        title = tm.group(1) if tm else os.path.basename(txt_path)
    def _dt(t):
        from datetime import datetime
        return datetime.strptime(t, "%Y/%m/%d %H:%M:%S")

    dur = int((_dt(last_ts) - _dt(first_ts)).total_seconds() // 60) if first_ts and last_ts else 0
    meta = {
        "id": None,
        "durationMinutes": dur,
        "buyinLabel": (re.search(r"(\$[\d.]+)", title).group(1) + " NLHE") if re.search(r"(\$[\d.]+)", title) else "",
        "title": f"{title} — 2026/11/13" if "2026" not in title else title,
        "siteLabel": "GGPoker",
        "handCount": len(hands),
        "netBb": round(net_bb, 1),
        "levelFrom": min(levels) if levels else None,
        "levelTo": max(levels) if levels else None,
        "playedAt": first_ts,
        "hands": hands,
    }
    json.dump({"tournament": meta}, open(out_path, "w"))
    # net bb in Poker Unity's convention = sum of per-hand net/bb (parser-based,
    # so antes and uncalled-bet credits are handled the same way as the reports)
    from poker import review as _rv
    _, hands_ = _rv.build_hands(out_path)
    meta["netBb"] = round(sum(h["net_bb"] for h in hands_), 1)
    json.dump({"tournament": meta}, open(out_path, "w"))
    return meta


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else glob.glob("poker/hyper5/*.txt")[0]
    out = sys.argv[2] if len(sys.argv) > 2 else "poker/hyper5_tournament.json"
    m = convert(src, out)
    print(f"{m['title']}: {m['handCount']} hands, L{m['levelFrom']}–L{m['levelTo']}, netBb {m['netBb']}")
