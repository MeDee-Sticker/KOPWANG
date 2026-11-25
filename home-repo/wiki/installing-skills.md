# ติดตั้ง skill ให้ใช้ได้ทุก repo

## 1. เก็บ skill ที่เดียว: home repo

```
~/work/.agents/skills/<ชื่อ-skill>/
├── SKILL.md          # frontmatter name + description แล้วตามด้วยคำสั่ง (จำเป็น)
├── scripts/          # ถ้ามี (agent จะเปิดเมื่อต้องใช้)
└── references/       # ถ้ามี
```

ไม่ก๊อป skill เข้า repo ลูก — แก้ที่ home repo ที่เดียวแล้วมีผลทุกที่

## 2. ทำไมต้องมี symlink (จุดที่คนพลาดบ่อย)

ทุก tool อ่าน project skill จาก repo ที่เปิดอยู่ **ขึ้นไปถึง root ของ repo** เท่านั้น:

| Tool | Project | Personal (ใช้ได้ทุก repo) |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| Codex CLI | `.agents/skills/` | `~/.agents/skills/` |
| Cursor / Copilot / VS Code / OpenCode | `.agents/skills/` (+`.claude/skills/`) | `~/.agents/skills/` |
| Gemini CLI | `.agents/skills/` | `~/.agents/skills/` |

`~/work/Poker` เป็น git repo ของตัวเอง → root = `~/work/Poker` → การเดินขึ้นไปหา skill **หยุดก่อนถึง** `~/work/.agents/skills`
ทางแก้: ผูกจาก home repo ไปที่ personal dir ครั้งเดียวต่อ skill ต่อเครื่อง แล้วใช้ได้ทุก repo โดยไม่ต้องแตะ repo ไหนเลย

## 3. คำสั่งผูก (รันบนเครื่องนั้น ครั้งเดียวต่อ skill)

```bash
SKILL=ชื่อ-skill
mkdir -p ~/.claude/skills ~/.agents/skills
for base in ~/.claude/skills ~/.agents/skills; do
  dst="$base/$SKILL"
  if [ -e "$dst" ] && [ ! -L "$dst" ]; then
    echo "! $dst มีอยู่แล้วและเป็นโฟลเดอร์จริง — ย้าย/ลบเองก่อน"; continue
  fi
  ln -sfn "$HOME/work/.agents/skills/$SKILL" "$dst"
done
for base in ~/.claude/skills ~/.agents/skills; do
  [ -f "$base/$SKILL/SKILL.md" ] && echo "✓ $base/$SKILL" || echo "✗ $base/$SKILL ใช้ไม่ได้"
done
```

รันซ้ำได้ (idempotent, `ln -sfn`) — ใช้ `! -L` กันการทับโฟลเดอร์จริงของใคร

## 4. พรอมป์ต์สั่ง agent (ก๊อปไปวางได้เลย)

```
เพิ่ม skill ใหม่ให้ทีม โดยเก็บใน home repo เท่านั้น (ห้ามสร้าง/แก้ไฟล์ใน repo ลูก):

1. สร้าง ~/work/.agents/skills/<ชื่อ-skill>/SKILL.md
   - frontmatter ต้องมี name (ตรงกับชื่อโฟลเดอร์) และ description
   - description ขึ้นต้นด้วย "ใช้เมื่อ..." บอก trigger ให้ชัด เพราะ agent เห็นแค่ name+description ก่อนตัดสินใจโหลด
2. ถ้ามีสคริปต์หรือเอกสารอ้างอิง ใส่ใน scripts/ หรือ references/ ของ skill นั้น แล้วอ้าง path ใน SKILL.md
3. ผูกให้ใช้ได้ทุก repo: ln -sfn ~/work/.agents/skills/<ชื่อ-skill> ทั้งใน ~/.claude/skills/ และ ~/.agents/skills/
4. ตรวจว่าอ่านได้: cat ~/.claude/skills/<ชื่อ-skill>/SKILL.md | head -5
5. รายงานว่าเพิ่มอะไร ผูกที่ path ไหน และยังไม่ต้อง commit — รอผมตรวจก่อน
```

## 5. กติกา

- 1 โฟลเดอร์ = 1 skill, ชื่อโฟลเดอร์ = `name` ใน frontmatter (ถ้าไม่ตรง บาง tool ไม่โหลด)
- `description` สั้น (~1–2 บรรทัด) บอกว่า "ใช้เมื่อไหร่" ไม่ใช่บอกว่า skill ทำอะไร
- skill ที่ใช้กับ repo เดียว → ใส่ `.claude/skills/` ของ repo นั้น ไม่ใช่ home repo
- skill ที่มีสคริปต์: เขียนใน SKILL.md ให้ชัดว่าต้อง `cd` ไปไหน และต้องขออนุญาตก่อนรันอะไรที่แก้ข้อมูล
- อย่าใส่ความลับ (token, password) ใน SKILL.md หรือ scripts/ เด็ดขาด

## 6. ตรวจว่าโหลดแล้ว

- Claude Code: พิมพ์ `/ชื่อ-skill`
- Codex CLI: `/skills` หรือ `$ชื่อ-skill`
- ถ้าไม่ขึ้น: เช็คว่า `~/.claude/skills/<ชื่อ>/SKILL.md` มีจริง, `name` ตรงชื่อโฟลเดอร์, และ frontmatter อยู่บรรทัดแรกของไฟล์

อ้างอิง: [Claude Code skills](https://code.claude.com/docs/en/skills) · [Cursor skills](https://cursor.com/docs/skills) · [VS Code agent skills](https://code.visualstudio.com/docs/agent-customization/agent-skills)
