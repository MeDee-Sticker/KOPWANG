"""Per-villain tendencies from the 205-hand export.

Only what a hand history can actually show is counted: preflop frequencies,
open width by seat at deep stacks (>=25bb, where open-shoving is not a thing),
short-stack shoves separately, folds vs raises, flop c-bet / fold-to-bet,
postflop aggression and the hands shown at showdown.

Bluffing cannot be measured directly (folded cards are never seen), so it is
proxied by postflop aggression frequency + river bets that went to showdown.
"""
import json
from collections import Counter, defaultdict

import poker.equity as eqm
import poker.hh as hh
import poker.review as rv

ST = defaultdict(Counter)
SHOWN = defaultdict(list)
VSHERO = defaultdict(list)
SEAT = {}


META = {}


def seat_of(h):
    return {v["name"]: s for s, v in h["seats"].items()}


def behind_map(h):
    occ = sorted(h["seats"])
    n = len(occ)
    order, cur = [], h["button_seat"]
    for _ in range(n):
        order.append(cur)
        cur = cur + 1 if cur + 1 <= max(occ) else min(occ)
        while cur not in occ:
            cur = cur + 1 if cur + 1 <= max(occ) else min(occ)
    idx = {s: i for i, s in enumerate(order)}

    def behind(seat):
        return (n - 1) - ((idx[seat] - 3) % n)
    return behind


def bucket(behind):
    if behind >= 6:
        return "EP"
    if behind >= 4:
        return "MP"
    if behind >= 2:
        return "LP"
    if behind == 1:
        return "SB"
    return "BB"


def stack_bucket(bb_stack):
    if bb_stack >= 25:
        return "deep"
    if bb_stack >= 12:
        return "mid"
    return "short"


def analyse():
    d, hands = rv.build_hands()
    META.update(title=d["title"], hands=len(hands),
                preflop_end=sum(1 for h in hands
                                if not any(x["street"] != "Preflop" for x in h["streets"])))
    for h in hands:
        bb = h["bb"]
        pf = h["streets"][0]
        names = list(seat_of(h))
        sb_map = seat_of(h)
        behind = behind_map(h)
        seats = h["seats"]

        def stackbb(name):
            return seats[sb_map[name]]["stack"] / bb

        for n in names:
            if n != "Hero":
                ST[n]["hands"] += 1

        n_raises = n_limps = 0
        aggressor = first_raiser = None
        last_raise_allin = False
        vpip, pfr = set(), set()
        for a in pf["actions"]:
            p, act = a["player"], a["action"]
            if act.startswith("posts"):
                continue
            bk = bucket(behind(sb_map[p]))
            sk = stack_bucket(stackbb(p))
            if p != "Hero":
                st = ST[p]
                if act in ("calls", "raises", "bets") and p not in vpip:
                    vpip.add(p)
                    st["vpip"] += 1
                if act == "raises" and p not in pfr:
                    pfr.add(p)
                    st["pfr"] += 1
                if n_raises == 0 and n_limps == 0:
                    st["rfi_opp"] += 1
                    st[f"rfi_opp_{sk}"] += 1
                    st[f"rfi_opp_{sk}_{bk}"] += 1
                    if act == "raises":
                        st["rfi"] += 1
                        st[f"rfi_{sk}"] += 1
                        st[f"rfi_{sk}_{bk}"] += 1
                        size = (a["to"] or a["paid"]) / bb
                        if a.get("allin"):
                            st["open_shove"] += 1
                            st["shove_" + sk] += 1
                        elif size <= 2.5:
                            st["open_min"] += 1
                        elif size <= 4:
                            st["open_3x"] += 1
                        else:
                            st["open_big"] += 1
                    elif act == "calls":
                        st["limp"] += 1
                elif n_raises == 0:
                    if act == "calls":
                        st["overlimp"] += 1
                    elif act == "raises":
                        st["iso_open"] += 1
                if n_raises >= 1:
                    st["faced_raise"] += 1
                    if act == "folds":
                        st["fold_vs_raise"] += 1
                    elif act == "calls":
                        st["call_vs_raise"] += 1
                    else:
                        st["reraise"] += 1
                    if bk in ("SB", "BB"):
                        st["blind_face"] += 1
                        if act == "folds":
                            st["blind_fold"] += 1
                        elif act == "calls":
                            st["blind_call"] += 1
                        else:
                            st["blind_3bet"] += 1
                    if last_raise_allin:
                        st["faced_jam"] += 1
                        if act == "folds":
                            st["fold_vs_jam"] += 1
                        elif act == "calls":
                            st["call_vs_jam"] += 1
            if act in ("raises", "bets"):
                n_raises += 1
                if first_raiser is None:
                    first_raiser = p
                aggressor = p
                last_raise_allin = bool(a.get("allin"))
            elif act == "calls" and n_raises == 0:
                n_limps += 1

        if first_raiser and first_raiser != "Hero" and bucket(behind(sb_map["Hero"])) in ("SB", "BB"):
            ST[first_raiser]["attacked_hero_blind"] += 1

        # ---- postflop ----
        folded_pf = {a["player"] for a in pf["actions"] if a["action"] == "folds"}
        has_flop = any(s["street"] == "Flop" for s in h["streets"])
        if has_flop:
            for n in names:
                if n != "Hero" and n not in folded_pf:
                    ST[n]["saw_flop"] += 1
        for street in h["streets"]:
            nm = street["street"]
            if nm in ("Preflop", "Showdown"):
                continue
            bet_seen = False
            for a in street["actions"]:
                p, act = a["player"], a["action"]
                if p != "Hero":
                    st = ST[p]
                    if nm == "Flop":
                        if p == aggressor and not bet_seen:
                            st["cbet_opp"] += 1
                            if act in ("bets", "raises"):
                                st["cbet"] += 1
                        if p != aggressor and bet_seen:
                            st["faced_flop_bet"] += 1
                            if act == "folds":
                                st["fold_flop_bet"] += 1
                            elif act == "calls":
                                st["call_flop_bet"] += 1
                            else:
                                st["raise_flop_bet"] += 1
                        if act in ("checks", "calls", "bets", "raises"):
                            st["acts_flop"] += 1
                    if act in ("bets", "raises"):
                        st["agg_" + nm.lower()] += 1
                        st["acts_" + nm.lower()] += 1
                    elif act == "calls":
                        st["call_" + nm.lower()] += 1
                        st["acts_" + nm.lower()] += 1
                    elif act == "checks":
                        st["check_" + nm.lower()] += 1
                        st["acts_" + nm.lower()] += 1
                if act in ("bets", "raises"):
                    bet_seen = True

        # ---- showdown / net ----
        for n, cards in h["showdown"].items():
            if n == "Hero":
                continue
            st = ST[n]
            st["showdown"] += 1
            made = eqm.eval7(cards + h["board"])
            st["sd_" + eqm.show(made).replace(" ", "_")] += 1
            if h["collected"].get(n, 0) > 0:
                st["sd_won"] += 1
            river_agg = any(a["player"] == n and a["action"] in ("bets", "raises")
                            for s in h["streets"] if s["street"] == "River"
                            for a in s["actions"])
            if river_agg:
                st["river_agg_sd"] += 1
            SHOWN[n].append({"hand": h["no"], "cards": cards, "made": eqm.show(made),
                             "won": h["collected"].get(n, 0) > 0,
                             "river_agg": river_agg})
        for n in names:
            if n == "Hero":
                continue
            paid = sum(a["paid"] for s in h["streets"] for a in s["actions"]
                       if a["player"] == n)
            ST[n]["net_bb"] += (h["collected"].get(n, 0) - paid) / bb
            if any(a["player"] == "Hero" for s in h["streets"] for a in s["actions"]):
                VSHERO[n].append(h["no"])
    return hands


def pct(a, b):
    return f"{100*a/b:.0f}%" if b else "–"


def label(st):
    n = max(1, st["hands"])
    if n < 30:
        return "sample น้อย"
    vpip, pfr = st["vpip"] / n, st["pfr"] / n
    if st["rfi_opp"] >= 8 and st["rfi"] == 0:
        return "limper/caller"
    if st["open_shove"] >= 4 and st["open_shove"] >= 0.45 * max(1, st["rfi"]):
        return "short-stack jammer"
    if vpip < 0.16:
        return "nit"
    if pfr < 0.12:
        return "tight-passive"
    if pfr >= 0.18 and vpip >= 0.28:
        return "LAG"
    if pfr >= 0.17:
        return "TAG"
    return "semi-TAG"


def open_cols(st, sk="deep"):
    out = []
    for bk in ("EP", "MP", "LP", "SB"):
        o, r = st[f"rfi_opp_{sk}_{bk}"], st[f"rfi_{sk}_{bk}"]
        out.append(pct(r, o) if o >= 3 else ("–" if not o else f"({r}/{o})"))
    return out


def main():
    analyse()
    rows = sorted(ST.items(), key=lambda kv: -kv[1]["hands"])
    print(f"{'name':<10}{'hands':>6}{'vpip':>7}{'pfr':>6}{'open@25+ EP/MP/LP/SB':>26}"
          f"{'shove':>7}{'f/raise':>9}{'3bet':>6}{'flop':>6}{'cbet':>9}{'f/cbet':>9}{'SD':>4}  style")
    for n, st in rows[:18]:
        oc = open_cols(st)
        print(f"{n:<10}{st['hands']:>6}{pct(st['vpip'], st['hands']):>7}"
              f"{pct(st['pfr'], st['hands']):>6}"
              f"{' / '.join(oc):>26}{st['open_shove']:>7}"
              f"{pct(st['fold_vs_raise'], st['faced_raise']):>9}"
              f"{pct(st['reraise'], st['faced_raise']):>6}"
              f"{st['saw_flop']:>6}{pct(st['cbet'], st['cbet_opp']):>9}"
              f"{pct(st['fold_flop_bet'], st['faced_flop_bet']):>9}"
              f"{st['showdown']:>4}  {label(st)}")

    pool = Counter()
    for n, st in rows:
        for k, v in st.items():
            pool[k] += v
    print(f"\nPOOL hands {pool['hands']} vpip {pct(pool['vpip'], pool['hands'])} "
          f"pfr {pct(pool['pfr'], pool['hands'])} rfi {pct(pool['rfi'], pool['rfi_opp'])} "
          f"open@25+ {open_cols(pool)} shove {pool['open_shove']} "
          f"fold-vs-raise {pct(pool['fold_vs_raise'], pool['faced_raise'])} "
          f"3bet {pct(pool['reraise'], pool['faced_raise'])} "
          f"| flop cbet {pct(pool['cbet'], pool['cbet_opp'])} "
          f"fold-vs-bet {pct(pool['fold_flop_bet'], pool['faced_flop_bet'])} "
          f"| agg f/t/r {pool['agg_flop']}/{pool['agg_turn']}/{pool['agg_river']} "
          f"calls {pool['call_flop']}/{pool['call_turn']}/{pool['call_river']} "
          f"| SD {pool['showdown']} won {pool['sd_won']}")

    print("\n=== detail (>=40 hands) ===")
    for n, st in rows:
        if st["hands"] < 40:
            continue
        print(f"\n--- {n} ({st['hands']} hands, {label(st)}) ---")
        print(f"  vpip {st['vpip']} pfr {st['pfr']} rfi {st['rfi']}/{st['rfi_opp']} "
              f"shove {st['open_shove']} min {st['open_min']} 3x {st['open_3x']} big {st['open_big']} "
              f"limp {st['limp']} overlimp {st['overlimp']} iso {st['iso_open']}")
        for sk in ("deep", "mid", "short"):
            o, r = st[f"rfi_opp_{sk}"], st[f"rfi_{sk}"]
            if o:
                print(f"    {sk:5} open {r}/{o} ({pct(r,o)})  " + " ".join(
                    f"{bk}:{st['rfi_'+sk+'_'+bk]}/{st['rfi_opp_'+sk+'_'+bk]}"
                    for bk in ("EP", "MP", "LP", "SB")
                    if st[f"rfi_opp_{sk}_{bk}"]))
        print(f"  faced raise {st['faced_raise']}: fold {st['fold_vs_raise']} call {st['call_vs_raise']} "
              f"3bet {st['reraise']} | jam {st['faced_jam']}: fold {st['fold_vs_jam']} call {st['call_vs_jam']}")
        print(f"  blinds {st['blind_face']}: fold {st['blind_fold']} call {st['blind_call']} 3bet {st['blind_3bet']}")
        print(f"  flop seen {st['saw_flop']} cbet {st['cbet']}/{st['cbet_opp']} faced {st['faced_flop_bet']} "
              f"(fold {st['fold_flop_bet']} call {st['call_flop_bet']} raise {st['raise_flop_bet']}) "
              f"agg {st['agg_flop']}/{st['agg_turn']}/{st['agg_river']} "
              f"call {st['call_flop']}/{st['call_turn']}/{st['call_river']}")
        if SHOWN[n]:
            print("  shown:", "; ".join(
                f"#{x['hand']} {' '.join(x['cards'])} {x['made']}"
                f"{' [bet river]' if x['river_agg'] else ''}{' W' if x['won'] else ' L'}"
                for x in SHOWN[n]))
        print(f"  vs hero {len(VSHERO[n])} hands, attacked hero blind {st['attacked_hero_blind']}")

    write_md(rows, pool)
    with open("poker/villains.json", "w") as f:
        json.dump({n: dict(st) for n, st in rows}, f, indent=1)


def write_md(rows, pool):
    big = [(n, st) for n, st in rows if st["hands"] >= 40]
    mid = [(n, st) for n, st in rows if 20 <= st["hands"] < 40]
    L = []
    A = L.append
    A(f"# อ่านคู่ต่อสู้ — {META['title']} ({META['hands']} hands)\n")
    A("ทุกตัวเลขมาจาก hand history ที่มีจริง: preflop frequency, ความกว้าง open "
      "แยกตามตำแหน่ง **ที่ stack ≥25bb** (ตัดช่วงที่คนเปิด all-in ออก), "
      "จำนวน shove ตอน short, fold vs raise, c-bet/fold vs bet บน flop, "
      "aggression และมือที่โชว์ตอน showdown\n")

    A("\n## Pool baseline\n")
    A("| stat | pool |\n|---|---|")
    A(f"| VPIP / PFR | {pct(pool['vpip'], pool['hands'])} / {pct(pool['pfr'], pool['hands'])} |")
    A(f"| open (stack ≥25bb): EP / MP / LP / SB | " +
      " / ".join(open_cols(pool)) + " |")
    A(f"| open shove ทั้งเซสชัน | {pool['open_shove']} |")
    A(f"| open limp | {pool['limp']} |")
    A(f"| fold vs raise | {pct(pool['fold_vs_raise'], pool['faced_raise'])} "
      f"({pool['fold_vs_raise']}/{pool['faced_raise']}) |")
    A(f"| 3-bet | {pct(pool['reraise'], pool['faced_raise'])} |")
    A(f"| flop c-bet | {pct(pool['cbet'], pool['cbet_opp'])} ({pool['cbet']}/{pool['cbet_opp']}) |")
    A(f"| fold vs flop bet | {pct(pool['fold_flop_bet'], pool['faced_flop_bet'])} "
      f"({pool['fold_flop_bet']}/{pool['faced_flop_bet']}) |")
    A(f"| bets/raises flop-turn-river | {pool['agg_flop']} / {pool['agg_turn']} / {pool['agg_river']} |")
    A(f"| calls flop-turn-river | {pool['call_flop']} / {pool['call_turn']} / {pool['call_river']} |")
    A(f"| showdowns | {pool['showdown']} |")

    A("\n## คนที่เจอบ่อย (≥40 มือ)\n")
    A("| name | hands | VPIP | PFR | open@25+ EP | MP | LP | SB | shove | limp | "
      "fold vs raise | 3-bet | flops | c-bet | fold vs bet | SD | style |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n, st in big:
        oc = open_cols(st)
        A(f"| {n} | {st['hands']} | {pct(st['vpip'], st['hands'])} | "
          f"{pct(st['pfr'], st['hands'])} | " + " | ".join(oc) +
          f" | {st['open_shove']} | {st['limp']} | "
          f"{pct(st['fold_vs_raise'], st['faced_raise'])} ({st['fold_vs_raise']}/{st['faced_raise']}) | "
          f"{pct(st['reraise'], st['faced_raise'])} | {st['saw_flop']} | "
          f"{pct(st['cbet'], st['cbet_opp'])} ({st['cbet']}/{st['cbet_opp']}) | "
          f"{pct(st['fold_flop_bet'], st['faced_flop_bet'])} "
          f"({st['fold_flop_bet']}/{st['faced_flop_bet']}) | {st['showdown']} | {label(st)} |")

    A("\n## รายละเอียดรายคน\n")
    for n, st in big:
        A(f"\n### {n} — {st['hands']} มือ ({label(st)})\n")
        A(f"- preflop: VPIP {pct(st['vpip'], st['hands'])} / PFR {pct(st['pfr'], st['hands'])} · "
          f"RFI {st['rfi']}/{st['rfi_opp']} · min-raise {st['open_min']} · 3x {st['open_3x']} · "
          f"ใหญ่ {st['open_big']} · shove {st['open_shove']} · limp {st['limp']} · "
          f"overlimp {st['overlimp']} · iso {st['iso_open']}\n")
        for sk, th in (("deep", "≥25bb"), ("mid", "12–25bb"), ("short", "<12bb")):
            o, r = st[f"rfi_opp_{sk}"], st[f"rfi_{sk}"]
            if o:
                A(f"- open {th}: {r}/{o} ({pct(r, o)}) — " + " ".join(
                    f"{bk} {st['rfi_'+sk+'_'+bk]}/{st['rfi_opp_'+sk+'_'+bk]}"
                    for bk in ("EP", "MP", "LP", "SB") if st[f"rfi_opp_{sk}_{bk}"]) + "\n")
        A(f"- เจอ raise {st['faced_raise']}: fold {st['fold_vs_raise']} · call "
          f"{st['call_vs_raise']} · 3-bet+ {st['reraise']} | เจอ jam {st['faced_jam']}: "
          f"fold {st['fold_vs_jam']} · call {st['call_vs_jam']}\n")
        A(f"- blinds: เจอ raise {st['blind_face']} → fold {st['blind_fold']} · call "
          f"{st['blind_call']} · 3-bet {st['blind_3bet']}\n")
        A(f"- postflop: เห็น flop {st['saw_flop']} · c-bet {st['cbet']}/{st['cbet_opp']} · "
          f"เจอ bet บน flop {st['faced_flop_bet']} (fold {st['fold_flop_bet']} / call "
          f"{st['call_flop_bet']} / raise {st['raise_flop_bet']}) · "
          f"bet-raise f/t/r {st['agg_flop']}/{st['agg_turn']}/{st['agg_river']} · "
          f"call f/t/r {st['call_flop']}/{st['call_turn']}/{st['call_river']}\n")
        if SHOWN[n]:
            A("- showdown: " + "; ".join(
                f"#{x['hand']} {' '.join(x['cards'])} = {x['made']}"
                f"{' [bet river]' if x['river_agg'] else ''}{' W' if x['won'] else ' L'}"
                for x in SHOWN[n]) + "\n")
        A(f"- เจอ hero {len(VSHERO[n])} มือ · แอบเปิด blind hero {st['attacked_hero_blind']} ครั้ง\n")

    if mid:
        A("\n## กลุ่ม 20–39 มือ (อ่านได้คร่าว ๆ)\n")
        A("| name | hands | VPIP | PFR | open@25+ EP/MP/LP/SB | fold vs raise | SD |\n"
          "|---|---|---|---|---|---|---|")
        for n, st in mid:
            A(f"| {n} | {st['hands']} | {pct(st['vpip'], st['hands'])} | "
              f"{pct(st['pfr'], st['hands'])} | " + " / ".join(open_cols(st)) + " | "
              f"{pct(st['fold_vs_raise'], st['faced_raise'])} | {st['showdown']} |")

    A("\n## ข้อจำกัด\n")
    A(f"- {META['preflop_end']}/{META['hands']} มือจบก่อน flop → ต่อคนมีแค่ไม่กี่ flop; "
      "c-bet และ fold-vs-bet ของแต่ละคนเป็น **anecdote** (ตัวเลขในวงเล็บคือ sample)\n")
    A("- ไม่เห็นไพ่ที่ถูก fold → วัด bluff ตรง ๆ ไม่ได้ ใช้ river aggression + "
      "มือที่โชว์ตอน showdown แทน\n")
    A(f"- {len(rows)} คน ส่วนใหญ่ sample < 20 มือ: ใช้ค่า pool กับคนที่ระบุไว้เท่านั้น\n")
    A("- opponent ที่ชื่อซ้ำคือคนเดิมตลอดทัวร์นาเมนต์ แต่ไม่รู้ว่าเป็น reg หรือไม่\n")

    with open("poker/villains.md", "w") as f:
        f.write("\n".join(L) + "\n")
    print("wrote poker/villains.md", len(L), "lines")


if __name__ == "__main__":
    main()
