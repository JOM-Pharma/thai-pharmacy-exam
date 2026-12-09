# -*- coding: utf-8 -*-
"""Build index.html — the 30-question-round version of the exam app.

Rounds and no-repeat rules live in localStorage:
  tpe_seen  : { "<src>_<ch>": [question keys already used] }  -> the deck
  tpe_round : the round in progress (question keys, index, answers)
When the deck runs short the app reshuffles the whole pool (and says so).

Usage:  python3 build_app.py [bank.json] [out.html]
"""
import json
import sys

BANK = sys.argv[1] if len(sys.argv) > 1 else "all_questions.v2.json"
OUT = sys.argv[2] if len(sys.argv) > 2 else "index.html"
ROUND = 30

data = json.load(open(BANK, encoding="utf-8"))
for i, q in enumerate(data):
    q["key"] = f'{q["source"]}-{q["id"]}-{i}'      # unique even after de-dupe

payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))

TEMPLATE = r"""<!DOCTYPE html>
<html lang="th">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>คลังข้อสอบเภสัชกรรมไทย · ชุดละ __ROUND__ ข้อ</title>
<style>
  :root{
    --bg:#f4f6fb; --card:#fff; --accent:#1d4ed8; --accent2:#1e40af; --ok:#16a34a; --bad:#dc2626;
    --border:#e2e8f0; --text:#1e293b; --muted:#64748b; --warn:#b45309; --warnbg:#fffbeb;
  }
  *{box-sizing:border-box}
  body{margin:0;padding:18px;font-family:"Sarabun","Prompt","Noto Sans Thai",system-ui,-apple-system,sans-serif;
       background:var(--bg);color:var(--text);line-height:1.6;-webkit-text-size-adjust:100%}
  .wrap{max-width:760px;margin:0 auto}
  header{text-align:center;margin-bottom:16px}
  header h1{margin:0 0 4px;font-size:1.45rem}
  header p{margin:0;color:var(--muted);font-size:.9rem}
  .toolbar{display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:center;margin-bottom:14px}
  .toolbar select,.toolbar button{font:inherit;padding:9px 12px;border:1px solid var(--border);border-radius:10px;
       background:var(--card);cursor:pointer;color:var(--text)}
  .toolbar button.primary{background:var(--accent);color:#fff;border-color:var(--accent);font-weight:700}
  .toolbar button.primary:hover{background:var(--accent2)}
  .stats{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-bottom:12px}
  .stat{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:8px 14px;text-align:center;min-width:78px}
  .stat .num{font-size:1.25rem;font-weight:700}
  .stat .lbl{font-size:.72rem;color:var(--muted)}
  .stat.ok .num{color:var(--ok)} .stat.bad .num{color:var(--bad)}
  .bar{height:8px;background:#e2e8f0;border-radius:99px;overflow:hidden;margin:0 0 16px}
  .bar>i{display:block;height:100%;width:0;background:linear-gradient(90deg,#3b82f6,#8b5cf6);transition:width .25s}
  .card{background:var(--card);border:1px solid var(--border);border-radius:16px;padding:22px;
        box-shadow:0 1px 3px rgba(0,0,0,.05)}
  .q-meta{color:var(--muted);font-size:.8rem;margin-bottom:8px;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
  .pill{background:#eef2ff;color:#3730a3;border-radius:99px;padding:2px 9px;font-size:.72rem;font-weight:600}
  .pill.warn{background:var(--warnbg);color:var(--warn)}
  .q-text{font-size:1.12rem;font-weight:600;margin:0 0 16px}
  .opts{display:flex;flex-direction:column;gap:9px}
  .opt{text-align:left;font:inherit;font-size:1rem;padding:11px 14px;border:1.5px solid var(--border);
       border-radius:12px;background:#fff;cursor:pointer;color:var(--text);transition:.12s;line-height:1.5}
  .opt:hover:not(:disabled){background:#f8fafc;border-color:#bfdbfe}
  .opt:disabled{cursor:default;opacity:.92}
  .opt.correct{background:#ecfdf5;border-color:var(--ok);color:#065f46;font-weight:600}
  .opt.wrong{background:#fef2f2;border-color:var(--bad);color:#991b1b}
  .opt.reveal{border-color:var(--ok);border-style:dashed}
  .feedback{margin:14px 0 0;font-size:.98rem;font-weight:600;padding:10px 12px;border-radius:10px}
  .feedback.good{background:#ecfdf5;color:#065f46}
  .feedback.bad{background:#fef2f2;color:#991b1b}
  .feedback .exp{display:block;font-weight:400;color:var(--text);margin-top:4px;font-size:.92rem}
  .next-wrap{margin-top:16px;display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap}
  .next-wrap button{font:inherit;font-weight:700;padding:11px 20px;border-radius:12px;border:1px solid var(--accent);
       background:var(--accent);color:#fff;cursor:pointer}
  .next-wrap button.ghost{background:#fff;color:var(--accent)}
  .hidden{display:none!important}
  footer{text-align:center;color:var(--muted);font-size:.8rem;margin-top:18px}
  .summary h2{margin:0 0 6px;font-size:1.2rem}
  .summary p{margin:0 0 12px;color:var(--muted);font-size:.92rem}
  .wrong-item{border-top:1px solid var(--border);padding:12px 0;font-size:.94rem}
  .wrong-item b{color:var(--bad)}
  .wrong-item .ans{color:var(--ok);font-weight:600}
  .note{background:var(--warnbg);border-left:4px solid #f59e0b;border-radius:8px;padding:10px 12px;
        font-size:.84rem;color:#78350f;margin-top:14px}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>คลังข้อสอบเภสัชกรรมไทย</h1>
    <p>สุ่มชุดละ __ROUND__ ข้อ · ข้อไม่ซ้ำกันจนกว่าจะหมุนครบคลัง · <span id="bank-count"></span> ข้อ</p>
  </header>

  <div class="toolbar">
    <select id="src-select" title="ชุดข้อสอบ"></select>
    <select id="ch-select" title="บท"></select>
    <select id="size-select" title="จำนวนข้อต่อชุด"></select>
    <button class="primary" id="start-btn">เริ่มชุดใหม่</button>
    <button id="reset-btn" title="ล้างประวัติว่าทำข้อไหนไปแล้ว">ล้างประวัติ</button>
  </div>

  <div class="stats">
    <div class="stat"><div class="num" id="st-round">-</div><div class="lbl">ชุดนี้</div></div>
    <div class="stat ok"><div class="num" id="st-ok">0</div><div class="lbl">ถูก</div></div>
    <div class="stat bad"><div class="num" id="st-bad">0</div><div class="lbl">ผิด</div></div>
    <div class="stat"><div class="num" id="st-pct">-</div><div class="lbl">ความแม่น</div></div>
    <div class="stat"><div class="num" id="st-deck">-</div><div class="lbl">เหลือในคลัง</div></div>
  </div>
  <div class="bar"><i id="bar"></i></div>

  <div class="card hidden" id="quiz-card">
    <div class="q-meta" id="q-meta"></div>
    <p class="q-text" id="q-text"></p>
    <div class="opts" id="opts"></div>
    <p class="feedback hidden" id="feedback"></p>
    <div class="next-wrap">
      <button class="ghost" id="quit-btn">จบชุด</button>
      <button id="next-btn">ข้อถัดไป ➜</button>
    </div>
  </div>

  <div class="card hidden" id="summary-card">
    <div class="summary">
      <h2 id="sum-title">สรุปผล</h2>
      <p id="sum-line"></p>
      <div id="wrong-list"></div>
      <div class="next-wrap">
        <button class="ghost" id="review-btn">ทบทวนข้อที่ตอบผิด</button>
        <button id="again-btn">สุ่มชุดใหม่</button>
      </div>
    </div>
  </div>

  <div class="card" id="intro-card">
    <p style="margin:0 0 10px"><b>วิธีใช้</b> — เลือกชุด/บท แล้วกด “เริ่มชุดใหม่” ระบบจะสุ่มมา __ROUND__ ข้อ
      (ไม่ซ้ำกับที่ทำไปแล้ว) ตอบแต่ละข้อแล้วเฉลยทันที ทำครบหรือกด “จบชุด” จะเห็นสรุป + ทบทวนข้อที่ผิด</p>
    <p style="margin:0;color:var(--muted);font-size:.88rem">ข้อที่ขึ้นป้าย <span class="pill">ตรงกับเฉลยในหนังสือ</span>
      คือข้อที่เฉลยตรวจกับเฉลยท้ายเล่มแล้ว ส่วน <span class="pill warn">เฉลยเดิม</span> คือข้อจากชุดที่ 1
      ซึ่งต้นฉบับไม่มีเฉลยท้ายเล่ม — ใช้ทบทวนได้แต่โปรดตรวจกับตำราก่อนเชื่อ</p>
  </div>

  <footer>ที่มา: ตัวอย่างข้อสอบเล่มสีเขียว ชุดที่ 1–5 · เวอร์ชันชุดละ __ROUND__ ข้อ</footer>
</div>

<a href="https://jom-pharma.github.io/" id="home-pill"
   style="position:fixed;left:12px;bottom:12px;z-index:9999;display:inline-flex;align-items:center;gap:6px;
          padding:9px 14px;border-radius:99px;background:rgba(255,255,255,.94);border:1px solid #cbd5e1;
          box-shadow:0 4px 14px rgba(15,23,42,.12);color:#1d4ed8;font:600 14px/1 'Sarabun','Noto Sans Thai',system-ui,sans-serif;
          text-decoration:none;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)">← กลับหน้าแรก</a>

<script>
const ALL = __DATA__;
const ROUND_DEFAULT = __ROUND__;
const SIZES = [10, 20, 30, 50, 0];           // 0 = ทั้งหมดที่เหลือในคลัง
const LS_SEEN = 'tpe_seen_v2';
const LS_ROUND = 'tpe_round_v2';

const $ = id => document.getElementById(id);
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
};
let seen = store.get(LS_SEEN, {});
let round = store.get(LS_ROUND, null);
let session = null;      // {keys:[], idx, picked:{key:letter}, wrong:[], mode:'round'|'review'}

initSelects();
$('bank-count').textContent = ALL.length;
$('start-btn').onclick = () => startRound();
$('reset-btn').onclick = () => {
  if (!confirm('ล้างประวัติว่าทำข้อไหนไปแล้วทั้งหมด? (ข้อจะเริ่มซ้ำได้อีก)')) return;
  seen = {}; store.set(LS_SEEN, seen); round = null; store.set(LS_ROUND, null);
  hideAll(); $('intro-card').classList.remove('hidden'); updateStats();
};
$('next-btn').onclick = () => nextQuestion();
$('quit-btn').onclick = () => endRound();
$('again-btn').onclick = () => startRound();
$('review-btn').onclick = () => startReview();
['src-select','ch-select','size-select'].forEach(id => $(id).onchange = () => { updateStats(); });

function initSelects() {
  const srcs = [...new Set(ALL.map(q => q.source))].sort();
  const chs = [...new Set(ALL.map(q => q.chapter))].sort((a,b) => a-b);
  const chName = {};
  ALL.forEach(q => chName[q.chapter] = q.chapterName || ('บทที่ ' + q.chapter));
  $('src-select').innerHTML = '<option value="0">ทุกชุด</option>' +
    srcs.map(s => `<option value="${s}">ชุดที่ ${s}</option>`).join('');
  $('ch-select').innerHTML = '<option value="0">ทุกบท</option>' +
    chs.map(c => `<option value="${c}">${chName[c]}</option>`).join('');
  $('size-select').innerHTML = SIZES.map(n =>
    `<option value="${n}"${n === ROUND_DEFAULT ? ' selected' : ''}>${n ? 'ชุดละ ' + n + ' ข้อ' : 'ทั้งคลังที่เหลือ'}</option>`).join('');
  applyUrlParams();
}

// deep links: ?ch=5&src=2&size=20&start=1  (used by the chapter pages)
function applyUrlParams() {
  const p = new URLSearchParams(location.search);
  const set = (id, val) => { if (val !== null && document.getElementById(id)) document.getElementById(id).value = val; };
  set('src-select', p.get('src'));
  set('ch-select', p.get('ch'));
  set('size-select', p.get('size'));
  if (p.get('start') === '1') startRound();
}

function scopeKey() {
  return $('src-select').value + '_' + $('ch-select').value;
}
function pool() {
  const s = +$('src-select').value, c = +$('ch-select').value;
  return ALL.filter(q => (s === 0 || q.source === s) && (c === 0 || q.chapter === c));
}

function shuffle(a) {
  for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
  return a;
}

function startRound() {
  const p = pool();
  if (!p.length) { alert('ไม่มีข้อสอบในตัวกรองนี้'); return; }
  const scope = scopeKey();
  const used = new Set(seen[scope] || []);
  let fresh = p.filter(q => !used.has(q.key));
  let recycled = false;
  if (fresh.length < Math.min(ROUND_DEFAULT, p.length)) {      // deck exhausted -> new cycle
    fresh = p.slice(); recycled = true;
  }
  let size = +$('size-select').value || fresh.length;
  size = Math.min(size, fresh.length);
  const picked = shuffle(fresh.slice()).slice(0, size);

  session = { keys: picked.map(q => q.key), idx: 0, picked: {}, wrong: [], mode: 'round', scope, recycled };
  round = { keys: session.keys, idx: 0, picked: {}, scope, recycled };
  store.set(LS_ROUND, round);
  if (recycled) flash('คลังในตัวกรองนี้หมุนครบแล้ว — เริ่มรอบใหม่ทั้งคลัง');
  renderQuestion();
}

function startReview() {
  if (!session || !session.wrong.length) return;
  session = { keys: session.wrong.slice(), idx: 0, picked: {}, wrong: [], mode: 'review', scope: session.scope, recycled: false };
  renderQuestion();
}

function byKey(k) { return ALL.find(q => q.key === k); }

function renderQuestion() {
  hideAll();
  if (!session || session.idx >= session.keys.length) { endRound(); return; }
  const q = byKey(session.keys[session.idx]);
  $('quiz-card').classList.remove('hidden');
  const verified = q.audit
    ? '<span class="pill warn">แก้จากโน้ต (ไม่ตรงเล่ม)</span>'
    : (q.verified
        ? '<span class="pill">ตรงกับเฉลยในหนังสือ</span>'
        : '<span class="pill warn">เฉลยเดิม (ยังไม่ยืนยัน)</span>');
  $('q-meta').innerHTML = `<span class="pill">ชุดที่ ${q.source} · ข้อ ${q.id}</span>
      <span>${q.chapterName || ''}</span>${verified}
      <span>· ${session.mode === 'review' ? 'ทบทวน' : 'ข้อ ' + (session.idx + 1) + '/' + session.keys.length}</span>`;
  $('q-text').textContent = q.question;
  const cont = $('opts'); cont.innerHTML = '';
  q.options.forEach(opt => {
    const b = document.createElement('button');
    b.className = 'opt'; b.textContent = opt;
    b.onclick = () => answer(b, opt.trim().charAt(0), q);
    cont.appendChild(b);
  });
  const fb = $('feedback'); fb.className = 'feedback hidden'; fb.innerHTML = '';
  $('next-btn').textContent = session.idx + 1 >= session.keys.length ? 'ดูสรุปผล ➜' : 'ข้อถัดไป ➜';
  updateStats();
}

function answer(btn, letter, q) {
  const cont = $('opts');
  const btns = [...cont.querySelectorAll('.opt')];
  btns.forEach(b => b.disabled = true);
  const answers = q.answer || [];
  const correct = answers.includes(letter);
  const fb = $('feedback'); fb.classList.remove('hidden');
  if (correct) {
    btn.classList.add('correct');
    fb.className = 'feedback good';
    fb.innerHTML = '✅ ถูกต้อง';
    session.ok = (session.ok || 0) + 1;
  } else {
    btn.classList.add('wrong');
    btns.forEach(b => { if (answers.includes(b.textContent.trim().charAt(0))) b.classList.add('reveal'); });
    fb.className = 'feedback bad';
    fb.innerHTML = '❌ ผิด — เฉลย: ' + answers.join(', ');
    session.bad = (session.bad || 0) + 1;
    session.wrong.push(q.key);
  }
  session.picked[q.key] = letter;
  markSeen(q.key);
  updateStats();
}

function markSeen(key) {
  const scope = session.scope;
  const arr = new Set(seen[scope] || []);
  arr.add(key); seen[scope] = [...arr];
  store.set(LS_SEEN, seen);
  round = session && session.mode === 'round'
    ? { keys: session.keys, idx: session.idx, picked: session.picked, scope, recycled: session.recycled }
    : null;
  store.set(LS_ROUND, round);
}

function nextQuestion() {
  session.idx++;
  if (session.idx >= session.keys.length) { endRound(); return; }
  renderQuestion();
}

function endRound() {
  hideAll();
  const done = (session && (session.ok || 0) + (session.bad || 0)) || 0;
  if (!done) { $('intro-card').classList.remove('hidden'); round = null; store.set(LS_ROUND, null); updateStats(); return; }
  $('summary-card').classList.remove('hidden');
  const ok = session.ok || 0, bad = session.bad || 0;
  $('sum-title').textContent = session.mode === 'review' ? 'จบทบทวนข้อที่ผิด' : 'จบชุด ' + session.keys.length + ' ข้อ';
  $('sum-line').textContent = `ทำ ${done} ข้อ · ถูก ${ok} · ผิด ${bad} · ความแม่น ${Math.round(ok / done * 100)}%` +
    (session.recycled ? ' · (รอบนี้เริ่มคลังใหม่เพราะทำครบทุกข้อแล้ว)' : '');
  const wl = $('wrong-list'); wl.innerHTML = '';
  const wrongs = session.mode === 'review' ? [] : session.wrong;
  wrongs.forEach(k => {
    const q = byKey(k);
    const div = document.createElement('div');
    div.className = 'wrong-item';
    div.innerHTML = `<div>${q.question}</div>
      <div class="ans">✔ เฉลย: ${(q.answer || []).join(', ')} — ${
        (q.options.find(o => o.trim().charAt(0) === (q.answer || [])[0]) || '').replace(/^[ก-จ][\.\)]\s*/, '')}</div>`;
    wl.appendChild(div);
  });
  $('review-btn').classList.toggle('hidden', !wrongs.length);
  round = null; store.set(LS_ROUND, null);
  updateStats();
}

function updateStats() {
  const p = pool();
  const scope = scopeKey();
  const used = new Set(seen[scope] || []);
  const left = p.filter(q => !used.has(q.key)).length;
  $('st-deck').textContent = left + '/' + p.length;
  const ok = (session && session.ok) || 0, bad = (session && session.bad) || 0;
  const done = ok + bad;
  $('st-ok').textContent = ok; $('st-bad').textContent = bad;
  $('st-pct').textContent = done ? Math.round(ok / done * 100) + '%' : '-';
  $('st-round').textContent = session ? (Math.min(session.idx + 1, session.keys.length) + '/' + session.keys.length) : '-';
  $('bar').style.width = session ? Math.round(done / session.keys.length * 100) + '%' : '0%';
}

function hideAll() {
  ['quiz-card','summary-card','intro-card'].forEach(id => $(id).classList.add('hidden'));
}
function flash(msg) {
  const d = document.createElement('div');
  d.className = 'note'; d.textContent = msg;
  $('quiz-card').prepend(d);
  setTimeout(() => d.remove(), 5000);
}
updateStats();
</script>
</body>
</html>
"""

html = (TEMPLATE
        .replace("__ROUND__", str(ROUND))
        .replace("__DATA__", payload))
open(OUT, "w", encoding="utf-8").write(html)
print(f"wrote {OUT}: {len(html):,} bytes, {len(data):,} questions, round={ROUND}")
