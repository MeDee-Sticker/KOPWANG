#!/usr/bin/env bash
# รายงานไฟล์ที่อาจค้าง/ไม่ได้ใช้หลังจบงาน — โหมดรายงานเท่านั้น ไม่ลบไฟล์ใด ๆ
#   bash clean-check.sh              # ตรวจโฟลเดอร์ปัจจุบัน
#   bash clean-check.sh ~/work/Poker # ตรวจโฟลเดอร์ที่ระบุ
#   (โหมด hook) Claude Code Stop hook ส่ง JSON ทาง stdin → script ใช้ .cwd ให้เอง
# ตัวแปร: CLEAN_LIMIT=15 (จำนวนบรรทัดสูงสุดต่อหมวด)
set -uo pipefail

case "${1:-}" in
  -h|--help) sed -n '2,7p' "$0"; exit 0 ;;
esac

LIMIT="${CLEAN_LIMIT:-15}"
input=""
if [ ! -t 0 ]; then input="$(cat 2>/dev/null || true)"; fi

cwd=""
if [ -n "$input" ]; then
  if command -v jq >/dev/null 2>&1; then
    cwd="$(printf '%s' "$input" | jq -r '.cwd // empty' 2>/dev/null || true)"
  else
    cwd="$(printf '%s\n' "$input" | sed -n 's/.*"cwd"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -1)"
  fi
fi

target="${1:-${cwd:-$PWD}}"
[ -d "$target" ] || { echo "clean-check: ไม่พบโฟลเดอร์ $target"; exit 0; }
cd "$target" || exit 0

# แสดงรายการไม่เกิน LIMIT บรรทัด: $1 = ข้อความทั้งหมด (บรรทัดละไฟล์)
show_list() {
  local total
  total=$(printf '%s\n' "$1" | grep -c . || true)
  printf '%s\n' "$1" | grep . | head -n "$LIMIT" | sed 's/^/   /'
  [ "$total" -le "$LIMIT" ] || echo "   … อีก $((total - LIMIT)) รายการ (CLEAN_LIMIT=$total เพื่อดูทั้งหมด)"
}

echo "🧹 clean-check: $(pwd)  (โหมดรายงาน — ไม่ลบไฟล์)"

untracked=""
if git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  untracked="$(git status --porcelain --untracked-files=all 2>/dev/null | sed -n 's/^?? //p')"
else
  echo "ℹ ไม่ใช่ git repo — ตรวจเฉพาะขยะที่รู้จัก"
fi

junk="$( { find . -maxdepth 4 \
      \( -name .git -o -name node_modules -o -name .next -o -name dist -o -name build -o -name .venv \) -prune -o \
      -type f \( -name '*.clone-tmp' -o -name '*.orig' -o -name '*.rej' -o -name '*.bak' -o -name '*~' \
                 -o -name '.DS_Store' -o -name 'Thumbs.db' -o -name '*.swp' -o -name '*.tmp' \) -print 2>/dev/null
    find . -maxdepth 4 -type d -name '*.clone-tmp' -print 2>/dev/null
  } | sed 's|^\./||' | sort -u)"

n_untracked=$(printf '%s\n' "$untracked" | grep -c . || true)
n_junk=$(printf '%s\n' "$junk" | grep -c . || true)

echo
echo "— ไฟล์ untracked (ยังไม่ถูก ignore) : $n_untracked —"
[ "$n_untracked" -eq 0 ] || show_list "$untracked"

echo
echo "— ขยะที่รู้จัก (*.orig, *.rej, *.clone-tmp, .DS_Store …) : $n_junk —"
[ "$n_junk" -eq 0 ] || show_list "$junk"

echo
if [ "$n_untracked" -eq 0 ] && [ "$n_junk" -eq 0 ]; then
  echo "✓ ไม่มีไฟล์ค้าง"
else
  echo "สรุป: มี $n_untracked ไฟล์ untracked + $n_junk ขยะ — ตรวจแล้วลบเองถ้าไม่ใช้ (script นี้ไม่ลบอะไร)"
fi
exit 0
