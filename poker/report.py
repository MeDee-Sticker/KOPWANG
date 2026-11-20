"""Generates poker/report.md: stats, per-hand log, per-decision pot odds/equity/EV."""
import json
from collections import Counter, defaultdict

import poker.equity as eqm
import poker.review as rv


def pf_stats(h):
    pf = next((s for s in h["streets"] if s["street"] == "Preflop"), [])
    acts = pf["actions"] if isinstance(pf, dict) else []
    hero_acts = [a for a in acts if a["player"] == "Hero"]
    raises_before = 0
    faced = False
    raised = False
    called = False
    size = None
    for a in acts:
        if a["action"] in ("posts the ante", "posts small blind", "posts big blind", "Dealt Cards"):
            continue
        if a["player"] != "Hero":
            if a["action"] in ("raises", "bets"):
                raises_before += 1
            continue
        if a["action"] == "raises":
            if not raised and raises_before == 0:
                size = a["to"] / h["bb"]
            raised = True
        elif a["action"] == "calls":
            called = True
        elif a["action"] == "folds":
            pass
        if raises_before:
            faced = True
    return {
        "vpip": called or raised,
        "pfr": raised,
        "faced_raise": faced,
        "threebet": raised and raises_before == 1,
        "fold_to_raise": faced and any(a["action"] == "folds" for a in hero_acts),
        "limped": called and raises_before == 0,
        "shoved": raised and any(a.get("allin") for a in hero_acts),
        "open_size": size,
    }


def main():
    d, hands = rv.build_hands()
    spots, _ = rv.analyze(hands)
    n = len(hands)
    tot = Counter()
    open_sizes = []
    by_pos = defaultdict(lambda: Counter())
    for h in hands:
        st = pf_stats(h)
        for k in ("vpip", "pfr", "faced_raise", "threebet", "fold_to_raise", "limped", "shoved"):
            if st[k]:
                tot[k] += 1
        p = by_pos[h["hero_pos"]]
        p["hands"] += 1
        p["vpip"] += bool(st["vpip"])
        p["pfr"] += bool(st["pfr"])
        p["net_bb"] += h["net_bb"]
        if st["open_size"]:
            open_sizes.append(st["open_size"])
        if h["hero_pos"] in ("CO", "BTN", "SB") and st["vpip"] and not st["faced_raise"]:
            tot["steal"] += 1
        if h["hero_pos"] in ("CO", "BTN", "SB") and not st["faced_raise"]:
            tot["steal_spot"] += 1

    # cbet / fold-to-cbet / wtsd
    for h in hands:
        pf = next((s for s in h["streets"] if s["street"] == "Preflop"), None)
        fl = next((s for s in h["streets"] if s["street"] == "Flop"), None)
        if not fl:
            continue
        hero_open = pf_stats(h)["pfr"]
        hero_in_flop = any(a["player"] == "Hero" for a in fl["actions"])
        if not hero_in_flop:
            continue
        tot["postflop_hands"] += 1
        if hero_open:
            tot["cbet_spot"] += 1
            if any(a["player"] == "Hero" and a["action"] in ("bets", "raises") for a in fl["actions"]):
                tot["cbet"] += 1
        else:
            bet_before_hero = False
            for a in fl["actions"]:
                if a["player"] == "Hero":
                    break
                if a["action"] in ("bets", "raises"):
                    bet_before_hero = True
            if bet_before_hero:
                tot["faced_cbet"] += 1
                if any(a["player"] == "Hero" and a["action"] == "folds" for a in fl["actions"]):
                    tot["folded_cbet"] += 1
        if "Hero" in h["showdown"]:
            tot["wtsd"] += 1
            if h["collected"].get("Hero", 0) > 0:
                tot["won_sd"] += 1

    lines = []
    A = lines.append
    A(f"# {d['title']} | รีวิวการเล่น (GGPoker)")
    A("")
    A(f"- มือทั้งหมด **{n}** | level {d['levelFrom']}–{d['levelTo']} | "
      f"ผลลัพธ์ **{d['netBb']} bb** | เวลา {d['durationMinutes']} นาที | {d.get('buyinLabel','')}")
    start = hands[0]["seats"][hands[0]["hero_seat"]]["stack"]
    A(f"- ผล chips สุทธิ {sum(h['net_chips'] for h in hands):,} (เริ่ม {start:,} → จบด้วยการตกรอบ)")
    A("")
    A("## 1) สถิติเซสชัน")
    A("")
    A("| stat | value | MTT baseline (อ้างอิง) |")
    A("|---|---|---|")
    A(f"| VPIP | {100*tot['vpip']/n:.1f}% | 22–28% |")
    A(f"| PFR | {100*tot['pfr']/n:.1f}% | 18–23% |")
    A(f"| VPIP/PFR gap | {100*(tot['vpip']-tot['pfr'])/n:.1f}pp | <5pp |")
    A(f"| 3-bet | {100*tot['threebet']/max(1,tot['faced_raise']):.1f}% ({tot['threebet']}) | 8–11% |")
    A(f"| Fold vs raise (preflop) | {100*tot['fold_to_raise']/max(1,tot['faced_raise']):.1f}% ({tot['fold_to_raise']}/{tot['faced_raise']}) | 55–65% |")
    A(f"| Steal (CO/BTN/SB, unopened) | {100*tot['steal']/max(1,tot['steal_spot']):.1f}% ({tot['steal']}/{tot['steal_spot']}) | 35–50% |")
    A(f"| Limp | {tot['limped']} | ~0 |")
    A(f"| Flop c-bet | {100*tot['cbet']/max(1,tot['cbet_spot']):.1f}% ({tot['cbet']}/{tot['cbet_spot']}) | 50–65% |")
    A(f"| Fold to flop c-bet | {100*tot['folded_cbet']/max(1,tot['faced_cbet']):.1f}% ({tot['folded_cbet']}/{tot['faced_cbet']}) | 40–50% |")
    A(f"| WTSD | {100*tot['wtsd']/n:.1f}% ({tot['wtsd']}) | 8–12% (MTT) |")
    A(f"| Hands ที่เห็น flop | {tot['postflop_hands']} | — |")
    A(f"| Won at showdown | {100*tot['won_sd']/max(1,tot['wtsd']):.1f}% ({tot['won_sd']}/{tot['wtsd']}) | ~52% |")
    A(f"| Preflop all-in | {tot['shoved']} | — |")
    if open_sizes:
        open_sizes.sort()
        A(f"| Open raise size | median {open_sizes[len(open_sizes)//2]:.1f}bb (n={len(open_sizes)}) | 2.0–2.5bb |")
    A("")
    A("## 2) ผลตามตำแหน่ง")
    A("")
    A("| pos | hands | VPIP | PFR | net bb |")
    A("|---|---|---|---|---|")
    for pos in ["UTG", "UTG+1", "LJ", "HJ", "CO", "BTN", "SB", "BB", "?"]:
        p = by_pos.get(pos)
        if not p or not p["hands"]:
            continue
        A(f"| {pos} | {p['hands']} | {100*p['vpip']/p['hands']:.0f}% | "
          f"{100*p['pfr']/p['hands']:.0f}% | {p['net_bb']:+.1f} |")
    A("")
    A("## 3) Decision log — pot odds / equity / EV ทุกจุดที่ Hero ตัดสินใจ")
    A("")
    A("`eq` = equity จาก Monte-Carlo 4,000 รอบ เทียบ range คู่ต่อสู้ที่ประเมินจาก action; "
      "`odds` = pot odds ที่ต้องการ; `EVc` = EV ของการ call (bb, สมมติไม่มีการเดิมพันเพิ่มในสตรีทถัดไป).")
    A("")
    A("| # | lvl | stack | pos | cards | street | board | pot | to call | odds | eq | EVc | action |")
    A("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in spots:
        odds = f"{s['pot_odds']*100:.0f}%" if s.get("pot_odds") else "—"
        ev = f"{s['ev_call_bb']:+.2f}" if s.get("ev_call_bb") is not None else "—"
        A(f"| {s['hand']} | {s['level']} | {s['stack_bb']:.0f}bb | {s['pos']} | {s['cards']} | "
          f"{s['street']} | {s['board'] or '—'} | {s['pot_before']:,.0f} | {s['to_call']:,.0f} | "
          f"{odds} | {s['eq']*100:.0f}% | {ev} | {s['action']} |")
    A("")
    A("## 4) ทุกมือ — สรุปผล")
    A("")
    A("| # | lvl | stack | pos | cards | ผล (bb) |")
    A("|---|---|---|---|---|---|")
    for h in hands:
        A(f"| {h['no']} | {h['level']} | {h['stack_bb']:.0f}bb | {h['hero_pos']} | "
          f"{' '.join(h['hero_cards'])} | {h['net_bb']:+.2f} |")
    A("")
    big = sorted(hands, key=lambda h: -abs(h["net_chips"]))[:6]
    A("## 5) หกมือที่ส่งผลต่อผลลัพธ์มากที่สุด (hand history เต็ม)")
    A("")
    for h in big:
        A(f"### มือ #{h['no']} — {h['hero_pos']}, {' '.join(h['hero_cards'])}, "
          f"ผล {h['net_bb']:+.2f}bb")
        A("```")
        A(h["raw"].strip() if "raw" in h else "")
        A("```")
        A("")
    open("poker/report.md", "w").write("\n".join(lines))
    print("\n".join(lines[:26]))
    print("\nwritten poker/report.md lines:", len(lines))


if __name__ == "__main__":
    main()
