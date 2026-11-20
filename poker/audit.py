"""Push/fold audit markdown writer that works for any tournament export.

Usage: python3 -m poker.audit [tournament.json] [out.md]
Renders only computed numbers (no per-hand prose), so it is safe to re-use
across tournaments.
"""
import sys

import poker.pushfold as pfm
import poker.review as rv


def pct(a, b):
    return f"{100*a/b:.0f}%" if b else "–"


def write(rows, meta, out):
    allins = [r for r in rows if r["kind"] == "allin"]
    missed = [r for r in rows if r["kind"] == "fold" and r["spot"] == "open"
              and r["depth"] <= 15.5]
    calls = [r for r in rows if "call" in r]
    ante_pct = rows[0]["ante"] / rows[0]["bb"] * 100 if rows else 0

    L = []
    A = L.append
    A(f"# Push/fold audit — {meta['title']}")
    A("")
    A(f"{meta['handCount']} มือ · L{meta['levelFrom']}–L{meta['levelTo']} · "
      f"ผล {meta['netBb']} bb · {meta.get('buyinLabel','')}")
    A("")
    A(f"ตรวจทุก spot preflop ที่ hero ตัดสินใจด้วย stack ≤15bb หรือ all-in "
      f"เทียบกับ Nash push/fold chart (ante {ante_pct:.0f}% ของ BB, chip EV) "
      "แล้วประเมิน spot ที่ชาร์ตไม่ครอบคลุมด้วย chip-EV model")
    A("")

    open_allins = [r for r in allins if r["spot"] == "open"]
    wide = []
    for s in open_allins:
        try:
            dep, pc, member = pfm.chart_verdict(s)
        except Exception:
            continue
        if not member:
            wide.append((s, dep, pc))
    call_allins = [r for r in allins if r["spot"] == "vs_shove"]
    call_ok = [r for r in call_allins if r["call"]["eq"] >= r["call"]["req"]]
    missed_ok = []
    for r in missed:
        try:
            dep, pc, member = pfm.chart_verdict(r)
        except Exception:
            continue
        if member:
            missed_ok.append((r, dep, pc))
    bad_calls = sorted([r for r in calls
                        if r["kind"] == "allin" and r["call"]["ev"] < -0.5],
                       key=lambda r: r["call"]["ev"])
    # a spot where someone already called the jam all-in is multiway: the
    # model's heads-up equity is far too high there, so it is not counted
    missed_calls = sorted([r for r in calls
                           if r["kind"] == "fold" and r["depth"] <= 20
                           and r["call"]["ev"] > 0.5
                           and r.get("n_calls", 0) == 0],
                          key=lambda r: -r["call"]["ev"])

    A("## สรุป")
    A("")
    A(f"- all-in ทั้งหมด **{len(allins)}** มือ: open-shove {len(open_allins)} "
      f"(อยู่นอกชาร์ต {len(wide)}), call vs jam {len(call_allins)} "
      f"(ถูก {len(call_ok)})")
    A(f"- open-shove ที่ **กว้างเกินชาร์ต**: "
      + (", ".join(f"#{s['hand']} {pfm.fmt_hand(s)} {s['depth']:.1f}bb "
                   f"{s['chart_pos']}" for s, _, _ in wide) if wide else "ไม่มี"))
    A(f"- fold ที่ชาร์ตบอกว่า shove ได้ (stack ≤15bb): {len(missed_ok)} มือ"
      + (" — " + ", ".join(f"#{r['hand']} {pfm.fmt_hand(r)} {r['depth']:.1f}bb "
                           f"{r['chart_pos']} (ชาร์ต {pc:.0f}%)"
                           for r, _, pc in missed_ok) if missed_ok else ""))
    A(f"- call vs jam ที่เสีย EV เกิน 0.5bb: {len(bad_calls)} มือ"
      + (" — " + ", ".join(f"#{r['hand']} {pfm.fmt_hand(r)} "
                           f"{r['call']['ev']:+.1f}bb" for r in bad_calls[:6])
         if bad_calls else " — ไม่มี"))
    A(f"- fold vs jam ที่ควร call (≤20bb, +0.5bb ขึ้นไป, heads-up): "
      f"{len(missed_calls)} มือ"
      + (" — " + ", ".join(f"#{r['hand']} {pfm.fmt_hand(r)} {r['depth']:.1f}bb "
                           f"{r['call']['ev']:+.1f}bb" for r in missed_calls[:8])
         if missed_calls else " — ไม่มี"))
    A("")
    A("- spot ที่มีคน call all-in ไปก่อนแล้ว (multiway) ไม่ถูกนับในข้อบนเพราะ "
      "แบบจำลองประเมิน equity แบบ heads-up; ดู `poker/hyper5/icm.md`")
    A("")

    A("## 1) มือ all-in ทั้งหมด")
    A("")
    A("| # | Lvl | stack | ตำแหน่ง | มือ | spot | อ้างอิงชาร์ต | equity | EV | คำตัดสิน |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for s in allins:
        dep, pc, member = pfm.chart_verdict(s) if s["spot"] == "open" else (0, 0, True)
        if s["spot"] == "open":
            ref = f"{dep}bb {s['chart_pos']} = {pc:.1f}% ({'อยู่' if member else 'ไม่อยู่'})"
            eqs = f"{s['m']['eq']*100:.0f}%"
            evs = f"{s['m']['ev']:+.2f}bb"
            verd = "✅ ในชาร์ต" if member else "⚠️ กว้างเกิน"
        elif s["spot"] == "vs_shove":
            c = s["call"]
            ref = f"jam {c['vdepth']:.1f}bb {c['vcp']}" + (f" = {c['vpct']:.0f}%" if c["vpct"] else "")
            eqs = f"{c['eq']*100:.0f}% (ต้อง {c['req']*100:.0f}%)"
            evs = f"{c['ev']:+.2f}bb"
            verd = "✅ call ถูก" if c["eq"] >= c["req"] else "⚠️ ควร fold"
        else:
            ref = "ไม่ใช่ spot ชาร์ต"
            eqs = f"{s['m']['eq']*100:.0f}%"
            evs = f"{s['m']['ev']:+.2f}bb"
            verd = "✅ +EV" if s["m"]["ev"] >= 0.4 else ("≈ กลาง" if s["m"]["ev"] >= -0.4 else "⚠️ -EV")
        A(f"| #{s['hand']} | L{s['level']} | {s['depth']:.1f}bb | {s['pos']} | "
          f"{pfm.fmt_hand(s)} | {s['spot'].replace('_','-')} | {ref} | {eqs} | {evs} | {verd} |")
    A("")

    A("## 2) fold ที่ชาร์ตบอกว่า shove ได้ (stack ≤15bb)")
    A("")
    if missed_ok:
        A("| # | Lvl | stack | ตำแหน่ง | มือ | ชาร์ต |")
        A("|---|---|---|---|---|---|")
        for r, dep, pc in missed_ok:
            A(f"| #{r['hand']} | L{r['level']} | {r['depth']:.1f}bb | {r['pos']} | "
              f"{pfm.fmt_hand(r)} | {dep}bb {r['chart_pos']} = {pc:.1f}% |")
    else:
        A("ไม่มี — ทุก fold ที่ stack ≤15bb สอดคล้องกับชาร์ต")
    A("")

    A("## 3) call vs jam (ทุก spot ที่มีแบบจำลอง)")
    A("")
    A("| # | Lvl | stack | ตำแหน่ง | มือ | jam จาก | ต้อง call | equity | EV | คำตัดสิน |")
    A("|---|---|---|---|---|---|---|---|---|---|")
    for r in sorted(calls, key=lambda x: x["hand"]):
        c = r["call"]
        verd = "✅ call ถูก" if c["eq"] >= c["req"] else "⚠️ ควร fold"
        if r["kind"] == "fold":
            verd = "✅ fold ถูก" if c["eq"] < c["req"] else "❌ fold ผิด (ควร call)"
        A(f"| #{r['hand']} | L{r['level']} | {r['depth']:.1f}bb | {r['pos']} | "
          f"{pfm.fmt_hand(r)} | {c['vdepth']:.1f}bb {c['vcp']} | {c['req']*100:.0f}% | "
          f"{c['eq']*100:.0f}% | {c['ev']:+.2f}bb | {verd} |")
    A("")

    A("## ข้อจำกัด")
    A("")
    A("- chart = chip EV ล้วน ไม่มี ICM → ช่วงใกล้เงินควรแคบกว่าที่ชาร์ตบอก")
    A("- spot re-shove / 4-bet / iso ใช้สมมติฐาน calling range + fold equity ที่ตั้งไว้ใน "
      "`poker/pushfold.py` ไม่ใช่ solver")
    A("- equity เป็น Monte-Carlo (±~1%)")

    open(out, "w").write("\n".join(L) + "\n")
    print("wrote", out, len(L), "lines")


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "poker/tournament.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "poker/pushfold_audit.md"
    meta, hands = rv.build_hands(src)
    rows, _ = pfm.analyse(hands)
    write(rows, meta, out)
