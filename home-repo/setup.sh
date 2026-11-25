#!/usr/bin/env bash
# ตั้งค่า Home Repo: วางไฟล์ชุดนี้ในโฟลเดอร์ home repo แล้วรัน
#   bash setup.sh            # ใช้ $HOME/work
#   bash setup.sh ~/repos    # หรือระบุ path เอง
set -euo pipefail

TARGET="${1:-$HOME/work}"
[ -d "$TARGET" ] || { echo "ไม่พบโฟลเดอร์: $TARGET" >&2; exit 1; }
cd "$TARGET"

for f in AGENTS.md .gitignore; do
  [ -f "$f" ] || { echo "ไม่พบ $f ใน $TARGET — ก๊อปไฟล์ชุดนี้มาให้ครบก่อน" >&2; exit 1; }
done

[ -d .git ] || { git init -q; echo "✓ git init: $TARGET"; }

if [ -L CLAUDE.md ]; then
  echo "✓ CLAUDE.md -> $(readlink CLAUDE.md)"
elif [ -e CLAUDE.md ]; then
  echo "! CLAUDE.md เป็นไฟล์จริง (ไม่ใช่ symlink) — ไม่แตะ ให้ย้าย/ลบเอง"
else
  ln -s AGENTS.md CLAUDE.md
  echo "✓ ln -s AGENTS.md CLAUDE.md"
fi

# ติดตั้ง Stop hook (รายงานไฟล์ค้างอย่างเดียว ไม่ลบ) เข้า ~/.claude/settings.json
TPL="$TARGET/templates/claude-settings.json"
DST="$HOME/.claude/settings.json"
if [ ! -f "$TPL" ]; then
  echo "! ไม่พบ $TPL — ข้ามการติดตั้ง Stop hook"
else
  mkdir -p "$HOME/.claude"
  if [ ! -f "$DST" ]; then
    cp "$TPL" "$DST"
    echo "✓ ติดตั้ง Stop hook: $DST"
  elif grep -q 'clean-check' "$DST"; then
    echo "✓ Stop hook มีอยู่แล้ว: $DST"
  elif command -v jq >/dev/null 2>&1; then
    cp "$DST" "$DST.bak.$(date +%s)"
    if jq -s '.[0] as $cur | .[1] as $new
              | $cur * {hooks: (($cur.hooks // {}) | .Stop = ((.Stop // []) + $new.hooks.Stop))}' \
         "$DST" "$TPL" >"$DST.new" && mv "$DST.new" "$DST"; then
      echo "✓ เพิ่ม Stop hook เข้า $DST (สำรองไฟล์เดิมไว้ที่ .bak.*)"
    else
      rm -f "$DST.new"
      echo "! merge ไม่สำเร็จ — รวมมือจาก $TPL เอง"
    fi
  else
    echo "! มี $DST อยู่แล้วและไม่มี jq — merge เองจาก $TPL:"
    cat "$TPL"
  fi
fi

mkdir -p .agents/skills wiki
git add -A
echo
git status --short
echo
echo "ขั้นต่อไป: git commit -m 'init home repo'"
