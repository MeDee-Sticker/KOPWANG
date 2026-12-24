#!/usr/bin/env bash
# ติดตั้งเทมเพลต WhatIfReel (สูตร B) ลงโปรเจกต์ Remotion ปลายทาง (ไม่เขียนทับไฟล์เดิม)
# ใช้: bash install.sh /path/to/remotion-project [--dry-run]
set -euo pipefail

DEST="${1:-}"
DRY_RUN="${2:-}"

if [ -z "$DEST" ]; then
  echo "usage: bash install.sh /path/to/remotion-project [--dry-run]"
  exit 1
fi

if [ ! -d "$DEST/src" ]; then
  echo "ไม่พบ $DEST/src — ชี้ไปที่โฟลเดอร์โปรเจกต์ Remotion ที่มี src/"
  exit 1
fi

HERE="$(cd "$(dirname "$0")" && pwd)"
SRC="$HERE/template/src"
PUB="$HERE/template/public"

copied=0
skipped=0

copy_file() {
  local from="$1" to="$2"
  mkdir -p "$(dirname "$to")"
  if [ -e "$to" ]; then
    echo "  skip  $to (มีอยู่แล้ว)"
    skipped=$((skipped + 1))
    return
  fi
  echo "  copy  $to"
  copied=$((copied + 1))
  [ "$DRY_RUN" = "--dry-run" ] || cp "$from" "$to"
}

echo "==> โค้ดเทมเพลต -> $DEST/src"
for f in fonts.ts theme.ts brands.ts charts.ts \
         WhatIfReel.tsx WhatIfChrome.tsx DotGrid.tsx whatif-theme.ts \
         AppDemoReel.tsx appdemo-theme.ts PageAutoReel.tsx pageauto-theme.ts; do
  copy_file "$SRC/$f" "$DEST/src/$f"
done

echo "==> เนื้อหาตัวอย่าง -> $DEST/src/content"
for f in whatif.json whatif-voice.json appdemo.json pageauto.json; do
  copy_file "$SRC/content/$f" "$DEST/src/content/$f"
done

echo "==> สคริปต์พากย์เสียง -> $DEST/scripts"
copy_file "$HERE/scripts/synth-voice.py" "$DEST/scripts/synth-voice.py"

echo "==> ฟอนต์ -> $DEST/public/fonts"
copy_file "$PUB/fonts/NotoSansThai-var.ttf" "$DEST/public/fonts/NotoSansThai-var.ttf"
copy_file "$HERE/assets/fonts/OFL-NotoSansThai.txt" "$DEST/public/fonts/OFL-NotoSansThai.txt"

echo "==> ภาพ hero ของสูตร F -> $DEST/public"
copy_file "$PUB/appdemo/desk.jpg" "$DEST/public/appdemo/desk.jpg"
copy_file "$PUB/pageauto/desk.jpg" "$DEST/public/pageauto/desk.jpg"

echo
echo "สรุป: copy $copied ไฟล์, skip $skipped ไฟล์"
if [ "$DRY_RUN" = "--dry-run" ]; then
  echo "(dry run — ยังไม่ได้เขียนอะไร)"
fi

cat <<'NEXT'

ขั้นต่อไป (ทำด้วยมือ 4 อย่าง):
  1) เพิ่ม <Composition> ของสูตรที่ใช้ (WhatIfReel / AppDemoReel / PageAutoReel) จาก template/src/Root.tsx เข้า Root ของโปรเจกต์
  2) ถ้ามี src/theme.ts อยู่แล้ว ให้ merge ค่า CANVAS/FONTS/RADIUS (อย่าเขียนทับ)
  3) ตรวจ tsconfig.json ว่าเปิด "resolveJsonModule": true
  4) ถ้าอยากได้เสียงพากย์: ใส่ใน .env (อย่า commit)
         ELEVENLABS_API_KEY=...
         ELEVENLABS_VOICE_ID=...
         ELEVENLABS_MODEL=eleven_v3
     แล้วพากย์: python scripts/synth-voice.py --formula WhatIfReel --dry-run  (ดูก่อน)
               python scripts/synth-voice.py --formula WhatIfReel            (เรียก API จริง)

แล้วรัน: npx tsc --noEmit && npx remotion render WhatIfReel out/whatif.mp4 --log=error
สูตร F: npx remotion render AppDemoReel out/app-demo.mp4 --log=error   (ธีมมืด)
         npx remotion render PageAutoReel out/pageauto.mp4 --log=error (ธีมสว่าง)
NEXT
