#!/usr/bin/env bash
# ตั้งเครื่องใหม่: สร้าง/clone repo ลูกทุกตัวที่ระบุใน AGENTS.md
#   bash clone-repos.sh             # clone เฉพาะที่มี remote, ข้ามที่ไม่มี
#   bash clone-repos.sh --init      # repo ที่ไม่มี remote → สร้างโฟลเดอร์ + git init ให้
#   bash clone-repos.sh --dry-run   # ดูว่าจะทำอะไร ไม่ลงมือ
#   bash clone-repos.sh ~/repos     # ระบุปลายทางเอง
# repo ที่ต้องใช้ branch อื่น (ไม่ใช่ default): เติม — branch `<ชื่อ>` หลัง clone จาก ใน AGENTS.md
#   clone จาก `https://…` — branch `freebuff/xxxx` → git clone --branch freebuff/xxxx
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INDEX="$SCRIPT_DIR/AGENTS.md"
DRY=0
INIT=0
TARGET=""
for arg in "$@"; do
  case "$arg" in
    -n|--dry-run) DRY=1 ;;
    -i|--init) INIT=1 ;;
    -*) echo "ไม่รู้จัก option: $arg" >&2; exit 1 ;;
    *) TARGET="$arg" ;;
  esac
done
TARGET="${TARGET:-$SCRIPT_DIR}"

[ -f "$INDEX" ] || { echo "ไม่พบ AGENTS.md ข้าง ๆ script: $INDEX" >&2; exit 1; }
mkdir -p "$TARGET"

re_remote='^- `([^`]+)`.*clone จาก `([^`]+)`'
re_branch='branch `([^`]+)`'
re_any='^- `([^`]+)`.*clone จาก'
ready=0
skipped=0
failed=0

handle() {
  local path="$1" remote="${2:-}" branch="${3:-}" dest="$TARGET/$1"
  if [ -d "$dest/.git" ]; then
    echo "• อยู่แล้ว: $path"
    ready=$((ready + 1))
  elif [ -z "$remote" ] && [ "$INIT" != 1 ]; then
    echo "– ข้าม: $path (ยังไม่มี remote — ใช้ --init เพื่อสร้างเปล่า)"
    skipped=$((skipped + 1))
  elif [ "$DRY" = 1 ]; then
    if [ -z "$remote" ]; then
      echo "→ git init $dest"
    elif [ -n "$branch" ]; then
      echo "→ git clone --branch $branch $remote $dest"
    else
      echo "→ git clone $remote $dest"
    fi
    ready=$((ready + 1))
  elif [ -z "$remote" ]; then
    mkdir -p "$dest"
    (cd "$dest" && git init -q)
    echo "✓ init: $path (ยังไม่มี remote)"
    ready=$((ready + 1))
  else
    mkdir -p "$(dirname "$dest")"
    # โฟลเดอร์ว่างที่ค้างจากรอบก่อน = ลบทิ้งแล้ว clone ลงไปได้
    if [ -d "$dest" ] && [ ! -d "$dest/.git" ]; then
      if rmdir -- "$dest" 2>/dev/null; then
        :
      else
        echo "! $path: มีโฟลเดอร์ชื่อซ้ำแต่ไม่ใช่ git repo — ข้าม ตรวจเองก่อน" >&2
        failed=$((failed + 1))
        return
      fi
    fi
    # clone ลงโฟลเดอร์ชั่วคราวก่อน — clone ล้มเหลวจะไม่ทิ้งโฟลเดอร์ค้างไว้ให้รอบหน้าพัง
    tmp="$dest.clone-tmp"
    rm -rf -- "$tmp"
    ok=0
    if [ -n "$branch" ]; then
      if git clone --branch "$branch" -- "$remote" "$tmp"; then ok=1; fi
    else
      if git clone -- "$remote" "$tmp"; then ok=1; fi
    fi
    if [ "$ok" = 1 ]; then
      mv -- "$tmp" "$dest"
      echo "✓ clone: $path${branch:+ (branch $branch)}"
      ready=$((ready + 1))
    else
      rm -rf -- "$tmp"
      echo "✗ clone ไม่ได้: $path ($remote)" >&2
      failed=$((failed + 1))
    fi
  fi
}

while IFS= read -r line; do
  if [[ $line =~ $re_remote ]]; then
    p="${BASH_REMATCH[1]}" u="${BASH_REMATCH[2]}" br=""
    if [[ $line =~ $re_branch ]]; then br="${BASH_REMATCH[1]}"; fi
    handle "$p" "$u" "$br"
  elif [[ $line =~ $re_any ]]; then
    handle "${BASH_REMATCH[1]}"
  fi
done <"$INDEX"

echo
echo "สรุป: พร้อม $ready / ข้าม $skipped / พลาด $failed  (ปลายทาง: $TARGET)"
[ "$failed" -eq 0 ] || exit 1
