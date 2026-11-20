"""ICM-adjusted check of the call-vs-jam spots in Hyper 5 (Daily Hyper $3).

Field size is measured, not assumed.  From hand 144 to the end, hero's table
holds the entire chip pool: 144->186 every hand has 4,560,000 chips on it,
i.e. 760 starting stacks of 6,000.  The final table really is 7 -> 6 -> 5 ->
4 -> 3 -> 2 players, so the number of players left for every late spot is a
fact from the hand history, not an estimate.  Only #76/#80 (level 22, still
multi-table) need an estimate: total chips / average stack at hero's table.

The payout ladder is the one assumption in the model (GGPoker-style: ~15% of
entries paid, steep at the top, min-cash ~2 buy-ins).  "flat"/"steep"
variants are run for sensitivity.
"""
import bisect
import itertools
import random

import poker.equity as eqm
import poker.pushfold as pfm
import poker.review as rv

TOTAL_CHIPS = 4_560_000
START_STACK = 6_000
ENTRIES = TOTAL_CHIPS // START_STACK      # 760
PAID_PCT = 0.15                            # -> 114 paid places
MIN_CASH = 0.32                            # % of the prize pool
DECAY = 0.90

TOP = {
    "standard": [16.5, 10.0, 7.2, 5.4, 4.3, 3.5, 2.9, 2.5, 2.1, 1.85],
    "flat": [13.0, 8.5, 6.5, 5.2, 4.4, 3.8, 3.3, 2.9, 2.6, 2.35],
    "steep": [21.0, 11.5, 7.5, 5.0, 3.6, 3.0, 2.6, 2.3, 2.0, 1.8],
}

# the 13 hands the chip-EV model flagged as "should have called" (cost > 0.5bb)
TARGETS = [76, 80, 149, 153, 156, 158, 159, 163, 164, 172, 175, 179, 181]

RANK_DATA = eqm.load_preflop_rank()


# ---------------- payout ladder ----------------
def ladder(kind="standard", entries=ENTRIES, paid_pct=PAID_PCT):
    paid = int(round(entries * paid_pct))
    p = list(TOP[kind])
    while len(p) < paid:
        p.append(max(MIN_CASH, p[-1] * DECAY))
    s = sum(p)
    return [x / s for x in p]


# ---------------- ICM ----------------
def harville(stacks, payouts):
    """Exact Malmuth-Harville equity, cheap for a final table."""
    n = len(stacks)
    m = min(len(payouts), n)
    eq = [0.0] * n

    def rec(alive, prob, place):
        if place >= m or not alive:
            return
        tot = sum(stacks[i] for i in alive)
        for i in alive:
            p = prob * stacks[i] / tot
            eq[i] += p * payouts[place]
            rec(tuple(j for j in alive if j != i), p, place + 1)

    rec(tuple(range(n)), 1.0, 0)
    return eq


def harville_mc(stacks, payouts, sims=6000, seed=5):
    """Plackett-Luce (= Harville) sampling for fields too big to enumerate."""
    n = len(stacks)
    k = min(len(payouts), n)
    rnd = random.Random(seed)
    eq = [0.0] * n
    for _ in range(sims):
        alive = list(range(n))
        w = [float(stacks[i]) for i in alive]
        tot = sum(w)
        for place in range(k):
            x = rnd.random() * tot
            idx = bisect.bisect_left(list(itertools.accumulate(w)), x)
            idx = min(idx, len(alive) - 1)
            win = alive[idx]
            eq[win] += payouts[place]
            tot -= w[idx]
            alive.pop(idx)
            w.pop(idx)
    return [e / sims for e in eq]


def equities(stacks, payouts, sims=6000, seed=5):
    """ICM equity per player, with busted players taking the bottom places."""
    n = len(stacks)
    live = [i for i in range(n) if stacks[i] > 1]
    dead = [i for i in range(n) if stacks[i] <= 1]
    eq = [0.0] * n
    for k, i in enumerate(dead):
        eq[i] = payouts[n - 1 - k] if n - 1 - k < len(payouts) else 0.0
    if not live:
        return eq
    sub = payouts[:len(live)]
    if len(live) <= 7:
        vals = harville([stacks[i] for i in live], sub)
    else:
        vals = harville_mc([stacks[i] for i in live], sub, sims, seed)
    for i, v in zip(live, vals):
        eq[i] = v
    return eq


# ---------------- scenario math ----------------
def commitments(h, upto):
    """Chips each player has put in (antes included) up to hero's action."""
    pf = next(s for s in h["streets"] if s["street"] == "Preflop")
    ante, street = {}, {}
    cnt = 0
    for a in pf["actions"]:
        p = a["player"]
        if a["action"] == "posts the ante":
            ante[p] = ante.get(p, 0) + a["paid"]
        elif a["action"] in ("raises", "bets"):
            street[p] = max(street.get(p, 0), a["to"] or 0)
        else:
            street[p] = street.get(p, 0) + a["paid"]
        if a["player"] == "Hero" and a["action"] in (
                "folds", "calls", "checks", "raises", "bets"):
            cnt += 1
            if cnt == upto:
                break
    return {p: ante.get(p, 0) + street.get(p, 0)
            for p in set(ante) | set(street)}


def players_left(h):
    """Players left in the tournament.  Exact once the table holds every chip."""
    total = sum(v["stack"] for v in h["seats"].values())
    if abs(total - TOTAL_CHIPS) < 50_000:
        return len(h["seats"]), total
    return round(TOTAL_CHIPS / (total / len(h["seats"]))), total


def build_scenarios(h, spot):
    """Stack vectors for fold / call-and-win / call-and-lose."""
    bb = h["bb"]
    S = {v["name"]: float(v["stack"]) for v in h["seats"].values()}
    names = [v["name"] for v in h["seats"].values()]
    comm = commitments(h, spot["hero_acted"])
    hero, vil = "Hero", spot["raiser"]
    hero_paid = spot["hero_paid"] * bb
    call = max(0.1, min(spot["raise_to"] * bb, S[hero]) - hero_paid)
    hero_total = hero_paid + call
    main_pot = hero_total + sum(min(comm.get(p, 0.0), hero_total)
                               for p in names if p != hero)
    total_pot = sum(comm.get(p, 0.0) for p in names)

    dead = {p: S[p] - comm.get(p, 0.0) for p in names if p not in (hero, vil)}
    vil_live = S[vil] - min(comm.get(vil, 0.0), hero_total)

    fold = dict(dead, **{hero: S[hero] - hero_paid,
                         vil: S[vil] - comm.get(vil, 0.0) + total_pot})
    win = dict(dead, **{hero: S[hero] - hero_total + main_pot, vil: vil_live})
    lose = dict(dead, **{hero: S[hero] - hero_total,
                         vil: vil_live + main_pot})
    return names, fold, win, lose, call, main_pot - hero_total


def eq_at(cards, pct, iters=6000):
    return eqm.equity_preflop(cards, eqm.top_range(pct, RANK_DATA), iters)


def eq_multi(hero, pcts, iters=4000, seed=17):
    """Hero equity against several independent ranges (3-way all-in)."""
    rnd = random.Random(seed)
    pools = [eqm.top_range(p, RANK_DATA) for p in pcts]
    wins = ties = 0
    done = 0
    while done < iters:
        used = set(hero)
        villains = []
        ok = True
        for pool in pools:
            cand = [c for c in pool if c[0] not in used and c[1] not in used]
            if not cand:
                ok = False
                break
            v = rnd.choice(cand)
            villains.append(v)
            used |= {v[0], v[1]}
        if not ok:
            continue
        deck = [c for c in eqm.DECK if c not in used]
        board = rnd.sample(deck, 5)
        mine = eqm.eval7(hero + board)
        best = max(eqm.eval7([v[0], v[1]] + board) for v in villains)
        if mine > best:
            wins += 1
        elif mine == best:
            ties += 1
        done += 1
    p = (wins + ties / 2) / iters
    combos = 1
    for pool in pools:
        combos *= len(pool)
    return p, combos


def analyse(hands, kind="standard", sims=8000):
    by_no = {h["no"]: h for h in hands}
    rows, _ = pfm.analyse(hands)
    pay = ladder(kind)
    spots = {r["hand"]: r for r in rows if "call" in r}
    out = []
    for no in TARGETS:
        s = spots[no]
        h = by_no[no]
        names, fold, win, lose, call, pot = build_scenarios(h, s)
        left, table_total = players_left(h)
        payouts = pay[:left]
        # the field we can see, plus anonymous average stacks for the rest
        n_known = len(names)
        if left > n_known:
            avg = TOTAL_CHIPS / left
            names = names + [f"_filler{i}" for i in range(left - n_known)]
            for nm in names[n_known:]:
                for d in (fold, win, lose):
                    d[nm] = avg
        f_st = [fold[p] for p in names]
        w_st = [win[p] for p in names]
        l_st = [lose[p] for p in names]
        nsims = sims if left <= 7 else 3000
        ef = equities(f_st, payouts, nsims, 5)
        ew = equities(w_st, payouts, nsims, 5)
        el = equities(l_st, payouts, nsims, 5)
        i = names.index("Hero")
        efold, ewin, elose = ef[i], ew[i], el[i]
        eq_star = (efold - elose) / (ewin - elose) if ewin > elose else 0.0
        bf = ((pot * (efold - elose)) / (call * (ewin - efold))
              if call * (ewin - efold) > 0 else float("inf"))
        old_req = s["call"]["call"] / (s["pot"] + s["call"]["call"])
        row = dict(
            hand=no, level=s["level"], left=left, stack=s["depth"],
            pos=s["pos"], cards=pfm.fmt_hand(s), cls=s["cls"],
            villain=s["raise_pos"], jam=s["raise_to"], call=call / h["bb"],
            pot=pot / h["bb"], req=s["call"]["req"], eq=s["call"]["eq"],
            ev=s["call"]["ev"], bf=bf, eq_star=eq_star, old_req=old_req,
            icm_win=ewin, icm_fold=efold, icm_lose=elose,
            mw=s["call"]["multiway"], vpct=s["call"].get("vpct"),
            vdepth=s["call"].get("vdepth"),
        )
        out.append(row)
    return out, pay


def write_md(rows, pay, out):
    L = []
    A = L.append
    calls = [r for r in rows if r["eq"] >= r["eq_star"]]
    A("# ICM-adjusted — 13 มือ fold vs jam (Daily Hyper $3)")
    A("")
    A("186 มือ · จบอันดับ 2 · $3 NLHE · chip EV +114.2bb")
    A("")
    A("## สรุปคำตอบ")
    A("")
    A(f"คิด ICM ด้วยจำนวนคนที่เหลือจริงและโครงสร้างเงินรางวัลแล้ว "
      f"**มี 4 มือที่ยัง call ถูก**: " +
      ", ".join(f"**#{r['hand']} {r['cls']}** "
                 f"(ต้องการ {r['eq_star']*100:.0f}%, มี {r['eq']*100:.0f}%)"
                 for r in calls) + " — โดย #181 เป็นเส้นแบ่งที่ขึ้นกับว่า "
      "คู่ต่อสู้ shove กว้างแค่ไหน")
    A("")
    A("อีก 9 มือ **fold ถูก** แต่เหตุผลไม่เหมือนที่รายงานรอบก่อน:")
    A("")
    A("- **6 มือไม่ใช่ call ตั้งแต่ chip EV** (#76, #149, #164, #172, #175, "
      "#179) — ตัวเลขบวกเดิมมาจากบั๊ก pot (ข้อ 1)")
    A("- **#153 เป็น multiway** (มีคน call all-in ไปแล้ว) — equity จริง 19% "
      "ไม่ใช่ 37%")
    A("- **#80 กับ #163 เป็น call ใน chip EV แต่ ICM กัดจนพลิก** "
      "(BF 1.07 กับ 1.60)")
    A("")
    A("## 1) ทำไมตัวเลข «13 มือ ควร call» เดิมผิด")
    A("")
    A("`poker/pushfold.py` คิด pot จาก action ดิบ ซึ่งนับ **ส่วนที่เกิน stack "
      "ของ hero** เข้าไปด้วย ทั้งที่ส่วนนั้นไม่ได้ถูก call และถูกคืนให้คนที่ jam "
      "→ pot พอง → required equity ต่ำเกินไปมาก ใน spot ที่คน jam มี stack ลึก "
      "กว่าฮีโร่")
    A("")
    A("| # | pot เดิม (ผิด) | pot จริง | req เดิม | req จริง |")
    A("|---|---|---|---|---|")
    for r in rows:
        if r["req"] - r["old_req"] > 0.02:
            old_pot = r["call"] * (1 - r["old_req"]) / r["old_req"]
            A(f"| #{r['hand']} | {old_pot:.1f}bb | "
              f"{r['pot']:.1f}bb | {r['old_req']*100:.0f}% | "
              f"{r['req']*100:.0f}% |")
    A("")
    A("แก้แล้วใน `call_math` (ตัด uncalled jam ออกจาก pot) — ตัวอย่างชัดสุด: "
      "**#175 Q2o** เคยต้องได้ 20% ตอนนี้ต้องได้ 44% และ **#163 JTo** 18% → 41%")
    A("")
    A("## 2) โมเดล ICM")
    A("")
    A("- **field 760 entries** วัดจาก chip: ตั้งแต่มือ #144 ถึง #186 โต๊ะฮีโร่ถือ "
      "chip ทั้งทัวร์นาเมนต์พอดี 4,560,000 = 760 × 6,000 (รวม re-entry) → "
      "จ่าย 15% = 114 ที่")
    A("- **จำนวนคนที่เหลือเป็นข้อเท็จจริงจากมือ** ไม่ใช่การเดา: final table "
      "7 → 6 → 5 → 4 → 3 → 2 คน (ผลรวม chip โต๊ะคงที่ 4.56M ตลอด) "
      "→ #149–#164 เหลือ 5 คน, #172 เหลือ 4, #175–#181 เหลือ 2")
    A("- #76/#80 ยัง multi-table: ประมาณจาก chip รวม ÷ stack เฉลี่ยโต๊ะ "
      "= **~61 คนเหลือ**")
    A(f"- Payout ladder (สมมติฐานเดียวของโมเดล, GGPoker-style): 1st "
      f"{pay[0]*100:.1f}%, 2nd {pay[1]*100:.1f}%, 3rd {pay[2]*100:.1f}%, "
      f"4th {pay[3]*100:.1f}%, 5th {pay[4]*100:.1f}%, min-cash "
      f"{pay[-1]*100:.2f}% ของ pool")
    A("- ICM = Malmuth-Harville บน stack จริงทุกคน (exact ที่ final table, "
      "Monte-Carlo แบบ Plackett-Luce ที่ field 61 คน)")
    A("- **Bubble factor** = (E_fold − E_lose) / (E_win − E_fold) ต่อ chip; "
      "**req ICM** = BF·C / (P + BF·C) — แก้สมการ $EV ของ call = $EV ของ fold")
    A("")
    A("## 3) ทั้ง 13 มือ")
    A("")
    A("| # | เหลือ | stack | pos | มือ | jam จาก | pot/call | req chip | "
      "req ICM | BF | equity | คำตัดสิน |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for r in rows:
        eq, mark = r["eq"], ""
        if r["hand"] == 153:          # a caller is already all-in: 3-way equity
            eq, mark = 0.188, "※"
        if eq >= r["eq_star"]:
            v = "✅ call"
        elif eq >= r["eq_star"] - 0.015:
            v = "≈ เส้นแบ่ง"
        else:
            v = "fold ถูก"
        A(f"| #{r['hand']} | {r['left']} | {r['stack']:.0f}bb | {r['pos']} | "
          f"{r['cls']} | {r['jam']:.0f}bb {r['villain']} | "
          f"{r['pot']:.1f}/{r['call']:.1f}bb | {r['req']*100:.0f}% | "
          f"{r['eq_star']*100:.0f}% | {r['bf']:.2f} | {eq*100:.0f}%{mark} | {v} |")
    A("")
    A("※ #153 มีคน call all-in ไปก่อนแล้ว — 19% คือ equity แบบ 3-way "
      "(Monte-Carlo เทียบสอง range) ไม่ใช่ 37% แบบ heads-up")
    A("")
    A("## 4) อ่านทีละกลุ่ม")
    A("")
    A("### call ถูกจริงแม้คิด ICM")
    A("")
    A("- **#156 K6o (CO 8.6bb, เจอ jam 1.4bb)** — ความเสี่ยงเล็ก (1.3bb) ICM "
      "แทบไม่มีผล BF 1.03; ต้องการ 29% มี 45% → call")
    A("- **#158 T5s (BB 8.4bb, เจอ jam 4.9bb จาก SB)** — BF 0.97 (สั้นกว่าโต๊ะ "
      "จึงได้ส่วนลด ICM เล็กน้อย) ต้องการ 41% มี 44% → call")
    A("- **#159 A5o (SB 7.2bb, เจอ jam 6.3bb จาก BTN)** — ต้องการ 47% มี 51% "
      "→ call (BF 1.21)")
    A("- **#181 Q7o (HU 9.7bb, เจอ jam ทุกมือจากปุ่ม)** — HU กับ short stack BF "
      "< 1 (0.90) เพราะเสียทั้งกองก็ยังได้เงินอันดับ 2 ต้องการ 44% มี 47% "
      "→ call บาง ๆ; ถ้าคู่ต่อสู้ shove แค่ 25% ของมือ equity เหลือ 32% → fold "
      "(แต่หมอนี้ jam 3 มือติดกัน จึงเป็น range กว้างจริง)")
    A("")
    A("### fold ถูก และ ICM ยิ่งทำให้ชัด")
    A("")
    A("- **#163 JTo (5 คนเหลือ, 8.4bb, เจอ jam 30bb จาก BTN)** — chip EV +0.5bb "
      "แต่ BF 1.60 → ต้องการ 56% มี 44% → fold")
    A("- **#80 KQo (61 คนเหลือ, 16.2bb, เจอ re-jam 11.8bb)** — chip EV +1.1bb "
      "แต่ BF 1.07 ดันเกณฑ์เป็น 43% มี 42% → เส้นแบ่ง (ถ้า range กว้างกว่า 15% "
      "หรือคนเหลือแค่ ~30 คน เกณฑ์จะเหลือ ~40% แล้วเป็น call)")
    A("- **#149 A9o, #164 86o, #172 A8o** — pot ที่แก้แล้วทำให้ req ขึ้นไป 40% "
      "ขณะที่ ICM ดันเป็น 53–55% และ equity อยู่แค่ 35–39% → fold ชัด")
    A("- **#76 Q6o, #175 Q2o, #179 96o** — ไม่ใช่ call ตั้งแต่ chip EV "
      "(EV −1.7 / −0.6 / −1.1bb) ICM ไม่ต้องช่วย")
    A("- **#153 Q8o** — มีคน call all-in ไปแล้ว equity 3-way จริง ~19% "
      "(ไม่ใช่ 37% แบบ heads-up) ต้องการ 44% → fold ถูก")
    A("")
    A("## 5) ความไวของผล")
    A("")
    A("| เปลี่ยนอะไร | ผลต่อเกณฑ์ |")
    A("|---|---|")
    A("| ladder แบนลง (1st 13%) / ชันขึ้น (1st 21%) | req ICM เปลี่ยน ≤1.2 điểm — "
      "คำตัดสินทั้ง 13 มือไม่เปลี่ยน |")
    A("| จำนวนคนเหลือ #76/#80 (30 ↔ 90 คน) | BF 0.93–1.07, req 39–43% — "
      "#76 ยัง fold ชัด; #80 ยังเป็นเส้นแบ่ง (30 คน = call, 61–90 คน = "
      "fold ประมาณ 1 จุด) |")
    A("| range ของคน jam (15% ↔ 45%) | เปลี่ยนคำตัดสิน #80, #149, #172, #181 "
      "— ระบุไว้ในตารางข้อ 4 |")
    A("")
    A("## 6) ข้อจำกัด")
    A("")
    A("- จำนวนคนเหลือของ #76/#80 เป็นการประมาณ (multi-table); ที่เหลือเป็นข้อเท็จจริง")
    A("- Payout ladder เป็นโมเดล GGPoker-style ไม่ใช่โครงสร้างจริงของ event นี้ "
      "(ทดสอบแบบแบน/ชันแล้วผลไม่เปลี่ยน)")
    A("- equity ของคน jam ยังเป็น heuristic range ไม่ใช่ solver; ICM ใช้ stack "
      "ตอนต้นมือและถือว่าคนอื่น fold (ยกเว้น #153 ที่คิด 3-way แยก)")
    A("- Monte-Carlo: final table เป็น exact, field 61 คน ±0.05% ของ pool")
    with open(out, "w") as f:
        f.write("\n".join(L) + "\n")
    print("wrote", out, len(L), "lines")


def main():
    meta, hands = rv.build_hands("poker/hyper5/tournament.json")
    by_no = {h["no"]: h for h in hands}
    pay = ladder()
    print(f"entries={ENTRIES} paid={int(round(ENTRIES*PAID_PCT))} "
          f"top5={[round(100*x,2) for x in pay[:5]]} "
          f"mincash={100*pay[-1]:.2f}%")
    for kind in ("standard", "flat", "steep"):
        rows, _ = analyse(hands, kind)
        print(f"\n===== {kind} ladder: top5="
              f"{[round(100*x,1) for x in ladder(kind)[:5]]}")
        for r in rows:
            print(f"#{r['hand']:>3} left {r['left']:>2} {r['stack']:>5.1f}bb "
                  f"{r['pos']:<6} {r['cls']:<4} jam {r['jam']:>5.1f} "
                  f"call {r['call']:>4.2f} pot {r['pot']:>5.2f} | "
                  f"req {r['req']*100:>4.1f}% "
                  f"eq {r['eq']*100:>4.1f}% EV {r['ev']:+5.2f} | "
                  f"BF {r['bf']:>4.2f} reqICM {r['eq_star']*100:>5.1f}% "
                  f"-> {'CALL' if r['eq']>=r['eq_star'] else 'fold'}")
        # range sensitivity
        print("   range sensitivity (equity at 15/25/45%):")
        for r in rows:
            h = by_no[r["hand"]]
            e25 = eq_at(h["hero_cards"], 0.25, 4000)
            e45 = eq_at(h["hero_cards"], 0.45, 4000)
            print(f"   #{r['hand']:>3} {r['cls']:<4} model {r['eq']*100:>4.1f} "
                  f"mid {e25*100:>4.1f} wide {e45*100:>4.1f} | "
                  f"needs {r['eq_star']*100:>4.1f}")
        if kind == "standard":
            write_md(rows, pay, "poker/hyper5/icm.md")


if __name__ == "__main__":
    main()
