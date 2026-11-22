/* AIAYN · Track II simulations · shared runtime.
   Clock = the v8 Ardour tempo map (2/Track2_Ardour/AIAYN_Track2_v8.ardour), so every page can
   play in time with the song. No dependencies; every page opens from file://. */
(function () {
  const A = (window.AIAYN = window.AIAYN || {});

  // ------------------------------------------------------------------ palette
  // Old key names kept so every room reads the new plate: magenta = her (ember), amber = heat (gold),
  // cyan = the pale line, black = the field, blue = deep. See lib/aiayn.css for the reasoning.
  A.C = { magenta: "#FF6A3D", amber: "#FFC94A", cyan: "#BFCBFF", ash: "#AAB6F3", black: "#1630C8",
    paper: "#F5F1E6", ice: "#DCE4FF", red: "#FF4A3D", blue: "#0C1A86", teal: "#38C08A",
    field: "#1630C8", deep: "#0C1A86", night: "#070C3F", line: "#F2F0FF", pale: "#BFCBFF", ember: "#FF5A2E", gold: "#FFC94A",
    violet: "#6A35D9", ink: "#17161F", win: "#C0C0C0", winHi: "#FFFFFF", winLo: "#808080", winDk: "#0A0A0A", navy: "#000080", title2: "#1084D0", tipbg: "#FFFFE1",
    pen: "#A8483F", fluoro: "#C9CEC6", fluoroFloor: "#A9ACA4" };   // pen: Track I's red pen and muscle; fluoro: Lights On, the only real light
  // Minesweeper's own digit colours, used as the categorical palette (heads, floors, candidates)
  A.MINE = ["#0000FF", "#008000", "#FF0000", "#000080", "#800000", "#008080", "#000000", "#808080"];
  A.F = { text: "AiText", voice: "AiVoice", mono: "AiMono", label: "AiLabel", ui: '"MS Sans Serif 1", Tahoma, "Liberation Sans", Arial, sans-serif' };
  A.rgb = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
  A.rgba = (h, a) => { const c = A.rgb(h); return `rgba(${c[0]},${c[1]},${c[2]},${a})`; };
  A.mix = (h1, h2, t) => { const a = A.rgb(h1), b = A.rgb(h2);
    return `rgb(${a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(",")})`; };
  // the thermal ramp: field blue -> violet -> ember -> gold -> paper. 0 disappears into the plate.
  const mkRamp = (stops) => { const R = stops.map(A.rgb);
    const rgb = (t) => { t = Math.max(0, Math.min(1, t)) * (R.length - 1); const i = Math.min(R.length - 2, Math.floor(t)), f = t - i, a = R[i], b = R[i + 1];
      return [0, 1, 2].map((c) => Math.round(a[c] + (b[c] - a[c]) * f)); };
    const f = (t, alpha = 1) => { const c = rgb(t); return `rgba(${c[0]},${c[1]},${c[2]},${alpha})`; }; f.rgb = rgb; return f; };
  A.ramp = mkRamp(["#1630C8", "#5B2FC2", "#E8452E", "#FFC94A", "#FFF7E6"]);
  A.rampNight = mkRamp(["#070C3F", "#3A1F8F", "#E8452E", "#FFC94A", "#FFF7E6"]);
  A.clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  A.lerp = (a, b, t) => a + (b - a) * t;
  A.ease = { out: (t) => 1 - Math.pow(1 - t, 3), inout: (t) => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    back: (t) => 1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2) };
  A.rng = (seed) => () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

  // ------------------------------------------------------------------ the song's clock (v8)
  // [quarter note, bpm] from the session's <Tempo> list; the slide 128 -> 64 is one step per beat.
  A.TEMPO = [[0, 128], [200, 122], [208, 125], [216, 128], [220, 126], [221, 122], [222, 118], [223, 113], [224, 128],
    [264, 127], [265, 125.17], [266, 122.8], [267, 120], [268, 116.82], [269, 113.3], [270, 109.48], [271, 105.37],
    [272, 101], [273, 96.38], [274, 91.52], [275, 86.43], [276, 81.13], [277, 75.62], [278, 69.91], [279, 64]];
  const SEG = []; { let t = 0; for (let i = 0; i < A.TEMPO.length; i++) { const [q, bpm] = A.TEMPO[i];
    const q1 = i + 1 < A.TEMPO.length ? A.TEMPO[i + 1][0] : 1e9; SEG.push({ q, q1, bpm, t }); t += (q1 - q) * 60 / bpm; } }
  A.secAtQ = (q) => { for (const s of SEG) if (q < s.q1) return s.t + (q - s.q) * 60 / s.bpm; return 0; };
  A.qAtSec = (t) => { for (const s of SEG) { const end = s.t + (s.q1 - s.q) * 60 / s.bpm; if (t < end) return s.q + (t - s.t) * s.bpm / 60; } return 0; };
  A.secAtBar = (bar) => A.secAtQ((bar - 1) * 4);
  A.barAt = (t) => { const q = A.qAtSec(Math.max(0, t)); return { q, bar: q / 4 + 1, beat: q % 4, bpm: (SEG.find((s) => q < s.q1) || SEG[0]).bpm }; };
  A.CUT_BAR = 72; // CUT -> E6 ring 3 s -> silence 2 s -> Track 3
  A.MARKERS = [[1, "INTRO: drone = building hums"], [3, "clicks -> hats: floor tiles"], [5, "chip arp + Rhodes: chandelier"],
    [7, "robot choir: her silhouette"], [8, "drums + bass: crowd arrives"], [9, "VERSE 1: words shatter into tiles"],
    [17, "PRE: her rhythm (counting)"], [20.75, "one beat of air"], [21, "CHORUS 1: the floor lights up"],
    [27, "softmax: spotlight narrows"], [29, "VERSE 2: the furnace"], [32, "layer norm: one bar of calm"],
    [37, "CHORUS 2: only her"], [45, "LIFT: twelve floors in six bars"], [48, "floor 7 (Bb): the drawing"],
    [50.875, "air"], [51, "LIGHTS OUT (13th floor)"], [51.125, "the ghost"], [52, "heartbeat; twelve lights go out"],
    [53.5, "flute: into the light"], [54, "LIGHTS ON"], [57, "FINAL in F major"], [61, "the drummer's farewell"],
    [62.5, "DRUMS END"], [63, "TARGET"], [64, "CONFIRMED"], [65, "EXECUTING 3-2-1"], [66, "YES"], [67, "THE DROP"],
    [71, "HELD at 64 BPM"], [72, "CUT -> E6 ring -> silence"]];
  A.markerAt = (bar) => { let m = A.MARKERS[0]; for (const x of A.MARKERS) if (bar >= x[0]) m = x; return m; };
  A.fmt = (t) => `${Math.floor(t / 60)}:${(t % 60).toFixed(2).padStart(5, "0")}`;

  // ------------------------------------------------------------------ data decoding
  A.b64 = (s) => { const b = atob(s), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
  A.b64i8 = (s) => new Int8Array(A.b64(s).buffer);
  // attention for prompt P: a[l][h][i][j], stored sqrt-encoded in 8 bits
  A.attn = (P) => { if (!P._a) { const u = A.b64(P.attn), n = P.n; P._a = (l, h, i, j) => { const v = u[((l * 12 + h) * n + i) * n + j] / 255; return v * v; }; } return P._a; };
  A.mlp = (P) => { if (!P._m) { const u = A.b64(P.mlp), n = P.n; P._m = (l, i, k) => { const v = u[(l * n + i) * 3072 + k] / 255; return v * v * P.mlpMax[l]; }; P._mu = u; } return P._m; };
  A.resid = (P) => { if (!P._r) { const u = A.b64i8(P.resid), n = P.n; P._r = (l, i) => { const s = P.residScale[l][i], o = new Float32Array(768);
    for (let k = 0; k < 768; k++) o[k] = u[(l * n + i) * 768 + k] * s; return o; }; } return P._r; };
  A.piece = (id) => (A.jukebox && A.jukebox.pieceOf[id] != null ? A.jukebox.pieceOf[id] : (A.gpt2 && A.gpt2._pieces && A.gpt2._pieces[id]) || `#${id}`);
  // make whitespace visible the way the tokenizer sees it
  A.show = (s) => s.replace(/\n/g, "↵").replace(/ /g, "·");

  // ------------------------------------------------------------------ GPT-2 byte-pair tokenizer, live
  A.tokenizer = () => {
    if (A._tok) return A._tok;
    const bs = []; for (let i = 33; i <= 126; i++) bs.push(i); for (let i = 161; i <= 172; i++) bs.push(i); for (let i = 174; i <= 255; i++) bs.push(i);
    const cs = bs.slice(); let n = 0; for (let b = 0; b < 256; b++) if (!bs.includes(b)) { bs.push(b); cs.push(256 + n); n++; }
    const b2u = {}, u2b = {}; bs.forEach((b, i) => { b2u[b] = String.fromCharCode(cs[i]); u2b[String.fromCharCode(cs[i])] = b; });
    const ranks = new Map(); A.bpe.merges.split("\n").slice(1).forEach((m, i) => { if (m) ranks.set(m, i); });
    const dec = []; for (const k in A.bpe.vocab) dec[A.bpe.vocab[k]] = k;
    const pat = /'s|'t|'re|'ve|'m|'ll|'d| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+/gu;
    const te = new TextEncoder(), td = new TextDecoder("utf-8", { fatal: false }), cache = new Map();
    const bpe = (w) => { if (cache.has(w)) return cache.get(w); let p = Array.from(w);
      while (p.length > 1) { let best = Infinity, bi = -1;
        for (let i = 0; i < p.length - 1; i++) { const r = ranks.get(p[i] + " " + p[i + 1]); if (r !== undefined && r < best) { best = r; bi = i; } }
        if (bi < 0) break; p = p.slice(0, bi).concat([p[bi] + p[bi + 1]], p.slice(bi + 2)); }
      cache.set(w, p); return p; };
    const pieceOf = (id) => td.decode(new Uint8Array(Array.from(dec[id]).map((c) => u2b[c])));
    const encode = (text) => { const out = [];
      for (const m of text.matchAll(pat)) { const u = Array.from(te.encode(m[0])).map((b) => b2u[b]).join("");
        for (const p of bpe(u)) out.push({ id: A.bpe.vocab[p], piece: pieceOf(A.bpe.vocab[p]), raw: p, word: m[0], bytes: Array.from(p).map((c) => u2b[c]) }); }
      return out; };
    return (A._tok = { encode, pieceOf, size: dec.length });
  };

  // ------------------------------------------------------------------ the stage and the loop
  const Q = new URLSearchParams(location.search);
  A.capture = Q.has("capture");
  A.query = Q;
  A.stage = (canvas, opts = {}) => {
    const ctx = canvas.getContext("2d");
    const S = { ctx, w: 0, h: 0, dpr: 1 };
    const fit = () => {
      const fixed = A.capture && (Q.get("w") || opts.w);
      S.dpr = fixed ? 1 : Math.min(2, window.devicePixelRatio || 1);
      const r = canvas.getBoundingClientRect();     // the figure area: the page minus the caption band
      S.w = fixed ? +(Q.get("w") || opts.w) : Math.round(r.width) || innerWidth; S.h = fixed ? +(Q.get("h") || opts.h) : Math.round(r.height) || innerHeight;
      canvas.width = Math.round(S.w * S.dpr); canvas.height = Math.round(S.h * S.dpr);
      if (fixed) { canvas.style.width = S.w + "px"; canvas.style.height = S.h + "px"; }
      ctx.setTransform(S.dpr, 0, 0, S.dpr, 0, 0);
    };
    fit(); addEventListener("resize", fit); if (window.ResizeObserver) new ResizeObserver(fit).observe(canvas);
    return S;
  };

  // run(draw): draw(t, clock) every frame. t = seconds on the song timeline.
  // Free mode starts at the page's first bar; Space plays the real song from there and the picture follows it.
  // dream: the room's dials for A.dream (fix prompt E12: every room runs the dream pass with its section's gel; while idle it breathes on the blink).
  // poster: the bar a room opens on, paused, until Space. No room opens on an empty frame.
  A.run = ({ draw, startBar = 1, endBar = null, loop = true, dream = null, poster = null }) => {
    const t0 = A.secAtBar(startBar), t1 = endBar ? A.secAtBar(endBar) : null;
    let base = performance.now(), offset = t0, paused = false, pausedAt = 0;
    if (poster != null && !A.capture) { paused = true; pausedAt = A.secAtBar(poster); }
    const cv = document.querySelector("canvas.stage"), cx = cv && cv.getContext("2d"), raw = draw;
    if (dream && cx) draw = (t, c) => { A.deferBegin(cx); raw(t, c); const m = cx.getTransform(), br = 0.8 + 0.2 * Math.sin(performance.now() / 1000 * 2 * Math.PI / A.BLINK);
      A.dream(cx, { x: 0, y: 0, w: cv.width / m.a, h: cv.height / m.d }, { ...dream, bloom: (dream.bloom || 0.5) * (A.capture ? 1 : br) }, t); A.deferFlush(); };
    const song = new Audio("../../2/Track2_Ardour/export/session.wav"); song.preload = "none";
    A.song = song;
    const now = () => {
      if (!song.paused) return song.currentTime;
      if (paused) return pausedAt;
      let t = offset + (performance.now() - base) / 1000;
      if (loop && t1 && t > t1) { offset = t0; base = performance.now(); t = t0; }
      return t;
    };
    A.seek = (t) => { offset = t; base = performance.now(); pausedAt = t; if (!song.paused) song.currentTime = t; };
    A.togglePause = () => { if (!song.paused) { song.pause(); } paused = !paused; if (paused) pausedAt = now(); else A.seek(pausedAt); };
    A.toggleSong = () => {
      if (song.paused) { song.currentTime = Math.max(0, now()); song.play().catch(() => A.flash("song not found: 2/Track2_Ardour/export/session.wav")); paused = false; }
      else { const t = song.currentTime; song.pause(); A.seek(t); }
    };
    A.renderAt = (t) => draw(t, A.barAt(t));          // capture drivers call this directly
    if (A.capture) { document.body.classList.add("capture"); return; }
    const tick = () => { const t = now(); draw(t, A.barAt(t)); A._clock && A._clock(t); requestAnimationFrame(tick); };
    requestAnimationFrame(tick);
  };

  // ------------------------------------------------------------------ chrome: plate mark, caption, keys, the notes window
  const ROMAN = ["0", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"];
  A.roman = (n) => ROMAN[n] || String(n);
  // no: "04 · CHORUS 1 · BARS 21–28 · 0:37.5" (kept from the old rooms); the plate number is read from it
  A.hud = ({ no, title, sub, bars, notes, keys = [] }) => {
    const parts = no.split("·").map((x) => x.trim()), n = parseInt(parts[0], 10);
    const mark = document.createElement("div"); mark.className = "mark";
    mark.innerHTML = `<b>Attention Is All You Need</b> &nbsp;·&nbsp; Track II &nbsp;·&nbsp; ${parts.slice(1).join(" · ")}<br><span class="clock"></span>`;
    document.body.appendChild(mark);
    const cap = document.createElement("div"); cap.className = "cap";
    cap.innerHTML = `<div class="plate">${isNaN(n) || n === 0 ? "The whole song" : "Plate " + A.roman(n)}</div><h1>${title}</h1><p>${sub}</p>`;
    document.body.appendChild(cap);
    const clk = mark.querySelector(".clock");
    A._clock = (t) => { const c = A.barAt(t); clk.textContent = `bar ${String(Math.floor(c.bar)).padStart(2, "0")}.${Math.floor(c.beat) + 1}   ${A.fmt(Math.max(0, t))}   ${c.bpm.toFixed(0)} bpm   ${bars}`; };
    const k = document.createElement("div"); k.className = "keys";
    k.innerHTML = [...keys, ["N", "notes"], ["Space", "play with the song"], ["P", "pause"], ["H", "hide"]].map(([a, b]) => `${b}<b>${a}</b>`).join("<br>");
    document.body.appendChild(k);
    if (notes) { const w = document.createElement("aside"); w.className = "notes"; w.setAttribute("aria-label", "notes");
      w.innerHTML = `<div class="tb"><span>notes.txt</span><button aria-label="close" title="close (N)">×</button></div>
        <div class="mb"><span><u>F</u>ile</span><span><u>E</u>dit</span><span><u>S</u>earch</span><span><u>H</u>elp</span></div><div class="page">${notes}</div>`;
      w.querySelector("button").onclick = () => document.body.classList.remove("nerd");
      document.body.appendChild(w); A.notesEl = w.querySelector(".page"); }
    addEventListener("keydown", (e) => {
      if (e.target.tagName === "INPUT" || e.target.tagName === "SELECT") return;
      if (e.key === "n" || e.key === "N") document.body.classList.toggle("nerd");
      else if (e.key === " ") { e.preventDefault(); A.toggleSong && A.toggleSong(); }
      else if (e.key === "p" || e.key === "P") A.togglePause && A.togglePause();
      else if (e.key === "h" || e.key === "H") document.body.classList.toggle("capture");
      else if (e.key === "f" || e.key === "F") (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen());
    });
    if (Q.has("nerd")) document.body.classList.add("nerd");
    // the chrome steps back when the hand is still
    let idleT; const wake = () => { document.body.classList.remove("idle"); clearTimeout(idleT); idleT = setTimeout(() => document.body.classList.add("idle"), 4000); };
    addEventListener("mousemove", wake); addEventListener("keydown", wake); wake();
  };
  A.flash = (msg) => { const d = document.createElement("div"); d.className = "tip"; d.style.display = "block";
    d.style.left = "18px"; d.style.top = "50%"; d.textContent = msg; document.body.appendChild(d); setTimeout(() => d.remove(), 3500); };
  A.tip = () => { const d = document.createElement("div"); d.className = "tip"; document.body.appendChild(d);
    return { show: (x, y, s) => { d.style.display = "block"; d.textContent = s; d.style.left = Math.min(x + 14, innerWidth - d.offsetWidth - 8) + "px"; d.style.top = (y + 14) + "px"; },
      hide: () => (d.style.display = "none") }; };

  // E9: a guard against telling. In capture mode every string that reaches the screen is checked; matches are logged once.
  A.BANNED = [/#[0-9A-F]{6}\b/i, /\d+\s?K\b/, /\d+\s?mm\b/, /Notepad/i, /Windows/, /LOVE STORY/, /\bRULE\b/, /BIBLE/i, /NO HARDWARE/, /UNSTOPPABLE/i, /OMITTED/];
  A.guardHits = [];
  const seenBan = new Set();
  A.guard = (s) => { if (!A.capture || !s) return; for (const re of A.BANNED) if (re.test(s)) { const k = `${re} :: ${s}`;
    if (!seenBan.has(k)) { seenBan.add(k); A.guardHits.push({ re: String(re), text: s, scene: A._scene || "" }); console.warn("telling on screen:", k); } } };
  // E15: words and in-world UI are drawn after the dream pass, so they stay crisp. A.later queues a draw while a dreamed frame is open.
  A._defer = null; A._deferCtx = null;
  A.deferBegin = (ctx) => { A._defer = []; A._deferCtx = ctx; };
  A.deferDrop = () => { A._defer = null; A._deferCtx = null; };
  A.deferFlush = () => { const q = A._defer || []; A.deferDrop(); q.forEach((f) => f()); };
  A.later = (ctx, fn) => { if (!A._defer || ctx !== A._deferCtx) return fn();
    const m = ctx.getTransform(), a = ctx.globalAlpha; A._defer.push(() => { ctx.save(); ctx.setTransform(m); ctx.globalAlpha = a; fn(); ctx.restore(); }); };
  // a line of text in a given font, tracked. dream: true lets it be dreamed with the light (her letters); everything else waits.
  A.text = (ctx, s, x, y, o = {}) => { s = String(s); A.guard(s); if (o.dream) return drawText(ctx, s, x, y, o); A.later(ctx, () => drawText(ctx, s, x, y, o)); };
  function drawText(ctx, s, x, y, { font = "14px AiMono", color = A.C.paper, align = "left", base = "alphabetic", alpha = 1, glow = 0, spacing = 0 } = {}) {
    ctx.save(); ctx.font = font; ctx.fillStyle = color; ctx.textAlign = "left"; ctx.textBaseline = base; ctx.globalAlpha *= alpha;
    if (spacing && "letterSpacing" in ctx) ctx.letterSpacing = spacing + "px";
    if (glow) { ctx.shadowColor = color; ctx.shadowBlur = glow; }
    const i = s.indexOf("4417"), fs = parseFloat((/(\d+(?:\.\d+)?)px/.exec(font) || [0, 14])[1]), gap = i >= 0 ? 0.08 * fs : 0;   // clue 1: GPT-2 reads ·44 + 17
    const w = ctx.measureText(s).width + gap, x0 = align === "center" ? x - w / 2 : (align === "right" || align === "end") ? x - w : x;
    if (i < 0) ctx.fillText(s, x0, y); else { const a = s.slice(0, i + 2); ctx.fillText(a, x0, y); ctx.fillText(s.slice(i + 2), x0 + ctx.measureText(a).width + gap, y); }
    ctx.restore();
  }
  // a pinhole camera: eye, target, vertical fov (deg). project -> [sx, sy, depth, pixels per metre]
  A.camera = (S, eye, target, fov = 50, cx = 0.5, cy = 0.5) => {
    const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    const norm = (a) => { const l = Math.hypot(...a); return a.map((v) => v / l); };
    const f = norm(sub(target, eye)), r = norm(cross([0, 1, 0], f)), u = cross(f, r);
    const k = (S.h / 2) / Math.tan(fov * Math.PI / 360);
    return (x, y, z) => { const d = sub([x, y, z], eye), zc = dot(d, f);
      return [S.w * cx + k * dot(d, r) / zc, S.h * cy - k * dot(d, u) / zc, zc, k / zc]; };
  };
  A.quad = (ctx, pts) => { ctx.beginPath(); pts.forEach((p, i) => (i ? ctx.lineTo(p[0], p[1]) : ctx.moveTo(p[0], p[1]))); ctx.closePath(); };
  // canvas text only loads a face once something asks for it; ask for all of them before the first frame
  A.fontsReady = () => (document.fonts ? Promise.all(["400 20px AiText", "italic 400 20px AiText", "20px AiVoice", "20px AiMono", "500 20px AiMono", "20px AiLabel"]
    .map((f) => document.fonts.load(f).catch(() => null))).then(() => document.fonts.ready) : Promise.resolve());

  // ------------------------------------------------------------------ the board's vocabulary, for canvas
  // the period bevel. raised: the button; sunken: the field you type in. Integer pixels only.
  A.bevel = (ctx, x, y, w, h, sunken = false, face = A.C.win) => {
    // outer pair (top-left, bottom-right), inner pair, then the face
    const [a, b, c, d] = sunken ? [A.C.winLo, A.C.winHi, A.C.winDk, "#DFDFDF"] : [A.C.winHi, A.C.winDk, "#DFDFDF", A.C.winLo];
    x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h);
    ctx.fillStyle = b; ctx.fillRect(x, y, w, h); ctx.fillStyle = a; ctx.fillRect(x, y, w - 1, h - 1);
    ctx.fillStyle = d; ctx.fillRect(x + 1, y + 1, w - 2, h - 2); ctx.fillStyle = c; ctx.fillRect(x + 1, y + 1, w - 3, h - 3);
    ctx.fillStyle = face; ctx.fillRect(x + 2, y + 2, w - 4, h - 4);
  };
  // the album's pixel font (lib/fonts/aiayn_pixel.js): an original 8 x 13 face. y is the baseline.
  const pf = { img: null, tint: new Map() };
  const pfReady = () => { const F = A.pixelFont; if (!F) return null; if (!pf.img) { pf.img = new Image(); pf.img.src = F.atlas; } return pf.img.complete && pf.img.naturalWidth ? F : null; };
  const pfTint = (color) => { if (pf.tint.has(color)) return pf.tint.get(color); const c = document.createElement("canvas"); c.width = pf.img.width; c.height = pf.img.height;
    const g = c.getContext("2d"); g.drawImage(pf.img, 0, 0); g.globalCompositeOperation = "source-in"; g.fillStyle = color; g.fillRect(0, 0, c.width, c.height); pf.tint.set(color, c); return c; };
  const pfIndex = (ch) => { const c = ch.charCodeAt(0), F = A.pixelFont; if (c >= 32 && c <= 126) return c - 32; const x = F && F.extra ? F.extra.indexOf(ch) : -1; return x >= 0 ? 95 + x : 31; };
  A.pixWidth = (s) => { const F = A.pixelFont; if (!F) return s.length * 6; let w = 0; for (const ch of s) w += F.widths[pfIndex(ch)]; return w + (s.includes("4417") ? 1 : 0) - 1; };
  A.pixText = (ctx, s, x, y, { color = "#000", scale = 1, align = "left", bold = false } = {}) => {
    s = String(s); A.guard(s); const F = pfReady(); if (!F) return;
    scale = Math.max(1, Math.round(scale)); const atlas = pfTint(color), [cw, chh] = F.cell, seam = s.indexOf("4417");
    let cx = Math.round(x - (align === "center" ? A.pixWidth(s) * scale / 2 : align === "right" ? A.pixWidth(s) * scale : 0)); const top = Math.round(y) - F.base * scale;
    ctx.save(); ctx.imageSmoothingEnabled = false;
    [...s].forEach((ch, k) => { const i = pfIndex(ch);
      for (let b = 0; b <= (bold ? 1 : 0); b++) ctx.drawImage(atlas, i * cw, 0, cw, chh, cx + b * scale, top, cw * scale, chh * scale);
      cx += (F.widths[i] + (bold ? 1 : 0)) * scale; if (seam >= 0 && k === seam + 1) cx += scale; });           // clue 1, one pixel
    ctx.restore();
  };
  const blit = (ctx, c, x, y, s) => { ctx.save(); ctx.imageSmoothingEnabled = false; ctx.drawImage(c, Math.round(x), Math.round(y), c.width * s, c.height * s); ctx.restore(); };
  const off = (w, h) => { const c = document.createElement("canvas"); c.width = Math.max(1, w); c.height = Math.max(1, h); return c; };
  // a whole window, drawn at 1x then scaled by an integer s (E5). w, h are on-screen pixels. Returns the client rectangle on screen
  // and s; callers draw their content over it at that integer scale (A.pixText with scale: s).
  A.win = (ctx, x, y, w, h, title, { s = 1, active = true, body = A.C.win, close = true } = {}) => {
    s = Math.max(1, Math.round(s)); const W1 = Math.max(48, Math.round(w / s)), H1 = Math.max(32, Math.round(h / s)), c = off(W1, H1), g = c.getContext("2d");
    A.bevel(g, 0, 0, W1, H1); const th = 18, gr = g.createLinearGradient(3, 0, W1 - 3, 0);
    gr.addColorStop(0, active ? A.C.navy : "#808080"); gr.addColorStop(1, active ? A.C.title2 : "#B5B5B5"); g.fillStyle = gr; g.fillRect(3, 3, W1 - 6, th);
    A.pixText(g, title, 6, 15, { color: "#fff", bold: true });
    if (close) { const bx = W1 - 21, by = 5; A.bevel(g, bx, by, 16, 14); g.fillStyle = "#000"; for (let k = 0; k < 6; k++) { g.fillRect(bx + 4 + k, by + 3 + k, 2, 1); g.fillRect(bx + 9 - k, by + 3 + k, 2, 1); } }
    const r = { x: 4, y: 4 + th, w: W1 - 8, h: H1 - 8 - th };
    if (body !== A.C.win) { g.fillStyle = body; g.fillRect(r.x, r.y, r.w, r.h); }
    blit(ctx, c, x, y, s);
    return { x: Math.round(x) + r.x * s, y: Math.round(y) + r.y * s, w: r.w * s, h: r.h * s, s };
  };
  A.button = (ctx, x, y, w, h, label, { s = 1, pressed = false, focus = false } = {}) => {
    s = Math.max(1, Math.round(s)); const W1 = Math.max(16, Math.round(w / s)), H1 = Math.max(12, Math.round(h / s)), c = off(W1, H1), g = c.getContext("2d");
    A.bevel(g, 0, 0, W1, H1, pressed);
    if (focus) { g.fillStyle = "#000"; for (let i = 4; i < W1 - 4; i += 2) { g.fillRect(i, 4, 1, 1); g.fillRect(i, H1 - 5, 1, 1); } for (let j = 4; j < H1 - 4; j += 2) { g.fillRect(4, j, 1, 1); g.fillRect(W1 - 5, j, 1, 1); } }
    A.pixText(g, label, Math.round((W1 - A.pixWidth(label)) / 2) + (pressed ? 1 : 0), Math.round((H1 - 8) / 2) + 7 + (pressed ? 1 : 0), { color: "#000" });
    blit(ctx, c, x, y, s);
  };
  // the pointer: an original 1-bit arrow, blitted at an integer scale. (x, y) is the tip
  const ARROW = ["X", "XX", "XWX", "XWWX", "XWWWX", "XWWWWX", "XWWWWWX", "XWWWWWWX", "XWWWWWWWX", "XWWWWWWWWX", "XWWWWWXXXXX", "XWWXWWX", "XWX.XWWX", "XX..XWWX", "X....XWWX", ".....XWWX", "......XX"];
  let arrowC = null;
  A.pointer = (ctx, x, y, s = 1) => { if (!arrowC) { arrowC = off(11, ARROW.length); const g = arrowC.getContext("2d");
      ARROW.forEach((row, j) => [...row].forEach((p, i) => { if (p === "." ) return; g.fillStyle = p === "X" ? "#000" : "#fff"; g.fillRect(i, j, 1, 1); })); }
    blit(ctx, arrowC, x, y, Math.max(1, Math.round(s))); };
  // one Minesweeper square. state: "up" (unopened), or a number 0-8 (opened)
  A.mineTile = (ctx, x, y, sz, state = "up", { s = sz / 16 } = {}) => {
    if (state === "up") { A.bevel(ctx, x, y, sz, sz); ctx.fillStyle = A.C.win; ctx.fillRect(x + 2 * s, y + 2 * s, sz - 4 * s, sz - 4 * s); return; }
    ctx.fillStyle = A.C.win; ctx.fillRect(x, y, sz, sz); ctx.fillStyle = A.C.winLo; ctx.fillRect(x, y, sz, Math.max(1, s)); ctx.fillRect(x, y, Math.max(1, s), sz);
    if (state > 0) A.text(ctx, String(state), x + sz / 2, y + sz / 2 + s, { font: `700 ${Math.round(sz * 0.72)}px ${A.F.ui}`, color: A.MINE[state - 1], align: "center", base: "middle" });
  };
  // plate furniture: registration ticks in the corners and a figure label, like a scientific plate
  A.plateMarks = (ctx, x, y, w, h, { color = "rgba(242,240,255,0.5)", len = 12, label = null, alpha = 1 } = {}) => {
    ctx.save(); ctx.globalAlpha = alpha; ctx.strokeStyle = color; ctx.lineWidth = 1;
    [[x, y, 1, 1], [x + w, y, -1, 1], [x, y + h, 1, -1], [x + w, y + h, -1, -1]].forEach(([px, py, dx, dy]) => {
      ctx.beginPath(); ctx.moveTo(px + .5, py + dy * len); ctx.lineTo(px + .5, py + .5); ctx.lineTo(px + dx * len, py + .5); ctx.stroke(); });
    if (label) A.text(ctx, label, x, y - 8, { font: `500 10px ${A.F.label}`, color, spacing: 2 });
    ctx.restore();
  };
  // film grain is off (fix prompt 2.5): per-frame noise does not survive YouTube. Texture comes from ink, hatching and paper.
  A.grain = () => {};
  // a soft dark edge, so the plate reads as light on a surface
  A.vignette = (ctx, w, h, amt = 0.35, color = "7,12,63") => { const g = ctx.createRadialGradient(w / 2, h / 2, Math.min(w, h) * 0.35, w / 2, h / 2, Math.hypot(w, h) * 0.62);
    g.addColorStop(0, `rgba(${color},0)`); g.addColorStop(1, `rgba(${color},${amt})`); ctx.fillStyle = g; ctx.fillRect(0, 0, w, h); };

  // ------------------------------------------------------------------ E2 · notes as light (data/track2_notes.js, from the v8 session)
  // A.notes(track, t0, t1) -> [[sec, note, vel, dur], ...]; A.hit(track, t, decay, lead) -> 0..1, the newest note's decaying light.
  // lead > 0 lights the note early (chorus 2: one 16th). Tracks: a session id ("04") or a name below.
  const KIT = ["01", "01b"];
  const ALIAS = { drums: [KIT], kick: [KIT, [36]], snare: [KIT, [38, 40]], hats: [KIT, [42, 44, 46]], crash: [KIT, [49, 57]], ride: [KIT, [51]],
    rhodes: [["03"]], arp: [["04"]], choir: [["08"]], violin: [["17"]], flute: [["18"]], toy: [["13"]], musicbox: [["14"]],
    clicks: [["21"]], ghost: [["19"]], crowd: [["24"]] };
  const NL = {};
  const noteList = (name) => { if (NL[name]) return NL[name]; const D = A.notesData; if (!D) return [];
    const [ids, pitches] = ALIAS[name] || [[name]]; let L = []; ids.forEach((id) => (L = L.concat(D.tracks[id] || [])));
    if (pitches) L = L.filter((n) => pitches.includes(n[1])); L.sort((a, b) => a[0] - b[0]); return (NL[name] = L); };
  const lower = (L, t) => { let lo = 0, hi = L.length; while (lo < hi) { const m = (lo + hi) >> 1; if (L[m][0] < t) lo = m + 1; else hi = m; } return lo; };
  A.notes = (name, t0, t1) => { const L = noteList(name); return L.slice(lower(L, t0), lower(L, t1)); };
  A.hit = (name, t, decay = 0.25, lead = 0) => { const L = noteList(name), tt = t + lead; let i = lower(L, tt + 1e-9) - 1, v = 0;
    for (let k = 0; k < 8 && i >= 0; k++, i--) { const dt = tt - L[i][0]; if (dt > decay * 8) break; v = Math.max(v, (L[i][2] / 127) * Math.exp(-dt / decay)); } return v; };
  A.lastNote = (name, t, lead = 0) => { const L = noteList(name), i = lower(L, t + lead + 1e-9) - 1; return i >= 0 ? { note: L[i], index: i, age: t + lead - L[i][0] } : null; };

  // ------------------------------------------------------------------ E4 · one tile map. Token k stands on tile (k, k): the diagonal of an n x n floor
  A.TILE_N = 19; A._tileUsers = new Set();
  A.tileOf = (k, n = A.TILE_N) => { A._tileUsers.add(A._scene || "?"); return { i: k, j: k, n }; };

  // ------------------------------------------------------------------ the blink is the clock: 0.9375 s (two beats at 128), everywhere, always.
  // It misses exactly one blink: the one under the ghost's "May-" (bar 51.125). It keeps 128 when the music slides to 64.
  A.BLINK = 0.9375;
  A.blinkMissed = () => Math.floor(A.secAtBar(51.125) / A.BLINK);
  A.blink = (t) => { const k = Math.floor(t / A.BLINK); return k !== A.blinkMissed() && t / A.BLINK - k < 0.5; };

  // ------------------------------------------------------------------ E8 · the pause layer: figure labels in Plex Mono, 24 px at 2160 lines, 60% ink
  A.figScale = 0.5;                                                   // the page sets it each frame: picture height / 2160
  A.fig = (ctx, s, x, y, { align = "left", alpha = 0.6, color = A.C.line } = {}) =>
    A.text(ctx, s, x, y, { font: `500 ${Math.max(9, Math.round(24 * A.figScale))}px AiMono`, color, alpha, align, spacing: Math.max(1, Math.round(2 * A.figScale)) });

  // ------------------------------------------------------------------ E16 · the art kit (lib/art/art_*.js: data URLs, so the canvas is never tainted)
  const artData = Object.assign({}, typeof A.art === "object" || typeof A.art === "function" ? A.art : {});
  const artImg = {}, artMiss = new Set(), tintC = new Map();
  const standIn = () => { const c = off(64, 64), g = c.getContext("2d"), im = g.createImageData(64, 64), r = A.rng(7);
    for (let k = 0; k < 4096; k++) { const v = 96 + r() * 64; im.data.set([v, v, v, 255], k * 4); } g.putImageData(im, 0, 0); return c; };
  A.art = function (id) { if (artImg[id]) return artImg[id]; const u = A.art[id];
    if (typeof u !== "string") { if (!artMiss.has(id)) { artMiss.add(id); console.warn("art missing, using a stand-in:", id); } return (artImg[id] = standIn()); }
    const im = new Image(); im.src = u; return (artImg[id] = im); };
  Object.assign(A.art, artData);
  A.artIds = () => Object.keys(A.art).filter((k) => typeof A.art[k] === "string");
  A.artMissing = () => [...artMiss];
  A.artReady = () => Promise.all([...A.artIds().map((k) => { const im = A.art(k); return im.decode ? im.decode().catch(() => null) : null; }),
    A.pixelFont ? (pfReady(), pf.img.decode().catch(() => null)) : null]);                     // the window font too: the first frame must have its words
  // sprite k of a sheet: {img, x, y, w, h}
  A.sprite = (id, k = 0) => { const img = A.art(id), R = (A.artRects || {})[id]; if (!R || !R.length) return { img, x: 0, y: 0, w: img.width, h: img.height };
    const [x, y, w, h] = R[((k % R.length) + R.length) % R.length]; return { img, x, y, w, h }; };
  // a copy of an image or sprite whose ink (mode "ink": dark is ink; "light": bright is light; "alpha": the sprite's own alpha) is one colour
  A.artTint = (id, color, mode = "alpha", k = null) => { const key = `${id}|${color}|${mode}|${k}`; if (tintC.has(key)) return tintC.get(key);
    const sp = k == null ? { img: A.art(id), x: 0, y: 0, w: A.art(id).width, h: A.art(id).height } : A.sprite(id, k); if (!sp.w) return sp.img;
    const c = off(sp.w, sp.h), g = c.getContext("2d"); g.drawImage(sp.img, sp.x, sp.y, sp.w, sp.h, 0, 0, sp.w, sp.h);
    if (mode !== "alpha") { const im = g.getImageData(0, 0, sp.w, sp.h), d = im.data;
      for (let i = 0; i < d.length; i += 4) { const l = (d[i] + d[i + 1] + d[i + 2]) / 765; d[i + 3] = Math.round(d[i + 3] * (mode === "ink" ? 1 - l : l)); } g.putImageData(im, 0, 0); }
    g.globalCompositeOperation = "source-in"; g.fillStyle = color; g.fillRect(0, 0, sp.w, sp.h); tintC.set(key, c); return c; };
  // the icon sheet: 32 x 32, 16 colours, blitted at an integer scale
  A.icon = (ctx, name, x, y, s = 1) => { const i = (A.artIcons || []).indexOf(name); if (i < 0) return; s = Math.max(1, Math.round(s));
    ctx.save(); ctx.imageSmoothingEnabled = false; ctx.drawImage(A.art("icons"), i * 32, 0, 32, 32, Math.round(x), Math.round(y), 32 * s, 32 * s); ctx.restore(); };
  // the stamp kit: footprint (left/right, dance), postmark ring with its cancellation lines, a perforated postage frame.
  // Uneven pressure, a slight seeded rotation, and a one-frame squash on the thud (age < 1/24 s after the beat).
  A.stamp = (ctx, shape, x, y, { size = 120, color = A.C.paper, alpha = 1, seed = 0, age = 1, left = true, dance = false, k = 0, rot = 0 } = {}) => {
    const r = A.rng(seed * 7919 + 13), id = shape === "footprint" ? "stamp_footprints_sheet" : shape === "postmark" ? "stamp_postmark_sheet" : "postage_frames";
    const idx = shape === "footprint" ? (dance ? 4 : 0) + (left ? 0 : 1) + 2 * (k % 2) : k;
    const sp = A.sprite(id, idx), img = shape === "postage" ? null : A.artTint(id, color, "alpha", idx), sc = size / Math.max(sp.w, sp.h);
    const squash = age >= 0 && age < 1 / 24 ? [1.04, 0.94] : [1, 1];
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot + (r() - 0.5) * 0.14); ctx.scale(sc * squash[0], sc * squash[1]); ctx.globalAlpha *= alpha * (0.82 + 0.18 * r());
    if (img) ctx.drawImage(img, -sp.w / 2, -sp.h / 2); else ctx.drawImage(sp.img, sp.x, sp.y, sp.w, sp.h, -sp.w / 2, -sp.h / 2, sp.w, sp.h);
    ctx.restore(); };
  // a ripple where a note lands (the light law), drawn live: decaying rings, bright edges. squash < 1 lays it on a floor in perspective
  A.ripple = (ctx, x, y, age, { r = 60, color = A.C.paper, alpha = 1, rings = 3, squash = 1, life = 1.2 } = {}) => {
    if (age < 0 || age > life) return; const u = age / life; ctx.save(); ctx.strokeStyle = color; ctx.shadowColor = color;
    for (let k = 0; k < rings; k++) { const rad = r * (u * 1.6 - k * 0.2); if (rad <= 0) continue;
      ctx.globalAlpha = alpha * (1 - u) * (1 - k / rings) * 0.9; ctx.lineWidth = Math.max(1, r * 0.035 * (1 - u)); ctx.shadowBlur = r * 0.12;
      ctx.beginPath(); ctx.ellipse(x, y, rad, rad * squash, 0, 0, 7); ctx.stroke(); }
    ctx.restore(); };

  // ------------------------------------------------------------------ E6 · bodies: Blender renders (lib/sprites/bodies.js) pasted on the plate as photographic cut-outs.
  // Collage law (fix prompt 2.2): a 2 px paper-white cut edge and a soft shadow. A.collage returns false when the body is missing, so callers keep a drawn stand-in.
  const bodyC = {};
  A.hasBody = (name) => !!(A.bodies && A.bodies[name]);
  A.body = (name) => { if (bodyC[name]) return bodyC[name]; const b = A.bodies && A.bodies[name]; if (!b) return null; const im = new Image(); im.src = b.url; return (bodyC[name] = { im, b, edged: {} }); };
  const edgedOf = (e, px) => { const k = Math.max(1, Math.round(px)); if (e.edged[k]) return e.edged[k]; if (!e.im.complete || !e.im.naturalWidth) return null;
    const m = k + 2, c = off(e.b.w + 2 * m, e.b.h + 2 * m), g = c.getContext("2d"), sil = off(e.b.w, e.b.h), sg = sil.getContext("2d");
    sg.drawImage(e.im, 0, 0); sg.globalCompositeOperation = "source-in"; sg.fillStyle = A.C.paper; sg.fillRect(0, 0, e.b.w, e.b.h);
    for (let a = 0; a < 16; a++) g.drawImage(sil, m + Math.cos(a / 16 * 6.283) * k, m + Math.sin(a / 16 * 6.283) * k);
    g.drawImage(e.im, m, m); return (e.edged[k] = { c, m }); };
  A.collage = (ctx, name, x, y, h, { rot = 0, alpha = 1, ax = 0.5, ay = 0.5, sx = 1, edge = 2, shadow = 0.5, unit = 1 } = {}) => {
    const e = A.body(name); if (!e) return false; const s = h / e.b.h, E = edgedOf(e, edge * unit / s); if (!E) return false;
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * sx, s); ctx.globalAlpha *= alpha;
    if (shadow) { ctx.shadowColor = `rgba(0,0,0,${shadow})`; ctx.shadowBlur = h * 0.05; ctx.shadowOffsetY = h * 0.02; }
    ctx.drawImage(E.c, -E.m - ax * e.b.w, -E.m - ay * e.b.h); ctx.restore(); return true; };
  A.bodiesReady = () => Promise.all(Object.keys(A.bodies || {}).map((k) => { const e = A.body(k); return e.im.decode ? e.im.decode().catch(() => null) : null; }));

  // ------------------------------------------------------------------ E15 · the dream: dreamy, tinted, high, wet (fix prompt 2.9)
  // A.dream(ctx, rect, dials, t). rect: the picture in the ctx's user space. Dials 0..1 (all optional):
  //   bloom, halation, gel: [color, amount, mode], depth: {focus (0..1 down the picture), amt}, trail (0.80-0.92 decay), wet, fog,
  //   haze: {x, y, w, h, amt} (picture-relative 0..1), velvet, dither (default on).
  // Quality: draft = half-size buffers (live playback); capture = full size, deterministic. Blur the light, never the number:
  // words queued with A.later are drawn after this pass.
  const DB = {};
  const buf = (name, w, h) => { let c = DB[name]; if (!c) c = DB[name] = document.createElement("canvas"); if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } return c; };
  let ditherA = null, ditherB = null;
  const ditherTiles = () => { if (ditherA) return true; const im = A.art("blue_noise"); if (!im.width || im instanceof HTMLCanvasElement) return false;
    const n = im.width, c = off(n, n), g = c.getContext("2d"); g.drawImage(im, 0, 0); const d = g.getImageData(0, 0, n, n).data;
    const mk = (hi) => { const t = off(n, n), tg = t.getContext("2d"), o = tg.createImageData(n, n);
      for (let i = 0; i < n * n; i++) { const on = (d[i * 4] >= 128) === hi ? 1 : 0; o.data.set([on, on, on, 255], i * 4); } tg.putImageData(o, 0, 0); return t; };
    ditherA = mk(true); ditherB = mk(false); return true; };
  A.dreamReset = () => { const c = DB.trail; if (c) c.getContext("2d").clearRect(0, 0, c.width, c.height); A._trailT = null; };
  // history snapshots by frame, place and size: a capture renders each history frame once, not once per later frame (same pixels; six kept, a 4K frame is 33 MB)
  const FR = new Map(), frKey = (ctx, R, key) => { const m = ctx.getTransform(), q = A.capture ? 1 : 0.5;
    return `${key}|${Math.round(R.x * m.a + m.e)},${Math.round(R.y * m.d + m.f)}|${Math.max(2, Math.round(Math.round(R.w * m.a) * q))}x${Math.max(2, Math.round(Math.round(R.h * m.d) * q))}`; };
  A.dreamCached = (ctx, R, key) => FR.has(frKey(ctx, R, key));
  A.dreamClear = () => FR.clear();
  A.dream = (ctx, R, o = {}, t = 0) => {
    const fk = o.historyOnly && o.key != null ? frKey(ctx, R, o.key) : null;
    const m = ctx.getTransform(), dx = Math.round(R.x * m.a + m.e), dy = Math.round(R.y * m.d + m.f), dw = Math.round(R.w * m.a), dh = Math.round(R.h * m.d);
    if (dw < 4 || dh < 4) return;
    const q = A.capture ? 1 : 0.5, w = Math.max(2, Math.round(dw * q)), h = Math.max(2, Math.round(dh * q)), U = h / 1080;
    ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.beginPath(); ctx.rect(dx, dy, dw, dh); ctx.clip();
    const back = (c, op, a, f) => { ctx.globalCompositeOperation = op; ctx.globalAlpha = a; ctx.filter = f || "none"; ctx.drawImage(c, 0, 0, w, h, dx, dy, dw, dh); ctx.filter = "none"; };
    const snap = (name) => { const c = buf(name, w, h), g = c.getContext("2d"); g.globalCompositeOperation = "copy"; g.filter = "none"; g.drawImage(ctx.canvas, dx, dy, dw, dh, 0, 0, w, h); g.globalCompositeOperation = "source-over"; return c; };
    // persistence first when this is a history frame: only the trail buffer learns from it
    const trail = () => { const tb = buf("trail", w, h), g = tb.getContext("2d"); let fr = fk && FR.get(fk);
      if (!fr) { fr = snap("fr"); if (fk) { const c = off(w, h); c.getContext("2d").drawImage(fr, 0, 0); FR.set(fk, c); if (FR.size > 6) FR.delete(FR.keys().next().value); fr = c; } }
      g.globalCompositeOperation = "source-over"; g.globalAlpha = 1 - o.trail; g.fillStyle = "#000"; g.fillRect(0, 0, w, h);
      g.globalAlpha = 1; g.globalCompositeOperation = "lighten"; g.drawImage(fr, 0, 0); g.globalCompositeOperation = "source-over"; return tb; };
    if (o.historyOnly) { if (o.trail) trail(); ctx.restore(); return; }
    if (o.bloom || o.halation) {
      const th = buf("th", w, h), tg = th.getContext("2d"); tg.globalCompositeOperation = "copy"; tg.filter = "brightness(0.8) contrast(5)"; tg.drawImage(ctx.canvas, dx, dy, dw, dh, 0, 0, w, h); tg.filter = "none"; tg.globalCompositeOperation = "source-over";
      const bl = buf("bl", w, h), bg = bl.getContext("2d");
      if (o.bloom) for (const [rad, a] of [[6, 0.55], [22, 0.45]]) { bg.globalCompositeOperation = "copy"; bg.filter = `blur(${rad * U}px)`; bg.drawImage(th, 0, 0); bg.filter = "none"; bg.globalCompositeOperation = "source-over"; back(bl, "screen", o.bloom * a); }
      if (o.halation) { bg.globalCompositeOperation = "copy"; bg.filter = `blur(${46 * U}px)`; bg.drawImage(th, 0, 0); bg.filter = "none";
        bg.globalCompositeOperation = "multiply"; bg.fillStyle = A.C.ember; bg.fillRect(0, 0, w, h); bg.globalCompositeOperation = "source-over"; back(bl, "screen", o.halation * 0.7); }
    }
    if (o.gel) { const [col, amt, mode] = o.gel; ctx.globalCompositeOperation = mode || "soft-light"; ctx.globalAlpha = amt; ctx.fillStyle = col; ctx.fillRect(dx, dy, dw, dh); }
    if (o.depth && o.depth.amt) { const sp = snap("dp"), dp = buf("dp2", w, h), g = dp.getContext("2d");
      g.globalCompositeOperation = "copy"; g.filter = `blur(${o.depth.amt * 14 * U}px)`; g.drawImage(sp, 0, 0); g.filter = "none";
      const f = A.clamp(o.depth.focus == null ? 0.55 : o.depth.focus), band = o.depth.band || 0.12, gr = g.createLinearGradient(0, 0, 0, h);
      gr.addColorStop(0, "rgba(0,0,0,1)"); gr.addColorStop(A.clamp(f - band), "rgba(0,0,0,0)"); gr.addColorStop(A.clamp(f + band), "rgba(0,0,0,0)"); gr.addColorStop(1, "rgba(0,0,0,1)");
      g.globalCompositeOperation = "destination-in"; g.fillStyle = gr; g.fillRect(0, 0, w, h); g.globalCompositeOperation = "source-over"; back(dp, "source-over", 1); }
    if (o.trail) { const tb = trail(); back(tb, "lighten", 1); }
    if (o.wet) { ctx.globalCompositeOperation = "screen";                                   // specular streaks crossing the glass, slowly
      for (let k = 0; k < 4; k++) { const ph = ((t * 0.035 + k * 0.29) % 1.4) - 0.2, x0 = dx + dw * ph, gr = ctx.createLinearGradient(x0, 0, x0 + dw * 0.12, 0);
        gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.5, `rgba(255,255,255,${0.05 * o.wet})`); gr.addColorStop(1, "rgba(255,255,255,0)");
        ctx.save(); ctx.translate(x0, dy); ctx.transform(1, 0, -0.35, 1, 0, 0); ctx.translate(-x0, -dy); ctx.globalAlpha = 1; ctx.fillStyle = gr; ctx.fillRect(x0 - dw * 0.1, dy, dw * 0.35, dh); ctx.restore(); } }
    if (o.fog) { const fg = A.art("breath_fog"); ctx.globalCompositeOperation = "screen"; ctx.globalAlpha = o.fog; ctx.drawImage(fg, dx, dy, dw, dh); }
    if (o.haze && o.haze.amt) { const z = o.haze, sx = Math.round(dx + z.x * dw), sy = Math.round(dy + z.y * dh), sw = Math.round(z.w * dw), sh = Math.round(z.h * dh);
      if (sw > 2 && sh > 2) { const st = buf("hz", sw, sh), g = st.getContext("2d"); g.globalCompositeOperation = "copy"; g.drawImage(ctx.canvas, sx, sy, sw, sh, 0, 0, sw, sh);
        ctx.globalCompositeOperation = "source-over"; ctx.globalAlpha = 1; const step = Math.max(2, Math.round(3 * U));
        for (let y = 0; y < sh; y += step) ctx.drawImage(st, 0, y, sw, step, sx + Math.sin(y * 0.045 / U + t * 3.1) * z.amt * 6 * U, sy + y, sw, step); } }
    if (o.velvet) { ctx.globalCompositeOperation = "lighten"; ctx.globalAlpha = o.velvet; ctx.fillStyle = A.C.night; ctx.fillRect(dx, dy, dw, dh);
      const lx = dx + dw * (o.light ? o.light[0] : 0.5), ly = dy + dh * (o.light ? o.light[1] : 0.5), gr = ctx.createRadialGradient(lx, ly, dh * 0.2, lx, ly, Math.hypot(dw, dh) * 0.7);
      gr.addColorStop(0, "rgba(10,6,40,0)"); gr.addColorStop(1, "rgba(10,6,40,0.55)"); ctx.globalCompositeOperation = "source-over"; ctx.globalAlpha = o.velvet; ctx.fillStyle = gr; ctx.fillRect(dx, dy, dw, dh); }
    if (o.dither !== false && ditherTiles()) {                                               // +-1/255 of blue noise, so gradients survive the encode
      ctx.globalAlpha = 1; ctx.globalCompositeOperation = "difference"; ctx.fillStyle = ctx.createPattern(ditherB, "repeat"); ctx.fillRect(dx, dy, dw, dh);
      ctx.globalCompositeOperation = "lighter"; ctx.fillStyle = ctx.createPattern(ditherA, "repeat"); ctx.fillRect(dx, dy, dw, dh); }
    ctx.restore();
  };
})();
