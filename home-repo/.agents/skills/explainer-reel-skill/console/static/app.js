/* สกิลคอนโซล — ตัวหน้าเว็บ (ไม่ใช้ไลบรารีภายนอก) */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

const esc = (s) =>
  String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

const inline = (s) =>
  esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2" target="_blank" rel="noreferrer">$1</a>');

/* ---------- มาร์กดาวน์แบบย่อ (heading / list / table / code / quote) ---------- */
function mdToHtml(src) {
  const lines = src.replace(/\r/g, "").split("\n");
  let out = "";
  let i = 0;

  while (i < lines.length) {
    const line = lines[i];

    if (/^```/.test(line)) {
      const lang = line.slice(3).trim();
      const code = [];
      i += 1;
      while (i < lines.length && !/^```/.test(lines[i])) code.push(lines[i++]);
      i += 1;
      out += `<pre class="code"${lang ? ` data-lang="${esc(lang)}"` : ""}><code>${esc(code.join("\n"))}</code></pre>`;
      continue;
    }

    if (!line.trim()) { i += 1; continue; }

    const head = line.match(/^(#{1,6})\s+(.*)$/);
    if (head) {
      const lv = head[1].length;
      out += `<h${lv}>${inline(head[2])}</h${lv}>`;
      i += 1;
      continue;
    }

    if (/^\s*([-*_])\1{2,}\s*$/.test(line)) { out += "<hr>"; i += 1; continue; }

    if (/^\s*\|/.test(line) && /^\s*\|?[\s:|-]+\|?\s*$/.test(lines[i + 1] || "")) {
      const cells = (l) => l.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
      const cols = cells(line);
      i += 2;
      const rows = [];
      while (i < lines.length && /^\s*\|/.test(lines[i])) rows.push(cells(lines[i++]));
      out += `<div class="tw"><table><thead><tr>${cols.map((c) => `<th>${inline(c)}</th>`).join("")}</tr></thead><tbody>${rows
        .map((r) => `<tr>${r.map((c) => `<td>${inline(c)}</td>`).join("")}</tr>`)
        .join("")}</tbody></table></div>`;
      continue;
    }

    if (/^\s*>/.test(line)) {
      const buf = [];
      while (i < lines.length && /^\s*>/.test(lines[i])) buf.push(lines[i++].replace(/^\s*>\s?/, ""));
      out += `<blockquote>${mdToHtml(buf.join("\n"))}</blockquote>`;
      continue;
    }

    if (/^\s*([-*+]|\d+\.)\s/.test(line)) {
      const ordered = /^\s*\d+\./.test(line);
      const start = ordered ? Number(line.trim().match(/^(\d+)\./)[1]) : 1;
      const items = [];
      while (i < lines.length && /^\s*([-*+]|\d+\.)\s/.test(lines[i])) {
        items.push(lines[i++].replace(/^\s*([-*+]|\d+\.)\s+/, ""));
      }
      if (ordered) {
        out += `<ol start="${start}">${items.map((t) => `<li>${inline(t)}</li>`).join("")}</ol>`;
      } else {
        out += `<ul>${items.map((t) => `<li>${inline(t)}</li>`).join("")}</ul>`;
      }
      continue;
    }

    const para = [];
    while (
      i < lines.length &&
      lines[i].trim() &&
      !/^(#{1,6}\s|```|\s*\||\s*>|\s*([-*+]|\d+\.)\s)/.test(lines[i])
    ) {
      para.push(lines[i++]);
    }
    if (!para.length) { i += 1; continue; }
    out += `<p>${para.map(inline).join("<br>")}</p>`;
  }

  return out;
}

/* ------------------------------ state ------------------------------ */
let STATE = { docs: [], stories: [], clips: [] };
let jobTimer = null;
let currentFile = null;

const packName = () => STATE.pack || "explainer-reel-skill";
const outLabel = () => STATE.outLabel || "out/";

async function api(path, opts) {
  const res = await fetch(path, opts);
  const text = await res.text();
  let data;
  try { data = JSON.parse(text); } catch { data = { error: text }; }
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

/* ------------------------------ init ------------------------------ */
async function init() {
  try {
    STATE = await api("/api/state");
    setHealth(true, STATE.npx);
  } catch (err) {
    setHealth(false);
    logLine(`เชื่อมต่อเซิร์ฟเวอร์ไม่ได้: ${err.message}`, true);
    return;
  }

  renderDocList();
  renderFormulas();
  renderClips();
  const doc = STATE.docs[0];
  if (doc) selectDoc(doc.path, false);
  updateMeta();
  applyProjectState();
}

/* เตือนเมื่อยังไม่เชื่อมโปรเจกต์ หรือโปรเจกต์ยังไม่มีเนื้อหา */
function applyProjectState() {
  const warn = $("#projectWarn");
  const messages = [];
  if (STATE.projectError) messages.push(STATE.projectError);
  const comp = currentFormula();
  const stories = comp ? comp.stories : STATE.stories;
  if (STATE.project && !stories.length) {
    messages.push(
      `ยังไม่มีเรื่องใน ${comp ? comp.content : STATE.content || "src/content/whatif.json"}`
    );
  }
  warn.textContent = messages.join("\n");
  warn.hidden = messages.length === 0;

  const blocked = Boolean(STATE.projectError) || !stories.length;
  $("#renderBtn").disabled = blocked;
  $("#stillBtn").disabled = blocked;

  if (STATE.projectError) {
    $("#healthDot").className = "dot bad";
    $("#healthText").textContent = "เซิร์ฟเวอร์พร้อม · ยังไม่เชื่อมโปรเจกต์";
  }
}

function setHealth(ok, npx) {
  const dot = $("#healthDot");
  dot.className = `dot ${ok ? "ok" : "bad"}`;
  const proj = STATE.project ? STATE.project.split(/[\\/]/).pop() : null;
  $("#healthText").textContent = ok
    ? `${proj || "ยังไม่เชื่อมโปรเจกต์"} · ${npx ? "npx พร้อม" : "ไม่พบ npx"}`
    : "เซิร์ฟเวอร์ไม่ตอบ";
}

function updateMeta() {
  const comps = formulas();
  const n = comps.length
    ? comps.reduce((sum, c) => sum + c.stories.length, 0)
    : STATE.stories.length;
  const clips = STATE.clips.length;
  $("#metaInfo").textContent = `${STATE.docs.length} เอกสาร · ${comps.length || 1} สูตร · ${n} เรื่อง · ${clips} คลิป`;
}

/* ------------------------------ docs ------------------------------ */
function renderDocList() {
  const nav = $("#docList");
  nav.innerHTML = "";
  STATE.docs.forEach((doc) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "doc-item";
    btn.dataset.path = doc.path;
    btn.innerHTML = `<b>${esc(doc.title)}</b><span>${esc(doc.sub || "")}</span><i class="tag">${esc(doc.tag || "DOC")}</i>`;
    btn.addEventListener("click", () => selectDoc(doc.path));
    nav.appendChild(btn);
  });
}

async function selectDoc(path, activate = true) {
  $$(".doc-item").forEach((b) => b.classList.toggle("is-on", b.dataset.path === path));
  if (activate) switchTab("doc");
  const body = $("#docBody");
  body.innerHTML = '<p class="muted">กำลังโหลด…</p>';
  try {
    const doc = await api(`/api/doc?path=${encodeURIComponent(path)}`);
    const isMd = doc.lang === "markdown";
    body.innerHTML = `
      <div class="doc-head">
        <div>
          <h2>${esc(doc.title)}</h2>
          <div class="path">${esc(packName())}/${esc(doc.path)} · ${(doc.bytes / 1024).toFixed(1)} KB</div>
        </div>
        <button type="button" class="mini" id="copyPath">คัดลอก path</button>
      </div>
      ${isMd ? mdToHtml(doc.text) : `<pre class="code"><code>${esc(doc.text)}</code></pre>`}
    `;
    $("#copyPath").addEventListener("click", () => copyText(`${packName()}/${doc.path}`, $("#copyPath")));
    $(".scroll").scrollTop = 0;
  } catch (err) {
    body.innerHTML = `<p class="muted">โหลดเอกสารไม่ได้: ${esc(err.message)}</p>`;
  }
}

function copyText(text, btn) {
  const done = () => {
    if (!btn) return;
    const old = btn.textContent;
    btn.textContent = "คัดลอกแล้ว";
    setTimeout(() => (btn.textContent = old), 1200);
  };
  if (navigator.clipboard?.writeText) {
    navigator.clipboard.writeText(text).then(done).catch(() => {});
  } else {
    const ta = document.createElement("textarea");
    ta.value = text;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
    done();
  }
}

/* ------------------------------ สูตร / stories ------------------------------ */
const formulas = () => STATE.compositions || [];
let currentStories = [];

function currentFormula() {
  const id = $("#formula") ? $("#formula").value : STATE.defaultComposition;
  return formulas().find((c) => c.id === id) || formulas()[0] || null;
}

function renderFormulas() {
  const select = $("#formula");
  select.innerHTML = "";
  formulas().forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c.id;
    opt.textContent = `${c.label} — ${c.id}`;
    select.appendChild(opt);
  });
  select.value = STATE.defaultComposition || formulas()[0]?.id || "WhatIfReel";
  select.addEventListener("change", applyFormula);
  applyFormula();
}

/* เปลี่ยนสูตร → เปลี่ยนชื่อหัวข้อ และโหลดเรื่องของสูตรนั้น */
function applyFormula() {
  const comp = currentFormula();
  if (!comp) return;
  $("#renderTitle").textContent = `สั่งเรนเดอร์ ${comp.id}`;
  $("#formulaInfo").textContent = comp.sub || "";
  renderStories(comp);
  applyProjectState();
}

function renderStories(comp) {
  currentStories = comp ? comp.stories : STATE.stories;
  const select = $("#story");
  select.innerHTML = "";
  currentStories.forEach((s) => {
    const opt = document.createElement("option");
    opt.value = s.slug;
    opt.textContent = `${s.title} — ${s.slug}`;
    select.appendChild(opt);
  });
  updateStoryInfo();
}

function updateStoryInfo() {
  const story = currentStories.find((s) => s.slug === $("#story").value);
  $("#storyInfo").textContent = story
    ? `${story.count} ${story.unit} · ${story.frames} เฟรม · ~${story.seconds} วิ`
    : "—";
  const frame = $("#stillFrame");
  if (story) {
    frame.max = Math.max(0, story.frames - 1);
    if (Number(frame.value) > frame.max) frame.value = frame.max;
  }
}

/* ------------------------------ clips ------------------------------ */
function renderClips() {
  const grid = $("#clipGrid");
  grid.innerHTML = "";
  $("#clipWhere").textContent = `คลิปใน ${outLabel()}`;
  if (!STATE.clips.length) {
    grid.innerHTML = `<p class="muted">ยังไม่มีไฟล์ .mp4 ใน ${esc(outLabel())}</p>`;
    return;
  }
  STATE.clips.forEach((clip) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "clip";
    card.innerHTML = `
      <video src="${clip.url}" muted preload="metadata"></video>
      <b>${esc(clip.name)}</b>
      <span>${clip.size_mb} MB · ${esc(clip.built_at)}</span>
    `;
    card.addEventListener("click", () => {
      showVideo(clip.url, clip.name);
      switchTab("run");
    });
    grid.appendChild(card);
  });
}

async function refreshClips() {
  try {
    const data = await api("/api/state");
    STATE.clips = data.clips;
    renderClips();
    updateMeta();
  } catch (err) {
    logLine(`รีเฟรชคลิปไม่ได้: ${err.message}`, true);
  }
}

/* ------------------------------ preview ------------------------------ */
function showVideo(url, label) {
  currentFile = url;
  const stage = $("#previewStage");
  stage.innerHTML = "";
  const video = document.createElement("video");
  video.src = `${url}?t=${Date.now()}`;
  video.controls = true;
  video.autoplay = true;
  video.loop = true;
  video.playsInline = true;
  stage.appendChild(video);
  $("#previewLabel").textContent = label || "วิดีโอ";
  const link = $("#download");
  link.href = url;
  link.hidden = false;
}

function showImage(url, label) {
  const stage = $("#previewStage");
  stage.innerHTML = "";
  const img = document.createElement("img");
  img.src = `${url}?t=${Date.now()}`;
  img.alt = label || "เฟรมตัวอย่าง";
  stage.appendChild(img);
  $("#previewLabel").textContent = label || "ภาพนิ่ง";
  const link = $("#download");
  link.href = url;
  link.hidden = false;
}

/* ------------------------------ log ------------------------------ */
function logLine(text, isError = false) {
  const box = $("#log");
  if (box.querySelector(".muted")) box.innerHTML = "";
  const span = document.createElement("span");
  span.className = isError ? "err" : "";
  span.textContent = `${text}\n`;
  box.appendChild(span);
  box.scrollTop = box.scrollHeight;
}

function renderLog(lines) {
  const box = $("#log");
  box.innerHTML = "";
  lines.forEach((line) => {
    const span = document.createElement("span");
    const bad = /error|failed|ไม่สำเร็จ|ERR!/i.test(line);
    span.className = bad ? "err" : "";
    span.textContent = `${line}\n`;
    box.appendChild(span);
  });
  box.scrollTop = box.scrollHeight;
}

/* ------------------------------ progress ------------------------------ */
function setProgress(job) {
  const fill = $("#barFill");
  const text = $("#progressText");
  if (!job) {
    fill.className = "bar-fill";
    fill.style.width = "0%";
    text.textContent = "พร้อมทำงาน";
    return;
  }
  const frames = job.total ? `${job.frame}/${job.total} เฟรม` : "—";
  if (job.status === "running") {
    fill.className = "bar-fill";
    const pct = job.total ? Math.min(99, Math.round((job.frame / job.total) * 100)) : 0;
    fill.style.width = `${pct}%`;
    text.textContent = `กำลังเรนเดอร์ · ${frames} · ${job.elapsed || 0} วิ`;
  } else if (job.status === "done") {
    fill.className = "bar-fill";
    fill.style.width = "100%";
    text.textContent = `เสร็จแล้ว · ${frames} · ${job.elapsed} วิ`;
  } else {
    fill.className = "bar-fill";
    fill.style.width = "100%";
    fill.style.background = "var(--red)";
    text.textContent = `ล้มเหลว · ${job.error || ""}`;
  }
}

/* ------------------------------ render ------------------------------ */
async function startRender(event) {
  event.preventDefault();
  if (jobTimer) return;
  const slug = $("#story").value;
  const quick = $("#quickTest").checked;
  const name = $("#outName").value.trim();
  const btn = $("#renderBtn");

  btn.disabled = true;
  $("#log").innerHTML = "";
  $("#download").hidden = true;
  setProgress(null);
  $("#progressText").textContent = "กำลังเริ่มงาน…";

  try {
    const job = await api("/api/render", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        composition: $("#formula").value,
        slug,
        name,
        frames: quick ? 90 : 0,
      }),
    });
    logLine(`เริ่มงาน ${job.id} → ${outLabel()}/${job.file}`);
    pollJob(job.id);
  } catch (err) {
    logLine(`เริ่มงานไม่ได้: ${err.message}`, true);
    $("#progressText").textContent = err.message;
    btn.disabled = false;
  }
}

function pollJob(id) {
  let seen = 0;
  const tick = async () => {
    try {
      const job = await api(`/api/job?id=${encodeURIComponent(id)}`);
      if (job.log.length > seen) {
        renderLog(job.log);
        seen = job.log.length;
      }
      setProgress(job);

      if (job.status !== "running") {
        clearInterval(jobTimer);
        jobTimer = null;
        $("#renderBtn").disabled = false;
        if (job.status === "done") {
          showVideo(job.url, job.file);
          logLine(`เสร็จ: ${job.file}`);
          refreshClips();
        } else {
          logLine(job.error || "เรนเดอร์ล้มเหลว", true);
        }
      }
    } catch (err) {
      clearInterval(jobTimer);
      jobTimer = null;
      $("#renderBtn").disabled = false;
      logLine(`ตามงานไม่ได้: ${err.message}`, true);
    }
  };
  tick();
  jobTimer = setInterval(tick, 1200);
}

async function grabStill() {
  const slug = $("#story").value;
  const frame = Number($("#stillFrame").value || 0);
  const btn = $("#stillBtn");
  btn.disabled = true;
  $("#progressText").textContent = "กำลังเรนเดอร์เฟรมตัวอย่าง…";
  try {
    const out = await api("/api/still", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ composition: $("#formula").value, slug, frame }),
    });
    showImage(out.url, `${out.name}`);
    $("#progressText").textContent = `ภาพนิ่งเฟรม ${out.frame}`;
    logLine(`ภาพนิ่ง: ${out.name}`);
  } catch (err) {
    logLine(`ภาพนิ่งไม่สำเร็จ: ${err.message}`, true);
    $("#progressText").textContent = err.message;
  } finally {
    btn.disabled = false;
  }
}

/* ------------------------------ tabs ------------------------------ */
function switchTab(name) {
  $$(".tab").forEach((t) => t.classList.toggle("is-on", t.dataset.tab === name));
  $$(".pane").forEach((p) => p.classList.toggle("is-on", p.id === `pane-${name}`));
}

/* ------------------------------ wire ------------------------------ */
$$(".tab").forEach((tab) => tab.addEventListener("click", () => switchTab(tab.dataset.tab)));
$("#story").addEventListener("change", updateStoryInfo);
$("#renderForm").addEventListener("submit", startRender);
$("#stillBtn").addEventListener("click", grabStill);
$("#refreshClips").addEventListener("click", refreshClips);
$("#clearLog").addEventListener("click", () => {
  $("#log").innerHTML = '<span class="muted">— ยังไม่มีงาน —</span>';
});

init();
