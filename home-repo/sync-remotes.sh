#!/usr/bin/env bash
# เติม/อัปเดต remote ใน AGENTS.md ให้ตรงกับ `git remote get-url origin` ของ repo จริง
#   bash sync-remotes.sh            # เติม (ยังไม่ระบุ) + แก้ URL ที่ไม่ตรง แล้วเขียนกลับ
#   bash sync-remotes.sh --dry-run  # ดูว่าจะแก้อะไร ไม่เขียนไฟล์
#   bash sync-remotes.sh --check    # ไม่เขียน; exit 1 ถ้า AGENTS.md ไม่ตรงกับ repo จริง (ใช้ใน CI/hook)
#   bash sync-remotes.sh --check --strict  # เพิ่ม: exit 1 ถ้ายังมี repo ใน index ที่ไม่มีโฟลเดอร์ในเครื่อง (gate ว่าตั้งเครื่องครบ)
#   bash sync-remotes.sh ~/work     # ระบุที่อยู่ home repo เอง
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRY=0
CHECK=0
STRICT=0
TARGET=""
for arg in "$@"; do
  case "$arg" in
    -n|--dry-run) DRY=1 ;;
    -c|--check) CHECK=1 ;;
    -s|--strict) STRICT=1 ;;
    -*) echo "ไม่รู้จัก option: $arg" >&2; exit 1 ;;
    *) TARGET="$arg" ;;
  esac
done
TARGET="${TARGET:-$SCRIPT_DIR}"
INDEX="$TARGET/AGENTS.md"

[ -f "$INDEX" ] || { echo "ไม่พบ AGENTS.md: $INDEX" >&2; exit 1; }

# `- <path>` ... clone จาก `<url>`   (มี remote แล้ว)
re_url='^- `([^`]+)`.*clone จาก ?`([^`]+)`'
# `- <path>` ... clone จาก (ยังไม่ระบุ)   (ยังไม่มี remote)
re_pending='^- `([^`]+)`.*clone จาก ?\(ยังไม่ระบุ\)'

tmp="$(mktemp "$TARGET/AGENTS.md.XXXXXX")"
trap 'rm -f -- "$tmp"' EXIT

same=0
filled=0
fixed=0
pending=0
stale=0
missing=0
changed=0

while IFS= read -r line || [ -n "$line" ]; do
  path=""
  cur=""
  if [[ $line =~ $re_url ]]; then
    path="${BASH_REMATCH[1]}"
    cur="${BASH_REMATCH[2]}"
  elif [[ $line =~ $re_pending ]]; then
    path="${BASH_REMATCH[1]}"
  fi

  newline="$line"
  if [ -n "$path" ]; then
    actual="$(git -C "$TARGET/$path" remote get-url origin 2>/dev/null || true)"
    if [ -z "$actual" ]; then
      if [ -d "$TARGET/$path/.git" ]; then
        if [ -n "$cur" ]; then
          # index มี URL แต่ repo ในเครื่องยังไม่มี origin — ไม่ลบ URL ทิ้ง แค่เตือน
          echo "! $path: repo ไม่มี origin แต่ index มี URL — เก็บ URL เดิมไว้ ($cur)" >&2
          stale=$((stale + 1))
        else
          pending=$((pending + 1))
        fi
      else
        echo "! ไม่พบโฟลเดอร์/repo: $path — ข้าม (clone ก่อนแล้วรันใหม่)" >&2
        missing=$((missing + 1))
      fi
    elif [ "$cur" = "$actual" ]; then
      same=$((same + 1))
    else
      # เขียนทับเฉพาะ URL หลัง "clone จาก" — คงชื่อเล่น/คำอธิบาย/— branch เดิมไว้ทั้งหมด
      prefix="${line%%clone จาก *}clone จาก "
      tail="${line#*clone จาก }"
      if [[ $tail == \`*\`* ]]; then
        rest="${tail#*\`}"; rest="${rest#*\`}"
      else
        rest="${tail#\(ยังไม่ระบุ\)}"
      fi
      newline="$prefix\`$actual\`$rest"
      if [ -z "$cur" ]; then
        echo "✓ เติม: $path → $actual"
        filled=$((filled + 1))
      else
        echo "~ แก้: $path  $cur → $actual"
        fixed=$((fixed + 1))
      fi
      changed=$((changed + 1))
    fi
  fi

  printf '%s\n' "$newline" >>"$tmp"
done <"$INDEX"

echo
if [ "$changed" -eq 0 ]; then
  echo "สรุป: AGENTS.md ตรงกับ repo จริงแล้ว (ตรง $same / ยังไม่มี origin $pending / ไม่มีโฟลเดอร์ $missing / index มี URL แต่ repo ไม่มี origin $stale)"
  if [ "$STRICT" = 1 ] && [ "$missing" -gt 0 ]; then
    echo "✗ strict: ยังมี $missing repo ใน index ที่ไม่มีโฟลเดอร์ในเครื่องนี้ — ตั้งเครื่องยังไม่ครบ" >&2
    exit 1
  fi
  exit 0
fi
if [ "$CHECK" = 1 ]; then
  echo "✗ AGENTS.md ไม่ตรงกับ repo จริง: ต้องเติม $filled / แก้ $fixed — รัน 'bash sync-remotes.sh' เพื่อเขียน" >&2
  if [ "$STRICT" = 1 ] && [ "$missing" -gt 0 ]; then
    echo "✗ strict: ยังมี $missing repo ใน index ที่ไม่มีโฟลเดอร์ในเครื่องนี้ — ตั้งเครื่องยังไม่ครบ" >&2
  fi
  exit 1
fi
if [ "$DRY" = 1 ]; then
  echo "สรุป (dry-run): จะเติม $filled / แก้ $fixed — ยังไม่ได้เขียนไฟล์"
  exit 0
fi

chmod --reference="$INDEX" "$tmp" 2>/dev/null || true
mv -- "$tmp" "$INDEX"
trap - EXIT
echo "✓ อัปเดต AGENTS.md: เติม $filled / แก้ $fixed (ตรงอยู่แล้ว $same)"
echo "ขั้นต่อไป: bash clone-repos.sh --dry-run   # เช็คว่า index ใช้ตั้งเครื่องใหม่ได้"
[ "$missing" -eq 0 ] || echo "! ยังมี $missing repo ที่ไม่มีโฟลเดอร์ในเครื่องนี้ — remote ของมันยังไม่ได้ถูกตรวจ" >&2
if [ "$STRICT" = 1 ] && [ "$missing" -gt 0 ]; then
  echo "✗ strict: ยังมี $missing repo ใน index ที่ไม่มีโฟลเดอร์ในเครื่องนี้ — ตั้งเครื่องยังไม่ครบ" >&2
  exit 1
fi
[ "$stale" -eq 0 ] || echo "! $stale repo ไม่มี origin แต่ index มี URL — ตรวจว่า remote ถูกลบจริงหรือแค่ยังไม่ได้ add" >&2
