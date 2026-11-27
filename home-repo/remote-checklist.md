# Remote checklist — repo ที่ยังไม่มี remote (25)

ตั้ง org/user ครั้งเดียวก่อน แล้วคัดลอกคำสั่งไปรันทีละบรรทัด (ขีด `- [ ]` ไว้ติ๊กเอง):

~~~bash
ORG=MeDee-Sticker   # ← แก้เป็น GitHub org/user ของคุณ
~~~

> repo ที่มี `origin` อยู่แล้วจะ error `remote origin already exists` — อันนั้นใช้
> `git remote set-url origin <url>` แทน `git remote add origin <url>`
> (`AutoPage`, `Research/auto-trading`, `Research/ai-content-search`, `PrePack/web-app`
> มี remote แล้ว จึงไม่อยู่ในลิสต์นี้ — ดู URL ใน `AGENTS.md`)

## KOPWANG — content automation
- [ ] `AutoPage/ai-content-studio` — `cd ~/work/AutoPage/ai-content-studio && git remote add origin "git@github.com:$ORG/ai-content-studio.git"` (clone ต้นทางเป็นโฟลเดอร์ในเครื่อง `F:\Page Auto\video\page-review\out` — ยังไม่มี origin บน GitHub)
- [ ] `AutoPage/LiveTiktok-shopee` — `cd ~/work/AutoPage/LiveTiktok-shopee && git remote add origin "git@github.com:$ORG/live-tiktok-shopee.git"` (clone ต้นทางเป็นโฟลเดอร์ในเครื่อง `D:\Live Tiktok, Shopee` — ยังไม่มี origin บน GitHub)
- [ ] `AutoPage/Short Video` — `cd ~/work/'AutoPage/Short Video' && git remote add origin "git@github.com:$ORG/short-video.git"`

## Poker
- [ ] `Poker` — `cd ~/work/Poker && git remote add origin "git@github.com:$ORG/poker.git"`
- [ ] `Poker/monitor` — `cd ~/work/Poker/monitor && git remote add origin "git@github.com:$ORG/poker-monitor.git"`

## Research — FreeBuff.ResurchGithub
- [ ] `Research/clone-chatgpt` — `cd ~/work/Research/clone-chatgpt && git remote add origin "git@github.com:$ORG/clone-chatgpt.git"`
- [ ] `Research/monthly-schedule` — `cd ~/work/Research/monthly-schedule && git remote add origin "git@github.com:$ORG/monthly-schedule.git"`
- [ ] `Research/content-20` — `cd ~/work/Research/content-20 && git remote add origin "git@github.com:$ORG/content-20.git"`

## Skill
- [ ] `Skill/platform-scripts` — `cd ~/work/Skill/platform-scripts && git remote add origin "git@github.com:$ORG/platform-scripts.git"`
- [ ] `Skill/rea` — `cd ~/work/Skill/rea && git remote add origin "git@github.com:$ORG/rea.git"`
- [ ] `Skill/clip-engine` — `cd ~/work/Skill/clip-engine && git remote add origin "git@github.com:$ORG/clip-engine.git"`
- [ ] `Skill/face-link` — `cd ~/work/Skill/face-link && git remote add origin "git@github.com:$ORG/face-link.git"`

## Job
- [ ] `Job/ตรวจ` — `cd ~/work/Job/ตรวจ && git remote add origin "git@github.com:$ORG/job-check.git"`

## Prompt-Tiktok
- [ ] `PromptTiktok/clip-basic` — `cd ~/work/PromptTiktok/clip-basic && git remote add origin "git@github.com:$ORG/prompt-tiktok-clip-basic.git"`
- [ ] `PromptTiktok/prompt-consistency` — `cd ~/work/PromptTiktok/prompt-consistency && git remote add origin "git@github.com:$ORG/prompt-tiktok-consistency.git"`
- [ ] `PromptTiktok/ai-agent-guide` — `cd ~/work/PromptTiktok/ai-agent-guide && git remote add origin "git@github.com:$ORG/prompt-tiktok-ai-agent-guide.git"`

## คลิป
- [ ] `Clip/voiceover-subthai` — `cd ~/work/Clip/voiceover-subthai && git remote add origin "git@github.com:$ORG/clip-voiceover-subthai.git"`

## Live Tiktok / Shopee
- [ ] `Live/n8n-auto-video` — `cd ~/work/Live/n8n-auto-video && git remote add origin "git@github.com:$ORG/n8n-auto-video.git"`
- [ ] `Live/google-page` — `cd ~/work/Live/google-page && git remote add origin "git@github.com:$ORG/google-page.git"`

## Auto FB Page
- [ ] `FBAuto/clip-series` — `cd ~/work/FBAuto/clip-series && git remote add origin "git@github.com:$ORG/fb-auto-clip-series.git"`
- [ ] `FBAuto/auto-post` — `cd ~/work/FBAuto/auto-post && git remote add origin "git@github.com:$ORG/fb-auto-post.git"`

## Content Serch
- [ ] `ContentSearch/prompt-100` — `cd ~/work/ContentSearch/prompt-100 && git remote add origin "git@github.com:$ORG/content-search-prompt-100.git"`
- [ ] `ContentSearch/generate-cut` — `cd ~/work/ContentSearch/generate-cut && git remote add origin "git@github.com:$ORG/content-search-generate-cut.git"`
- [ ] `ContentSearch/affi-shopee` — `cd ~/work/ContentSearch/affi-shopee && git remote add origin "git@github.com:$ORG/affi-shopee.git"`
- [ ] `ContentSearch/prompt-599-fb` — `cd ~/work/ContentSearch/prompt-599-fb && git remote add origin "git@github.com:$ORG/content-search-prompt-599-fb.git"`

## prePack

## ตรวจผล

รันจาก `~/work` — ไล่อ่าน `AGENTS.md` แล้วเทียบกับ remote จริงทีละตัว:

~~~bash
cd ~/work
grep -oE '^- `[^`]+`.*clone จาก' AGENTS.md | sed -E 's/^- `([^`]+)`.*/\1/' |
while IFS= read -r p; do
  printf '%-34s %s\n' "$p" "$(git -C "$p" remote get-url origin 2>/dev/null || echo '(ยังไม่มี / ยังไม่มีโฟลเดอร์)')"
done
~~~

เติม URL เสร็จจริงแล้ว อย่าลืมแก้ `clone จาก (ยังไม่ระบุ)` ใน `AGENTS.md` เป็น URL จริงด้วย
เพื่อให้ `clone-repos.sh` ใช้ตอนตั้งเครื่องใหม่ได้
