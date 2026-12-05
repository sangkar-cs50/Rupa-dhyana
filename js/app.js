{
/* Rūpa Dhyāna web app: one shell, every form drawn from data/forms.json */
const $ = id => document.getElementById(id);
const app = $("app");
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const nb = s => String(s).replace(/ (।|॥|\|\|?)$/, " $1");
const store = {
  get: (k, d) => { try { const v = localStorage.getItem(k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } },
  set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
};
let DATA = null, cleanup = [];

/* ---------- speech (device voice) ---------- */
const synth = window.speechSynthesis;
let voice = null, voices = [];
const rank = v => { const l = (v.lang || "").toLowerCase(); return l.startsWith("te") ? 0 : l.startsWith("kn") ? 1 : l.startsWith("ml") ? 2 : l.startsWith("sa") ? 3 : l.startsWith("hi") ? 4 : /^(mr|ne)/.test(l) ? 5 : /^en.in/.test(l) ? 6 : 9; };
const fam = v => { const l = (v?.lang || "").toLowerCase(); return l.startsWith("te") ? "te" : l.startsWith("kn") ? "kn" : l.startsWith("ml") ? "ml" : l.startsWith("en") ? "en" : "hi"; };
const shift = (s, d) => [...s].map(c => { const k = c.codePointAt(0); return k >= 0x0C00 && k <= 0x0C7F ? String.fromCodePoint(k + d) : c; }).join("");
const textFor = (te, hi, en) => { const f = fam(voice); return f === "te" ? te : f === "kn" ? shift(te, 0x80) : f === "ml" ? shift(te, 0x100) : f === "en" ? en : hi; };
const loadVoices = () => {
  if (!synth) return;
  voices = synth.getVoices().filter(v => rank(v) < 9).sort((a, b) => rank(a) - rank(b));
  const saved = store.get("rd-voice", "");
  let i = voices.findIndex(v => v.voiceURI === saved); if (i < 0) i = 0;
  voice = voices[i] || null;
  const sel = $("voiceSel");
  if (sel) { sel.innerHTML = voices.length ? voices.map((v, j) => `<option value="${j}">${esc(v.name)} (${esc(v.lang)})</option>`).join("") : `<option value="">Default voice</option>`; if (voices.length) sel.value = i; }
};
if (synth) { loadVoices(); synth.onvoiceschanged = loadVoices; }
const utter = (t, rate) => { const u = new SpeechSynthesisUtterance(t); if (voice) { u.voice = voice; u.lang = voice.lang; } else u.lang = "hi-IN"; u.rate = rate; u.pitch = .9; return u; };

/* ---------- YouTube API, loaded once ---------- */
let ytPromise = null;
const loadYT = () => ytPromise || (ytPromise = new Promise((res, rej) => {
  if (window.YT && window.YT.Player) return res(window.YT);
  window.onYouTubeIframeAPIReady = () => res(window.YT);
  const s = document.createElement("script"); s.src = "https://www.youtube.com/iframe_api";
  s.onerror = () => { ytPromise = null; rej(new Error("blocked")); };
  document.head.appendChild(s);
}));

/* ---------- detail ---------- */
function renderForm(f) {
  document.title = `${f.name.iast} · Rūpa Dhyāna`;
  const title = `<div class="titlebar"><div><h1 class="tel">${esc(f.name.te)}</h1><p class="iast">${esc(f.name.iast)}</p><p>${esc(f.tagline || f.name.en)} · book page ${f.bookPage}</p></div></div>`;

  if (f.status !== "complete") {
    const v = f.video || (DATA.sections.find(x => x.id === f.section) || {}).video;
    app.innerHTML = `<section class="soonpage">
      <span class="no">${f.no}</span>
      <h1 class="tel">${esc(f.name.te)}</h1>
      <span class="iast">${esc(f.name.iast)}</span>
      ${f.checkName ? `<span class="check">Name read from a faint scan; to be checked against the book.</span>` : ""}
      <p>${f.name.en ? esc(f.name.en) + ". " : ""}Coming soon: the verse, drawing and colour guide are on page ${f.bookPage} of the book.</p>
      ${v ? `<a class="chip" href="https://www.youtube.com/watch?v=${esc(v.youtube)}" target="_blank" rel="noopener">▶ Hear it chanted</a>` : ""}
      <p class="hint">Swipe or use ‹ › to move between forms</p>
    </section>`;
    return;
  }

  const im = f.images || {}, [aw, ah] = im.drawingRatio || [3, 4], prop = DATA.proportions[im.proportion];
  const saved = store.get("rd-times-" + f.id, null);
  const hasVid = !!f.video, V = f.video || { end: 1 };
  const useSaved = saved && !V.end;
  const vStart = useSaved ? saved[0] : (V.start || 0), vEnd = useSaved ? saved[1] : (V.end || 0);
  const fmt = t => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
  const vnote = !hasVid ? "No chanting video has been found for this form yet, so the Chant button uses your device's voice." : vEnd
    ? `Chanting video: <a href="https://www.youtube.com/watch?v=${esc(V.youtube)}" target="_blank" rel="noopener">${esc(V.title)} on YouTube</a>. Each repeat plays one recitation (${fmt(vStart)}–${fmt(vEnd)}).`
    : V.shared
      ? `This form doesn't have its own video yet, so this is the <a href="https://www.youtube.com/watch?v=${esc(V.youtube)}" target="_blank" rel="noopener">recording of all 32 verses</a>. Use “Set the recitation times” below to mark where ${esc(f.name.iast)} starts and ends.`
      : `Chanting video: <a href="https://www.youtube.com/watch?v=${esc(V.youtube)}" target="_blank" rel="noopener">${esc(V.title)} on YouTube</a>. Times for one recitation aren't set yet, so each repeat plays the whole video.`;
  app.innerHTML = `${im.drawing ? `
  <section class="page" aria-label="Drawing">
    <div class="fig" style="--ar:${aw / ah};--arw:${aw};--arh:${ah}">
      <img src="${esc(im.drawing)}" alt="Line drawing of ${esc(f.name.iast)} from the book">
      <svg id="grid" aria-hidden="true"></svg>
    </div>
    <div class="gbar">
      <button class="chip" id="gridBtn">Grid</button>
      <span class="gctl"><button class="chip step" data-g="c-" aria-label="Fewer columns">−</button><span class="gsize"><b id="gCols"></b>columns</span><button class="chip step" data-g="c+" aria-label="More columns">+</button></span>
      <span class="gctl"><button class="chip step" data-g="r-" aria-label="Fewer rows">−</button><span class="gsize"><b id="gRows"></b>rows</span><button class="chip step" data-g="r+" aria-label="More rows">+</button></span>
    </div>
    <p class="hint">Swipe or use ‹ › to move between forms</p>
  </section>` : ""}
  <main class="wrap">
    ${title}
    <section class="panel chant"><div class="cgrid">
      <div>
        <div class="verse" id="verse" lang="sa"></div>
        <p class="mean"><b>Meaning:</b> ${esc(f.meaning)}</p>${f.verseNote ? `<p class="note">${esc(f.verseNote)}</p>` : ""}
      </div>
      <div id="ctrlBox"${hasVid ? "" : ' class="tts"'}>
        ${hasVid ? `<div class="player"><iframe id="yt" src="https://www.youtube.com/embed/${esc(V.youtube)}?enablejsapi=1&playsinline=1&rel=0${vStart ? "&start=" + Math.floor(vStart) : ""}&origin=${encodeURIComponent(location.origin)}" title="${esc(V.title)}" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>` : ""}
        <div class="ctrl">
          <div class="play"><button class="big" id="playBtn">▶ Chant</button><button class="stop" id="resetBtn">Reset</button></div>
          <label for="reps">Repeat</label>
          <select id="reps">${[1, 3, 11, 21, 108].map(n => `<option${n === store.get("rd-reps", 3) ? " selected" : ""}>${n}</option>`).join("")}</select>
          <span class="vonly"><label for="voiceSel">Voice</label><select id="voiceSel"></select><label for="rate">Pace</label><input type="range" id="rate" min="0.4" max="1.1" step="0.05" value="0.65"></span>
          <div class="count"><b id="cnt">0</b><span id="cntTxt"></span></div>
        </div>
        <p class="note" id="pnote">${vnote}</p>
        ${V.end ? "" : `<details class="times"><summary>Set the recitation times</summary>
          <p class="note" style="margin-top:6px">Play the video. Tap <b>Mark start</b> when the verse begins and <b>Mark end</b> when it finishes, then <b>Save</b>. The Chant repeats will use your times straight away on this phone. Tap <b>Copy</b> to send them to be added for everyone.</p>
          <div class="tbtns">
            <button class="chip" id="tStart">Mark start</button><button class="chip" id="tEnd">Mark end</button>
            <span class="tval" id="tVal"></span>
          </div>
          <div class="tbtns">
            <button class="chip" id="tSave">Save</button><button class="chip" id="tClear">Clear</button>
            <button class="chip" id="tCopy">Copy</button><button class="chip" id="tCopyAll">Copy all saved</button>
          </div>
          <p class="note" id="tMsg"></p>
        </details>`}
      </div>
    </div></section>

    <section class="sec">
      <h2>Say it word by word</h2>
      <p class="lede">Each word is split into syllables. Tap a word to hear your device's voice say it, then copy the chanter in the video.</p>
      <div class="words" id="words">${f.words.map((w, j) => `<button class="word" data-w="${j}"><span class="dv te">${esc(w[3])}</span><span class="sy">${esc(w[1])}</span><span class="mn">${esc(w[2])}</span></button>`).join("")}</div>
      <ul class="tips">
        <li><b>Keep every vowel.</b> Short final vowels are spoken in Sanskrit, so don't clip the ends of words.</li>
        <li><b>Long vowels (ā, ī, ū)</b> are held twice as long as short ones.</li>
        <li><b>ṣ and ṇ</b> are said with the tongue curled back.</li>
        <li><b>bh, dh, th</b> are breathy, with a puff of air. They are not the "th" of English "the".</li>
        <li><b>c</b> is always "ch". A final <b>m</b> closes the lips gently.</li>
      </ul>
    </section>

    <section class="sec">
      <h2>${f.goddessForm ? "What she holds" : "What he holds"}</h2>
      <p class="lede">${esc(f.handsNote)}</p>
      <div class="hands">${f.hands.map(h => `<div class="panel hand"><i class="dot" style="background:${esc(h[2])}"></i><div><b>${esc(h[1])}</b><span>${esc(h[0])} · ${esc(h[3])}</span></div></div>`).join("")}</div>
    </section>

    <section class="sec">
      <h2>${f.goddessForm ? "How to draw her" : "How to draw him"}</h2>
      <p class="lede">Work from big shapes to small details, the way a sthapati blocks out a mūrti. Copy the drawing above square by square using the grid, and tick off each step as you go.</p>
      <div class="prog"><i id="progBar"></i></div>
      <ol class="steps" id="steps"></ol>
    </section>

    ${prop ? `<section class="sec">
      <h2>Proportions</h2>
      <p class="lede">${esc(prop.intro)} (Book page ${prop.bookPage}.)</p>
      <div class="prop">
        <figure><img src="${esc(prop.image)}" alt="${esc(prop.title)}" loading="lazy"><figcaption>${esc(prop.title)}</figcaption></figure>
        <ul>${prop.tips.map(t => `<li><b>${esc(t[0])}</b> ${esc(t[1])}</li>`).join("")}</ul>
      </div>
    </section>` : ""}

    <section class="sec">
      <h2>Other details</h2>
      <div class="facts">${f.details.map(d => `<div class="panel"><b>${esc(d[0])}</b>${esc(d[1])}</div>`).join("")}</div>
    </section>

    <section class="sec">
      <h2>Colour guide</h2>
      <p class="lede">${esc(f.colourNote)}</p>
      <div class="colour${im.coloured ? "" : " solo"}">
        ${im.coloured ? `<figure><img src="${esc(im.coloured)}" alt="${esc(f.name.iast)} drawing coloured in with the guide's colours" loading="lazy"><figcaption>A quick digital colouring of the book's drawing, to show how the colours sit together.</figcaption></figure>` : ""}
        <div>
          <div class="pal">${f.palette.map(p => `<div class="panel sw"><i style="background:${esc(p[1])}"></i><div><b>${esc(p[0])}</b><small>${esc(p[2])}</small><code>${esc(p[1])}</code> <span class="tag">${esc(p[3])}</span></div></div>`).join("")}</div>
          <p class="note"><span class="tag">book</span> stated in the verse or the book's note · <span class="tag">custom</span> traditional choice, free to adapt</p>
        </div>
      </div>
    </section>
  </main>`;

  /* grid: columns and rows set separately */
  let cols = store.get("rd-cols", 8), rows = store.get("rd-rows", 12), gridOn = store.get("rd-grid", true);
  const drawGrid = () => {
    const s = $("grid"); if (!s) return; const W = s.clientWidth, H = s.clientHeight; if (!W) return;
    const cw = W / cols, rh = H / rows; let p = "";
    for (let k = 1; k < cols; k++) p += `M${(k * cw).toFixed(1)} 0V${H}`;
    for (let k = 1; k < rows; k++) p += `M0 ${(k * rh).toFixed(1)}H${W}`;
    s.innerHTML = gridOn ? `<path d="${p}" stroke="#c8341b" stroke-opacity=".55" stroke-width="1" fill="none"/><rect x=".5" y=".5" width="${W - 1}" height="${H - 1}" stroke="#c8341b" stroke-opacity=".55" fill="none"/>` : "";
    $("gCols").textContent = cols; $("gRows").textContent = rows;
    $("gridBtn").setAttribute("aria-pressed", gridOn);
    document.querySelectorAll("[data-g]").forEach(b => { const g = b.dataset.g, v = g[0] === "c" ? cols : rows; b.disabled = g[1] === "-" ? v <= 1 : v >= 40; });
  };
  if ($("grid")) { const gridObs = new ResizeObserver(drawGrid); gridObs.observe($("grid")); cleanup.push(() => gridObs.disconnect()); }
  document.querySelectorAll("[data-g]").forEach(b => b.addEventListener("click", () => {
    const g = b.dataset.g, d = g[1] === "+" ? 1 : -1;
    if (g[0] === "c") cols = Math.max(1, Math.min(40, cols + d)); else rows = Math.max(1, Math.min(40, rows + d));
    gridOn = true; store.set("rd-cols", cols); store.set("rd-rows", rows); store.set("rd-grid", true); drawGrid();
  }));
  if ($("gridBtn")) $("gridBtn").addEventListener("click", () => { gridOn = !gridOn; store.set("rd-grid", gridOn); drawGrid(); });

  /* verse, in Telugu script */
  $("verse").className = "verse te";
  $("verse").innerHTML = f.verse.te.map((l, j) => `<span class="seg" data-i="${j}">${esc(nb(l))}</span>`).join("");

  /* steps */
  const sk = "rd-steps-" + f.id; let done = store.get(sk, []);
  const renderSteps = () => {
    $("steps").innerHTML = f.steps.map((s, j) => `<li class="panel${done.includes(j) ? " done" : ""}"><b>${esc(s[0])}</b><p>${esc(s[1])}</p><button data-i="${j}">${done.includes(j) ? "Undo" : "Mark done"}</button></li>`).join("");
    $("progBar").style.width = (done.length / f.steps.length * 100) + "%";
  };
  renderSteps();
  $("steps").addEventListener("click", e => { const b = e.target.closest("button"); if (!b) return; const j = +b.dataset.i; done = done.includes(j) ? done.filter(x => x !== j) : [...done, j]; store.set(sk, done); renderSteps(); });

  /* voice controls */
  loadVoices();
  $("voiceSel").addEventListener("change", e => { voice = voices[+e.target.value] || null; store.set("rd-voice", voice ? voice.voiceURI : ""); });
  $("words").addEventListener("click", e => {
    const b = e.target.closest(".word"); if (!b || !synth) return; const w = f.words[+b.dataset.w];
    if (run) stop(); synth.cancel();
    document.querySelectorAll(".word").forEach(x => x.classList.toggle("on", x === b));
    const u = utter(textFor(w[3], w[4], w[5]), .65); u.onend = () => b.classList.remove("on"); synth.speak(u);
  });

  /* chant: YouTube video on repeat, device voice as fallback */
  let yt = null, ytReady = false, mode = "yt", run = false, reps = store.get("rd-reps", 3), n = 0;
  let st = vStart, en = vEnd;
  const setCount = () => { $("cnt").textContent = n; $("cntTxt").textContent = `of ${reps} recitation${reps > 1 ? "s" : ""}`; };
  setCount();
  $("reps").addEventListener("change", e => { reps = +e.target.value; store.set("rd-reps", reps); setCount(); });
  const hiLine = j => document.querySelectorAll(".seg").forEach(s => s.classList.toggle("on", +s.dataset.i === j));
  const toTTS = why => {
    if (mode === "tts" || !$("ctrlBox")) return; mode = "tts"; $("ctrlBox").classList.add("tts");
    $("pnote").innerHTML = `${esc(why)} If the video above doesn't play, the Chant button uses your device's voice instead. You can also <a href="https://www.youtube.com/watch?v=${esc(V.youtube)}" target="_blank" rel="noopener">watch the video on YouTube</a>.`;
  };
  const finishOne = () => { n++; setCount(); if (n >= reps) { stop(); return false; } return true; };
  const speakLine = j => {
    if (!run) return;
    if (j >= f.speech.length) { if (finishOne()) setTimeout(() => speakLine(0), 900); return; }
    const L = f.speech[j], u = utter(textFor(L.te, L.hi, L.en), +$("rate").value);
    u.onstart = () => hiLine(j); u.onend = () => setTimeout(() => speakLine(j + 1), 350); u.onerror = () => stop(); synth.speak(u);
  };
  function stop() {
    run = false; if (synth) synth.cancel();
    if (yt && ytReady && mode === "yt") { try { yt.pauseVideo(); } catch (e) {} }
    hiLine(-1); if ($("playBtn")) $("playBtn").textContent = "▶ Chant";
  }
  if (!hasVid) mode = "tts";
  if (hasVid) loadYT().then(YT => {
    if (!$("yt")) return;
    yt = new YT.Player("yt", {
      events: {
        onReady: () => { ytReady = true; },
        onError: e => { $("pnote").innerHTML = `YouTube reported a problem playing this video (code ${+e.data}). Try the play button on the video itself, or <a href="https://www.youtube.com/watch?v=${esc(V.youtube)}" target="_blank" rel="noopener">open it on YouTube</a>.`; },
        onStateChange: e => {
          if (e.data === 1 && !run) {           // started from the video's own play button: count it as a chant
            run = true; n = 0; setCount(); $("playBtn").textContent = "■ Stop";
            try { const t = yt.getCurrentTime(); if (t < st - 0.5 || (en && t >= en - 0.2)) yt.seekTo(st, true); } catch (x) {}
          }
          if (e.data === 0 && run) loopNext();
        }
      }
    });
  }).catch(() => toTTS("The video player couldn't load."));
  /* one recitation = start..end of the video; loop it the chosen number of times */
  let looping = false;
  // Jump back while the video is still playing, so it never pauses (phones won't restart a paused video from script).
  const loopNext = () => {
    if (looping) return; looping = true; setTimeout(() => { looping = false; }, 700);
    if (!finishOne()) { try { yt.seekTo(st, true); } catch (e) {} return; }
    try { yt.seekTo(st, true); const ps = yt.getPlayerState(); if (ps === 0 || ps === 2) yt.playVideo(); } catch (e) {}
  };
  const tick = setInterval(() => {
    if (!ytReady || !en || mode !== "yt") return;
    try { if (yt.getPlayerState() === 1 && yt.getCurrentTime() >= en - 0.25) { if (run) loopNext(); else { yt.pauseVideo(); yt.seekTo(st, true); } } } catch (e) {}
  }, 150);
  cleanup.push(() => clearInterval(tick));
  $("playBtn").addEventListener("click", () => {
    if (run) { stop(); return; }
    run = true; n = 0; setCount(); $("playBtn").textContent = "■ Stop";
    if (mode === "yt") {
      if (ytReady) {
        yt.seekTo(st, true); yt.playVideo();
        setTimeout(() => { try { if (run && yt.getPlayerState() !== 1 && yt.getPlayerState() !== 3) $("pnote").textContent = "Your phone needs the first play to come from the video itself. Tap ▶ on the video: it will still stop at the end of each recitation and repeat the chosen number of times."; } catch (e) {} }, 1800);
      }
      else { try { $("yt").contentWindow.postMessage(JSON.stringify({ event: "command", func: "playVideo", args: [] }), "*"); } catch (e) {} stop(); $("pnote").textContent = "The video controls are still loading, so it will play once without repeating. Tap Chant again in a moment to use the repeat count."; }
    }
    else if (synth) { synth.cancel(); speakLine(0); } else stop();
  });
  $("resetBtn").addEventListener("click", () => { stop(); n = 0; setCount(); });

  /* recitation times: mark them while the video plays */
  if (V.end) { cleanup.push(() => {}); } else {
  let mS = saved ? saved[0] : null, mE = saved ? saved[1] : null;
  const showT = () => { $("tVal").textContent = `Start ${mS == null ? "–" : fmt(mS)} · End ${mE == null ? "–" : fmt(mE)}`; };
  showT();
  const now = () => { try { return ytReady ? Math.round(yt.getCurrentTime() * 10) / 10 : null; } catch (e) { return null; } };
  const need = () => { $("tMsg").textContent = "Start the video playing first, then mark the time."; };
  $("tStart").addEventListener("click", () => { const t = now(); if (t == null) return need(); mS = t; showT(); $("tMsg").textContent = ""; });
  $("tEnd").addEventListener("click", () => { const t = now(); if (t == null) return need(); mE = t; showT(); $("tMsg").textContent = ""; });
  $("tSave").addEventListener("click", () => {
    if (mS == null || mE == null || mE <= mS + 2) { $("tMsg").textContent = "Mark a start and an end at least 2 seconds apart."; return; }
    store.set("rd-times-" + f.id, [mS, mE]); st = mS; en = mE;
    $("tMsg").textContent = `Saved. Each repeat now plays ${fmt(mS)}–${fmt(mE)}.`;
  });
  $("tClear").addEventListener("click", () => { try { localStorage.removeItem("rd-times-" + f.id); } catch (e) {} mS = mE = null; st = V.start || 0; en = V.end || 0; showT(); $("tMsg").textContent = "Cleared."; });
  const copy = (txt, done) => { (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => { $("tMsg").textContent = done; }, () => { $("tMsg").textContent = txt; }); };
  $("tCopy").addEventListener("click", () => { if (mS == null || mE == null) { $("tMsg").textContent = "Mark and save the times first."; return; } copy(`${f.name.iast}: ${fmt(mS)} to ${fmt(mE)} (${V.youtube})`, "Copied. Paste it into your message to Claude."); });
  $("tCopyAll").addEventListener("click", () => {
    const lines = DATA.forms.map(x => [x, store.get("rd-times-" + x.id, null)]).filter(x => x[1]).map(([x, t]) => `${x.name.iast}: ${fmt(t[0])} to ${fmt(t[1])} (${x.video ? x.video.youtube : ""})`);
    if (!lines.length) { $("tMsg").textContent = "No times saved yet."; return; }
    copy(lines.join("\n"), `Copied ${lines.length} form${lines.length > 1 ? "s" : ""}. Paste them into your message to Claude.`);
  });
  }
  cleanup.push(() => { stop(); try { yt && yt.destroy(); } catch (e) {} });
}

/* ---------- landing: choose a deity ---------- */
function renderHome() {
  document.title = "Rūpa Dhyāna";
  $("bar").classList.add("onhome");
  app.innerHTML = `<section class="land">
    <h1 class="tel">రూపధ్యాన రత్నావళి</h1>
    <p class="iast">Rūpa Dhyāna Ratnāvaḷi</p>
    <p class="sub">Choose a deity, then swipe through its forms.</p>
    <div class="secs">${DATA.sections.map(s => {
      const list = DATA.forms.filter(f => f.section === s.id), ready = list.filter(f => f.status === "complete");
      const pic = ready.find(f => f.images && f.images.drawing);
      return `<a class="panel sec-card" href="#${esc(lastIn(s.id) || list[0].id)}">
        <span class="ic">${pic ? `<img src="${esc(pic.images.drawing)}" alt="">` : esc(s.te.slice(0, 1))}</span>
        <span><b class="tel">${esc(s.te)}</b><span class="iast">${esc(s.name)}</span><small>${esc(s.en)}</small></span>
        <span class="ct"><strong>${list.length}</strong>forms${ready.length ? `<br><span class="ready">${ready.length} ready</span>` : ""}</span>
      </a>`; }).join("")}</div>
  </section>`;
}
const lastIn = sid => { const id = store.get("rd-last-" + sid, ""); return DATA.forms.some(f => f.id === id && f.section === sid) ? id : ""; };

/* ---------- router: one form at a time, within its deity ---------- */
let curList = [], curIdx = -1, curId = "";
function route() {
  cleanup.forEach(fn => fn()); cleanup = [];
  const id = location.hash.slice(1);
  const f = DATA.forms.find(x => x.id === id);
  if (!f) { curList = []; curIdx = -1; curId = ""; renderHome(); window.scrollTo(0, 0); return; }
  $("bar").classList.remove("onhome");
  const list = DATA.forms.filter(x => x.section === f.section), i = list.indexOf(f), sec = DATA.sections.find(s => s.id === f.section);
  const prev = list[i - 1], next = list[i + 1];
  store.set("rd-last-" + f.section, f.id);
  $("barName").textContent = f.name.te;
  $("barPos").textContent = `${f.name.iast} · ${i + 1} / ${list.length}`;
  [["prevBtn", prev], ["nextBtn", next]].forEach(([bid, g]) => { const a = $(bid); a.href = "#" + (g ? g.id : f.id); a.setAttribute("aria-disabled", !g); });
  app.classList.remove("in-next", "in-prev"); void app.offsetWidth;
  if (curList === list || (curList.length && curList[0].section === f.section)) { if (curIdx >= 0 && curIdx !== i) app.classList.add(i > curIdx ? "in-next" : "in-prev"); }
  curList = list; curIdx = i; curId = f.id;
  renderForm(f);
  window.scrollTo(0, 0);
}
const go = d => { const g = curList[curIdx + d]; if (g) location.hash = g.id; };
document.addEventListener("keydown", e => { if (e.target.closest("input,select,textarea") || curIdx < 0) return; if (e.key === "ArrowLeft") go(-1); if (e.key === "ArrowRight") go(1); });
let sx = 0, sy = 0, st0 = 0, swipeOk = false;
document.addEventListener("touchstart", e => { const t = e.touches[0]; sx = t.clientX; sy = t.clientY; st0 = Date.now(); swipeOk = curIdx >= 0 && e.touches.length === 1 && !e.target.closest("input,select,.player"); }, { passive: true });
document.addEventListener("touchend", e => {
  if (!swipeOk) return; const t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy;
  if (Math.abs(dx) > 70 && Math.abs(dy) < Math.abs(dx) * 0.5 && Date.now() - st0 < 800) go(dx < 0 ? 1 : -1);
}, { passive: true });
fetch("data/forms.json").then(r => r.json()).then(d => {
  DATA = d;
  $("foot").textContent = `Verses, drawings, proportion charts and iconographic notes come from ${d.book}. Chanting videos are from YouTube. The drawing steps, digital colourings and colour codes are this app's own guidance.`;
  route(); window.addEventListener("hashchange", route);
}).catch(() => { app.innerHTML = `<p class="wrap loading">The list of forms couldn't load. Check your connection and reload the page.</p>`; });

if ("serviceWorker" in navigator && location.protocol === "https:") {
  try {
    navigator.serviceWorker.register("sw.js", { updateViaCache: "none" }).then(r => r.update()).catch(() => {});
    let reloaded = !navigator.serviceWorker.controller;
    navigator.serviceWorker.addEventListener("controllerchange", () => { if (!reloaded) { reloaded = true; location.reload(); } });
  } catch (e) {}
}
}
