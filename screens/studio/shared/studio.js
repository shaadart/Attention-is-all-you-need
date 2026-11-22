/* ==========================================================================
   AIAYN Studio Engine — Shared Transport, Audio Sync, WebAudio Fallback,
   24fps Frame/Bar Resolver, OBS Capture Mode, and Blender/PNG Exporters.
   ========================================================================== */
(function (global) {
  "use strict";

  const FPS = 24;

  function qs() {
    return new URLSearchParams(global.location.search);
  }

  function pad2(n) {
    return String(Math.floor(n)).padStart(2, "0");
  }

  function formatTC(sec) {
    const s = Math.max(0, sec);
    const m = Math.floor(s / 60);
    const r = s - m * 60;
    const whole = Math.floor(r);
    const fr = Math.floor((r - whole) * FPS);
    return `${pad2(m)}:${pad2(whole)}:${pad2(fr)}`;
  }

  function formatSec(sec) {
    const s = Math.max(0, sec);
    const m = Math.floor(s / 60);
    const r = (s - m * 60).toFixed(2).padStart(5, "0");
    return `${m}:${r}`;
  }

  function secToBarBeat(sec, trackId) {
    const timings = global.AIAYN_TIMINGS;
    if (!timings || !timings.tracks || !timings.tracks[String(trackId)]) {
      const beat = sec * (128 / 60);
      return { bar: Math.floor(beat / 4) + 1, beat: Math.floor(beat % 4) + 1, num: 4, bpm: 128 };
    }
    const tr = timings.tracks[String(trackId)];
    const bars = tr.bars;
    let cur = bars[0];
    let next = bars[1] || { sec: cur.sec + 1.875 };
    for (let i = 0; i < bars.length; i++) {
      if (bars[i].sec <= sec + 1e-4) {
        cur = bars[i];
        next = bars[i + 1] || { sec: cur.sec + (cur.num * 60) / 128 };
      } else {
        break;
      }
    }
    const dur = Math.max(0.05, next.sec - cur.sec);
    const frac = Math.max(0, Math.min(0.999, (sec - cur.sec) / dur));
    const beat = Math.floor(frac * cur.num) + 1;
    let bpm = tr.bpm_nominal || 128;
    for (const tp of tr.tempos) {
      if (tp.sec <= sec + 1e-4) bpm = tp.bpm;
    }
    return { bar: cur.bar, beat, num: cur.num, bpm: Math.round(bpm * 10) / 10, barFrac: frac };
  }

  /* Built-in minimal WebAudio trilogy synth (A3 220Hz + A1 55Hz drone, mechanical bead/key click, projector click) */
  class SynthVoice {
    constructor() {
      this.ctx = null;
      this.droneGain = null;
      this.droneOn = false;
    }
    ensure() {
      if (!this.ctx) {
        const AC = global.AudioContext || global.webkitAudioContext;
        if (!AC) return null;
        this.ctx = new AC();
      }
      if (this.ctx.state === "suspended") this.ctx.resume().catch(() => {});
      return this.ctx;
    }
    beep(freq = 880, dur = 0.06, gain = 0.06, type = "square") {
      const ctx = this.ensure();
      if (!ctx) return;
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.type = type;
      o.frequency.value = freq;
      g.gain.setValueAtTime(gain, ctx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + dur);
      o.connect(g).connect(ctx.destination);
      o.start();
      o.stop(ctx.currentTime + dur + 0.01);
    }
    click(vel = 0.7, pitch = 1760) {
      const ctx = this.ensure();
      if (!ctx) return;
      const t = ctx.currentTime;
      const o = ctx.createOscillator();
      const g = ctx.createGain();
      o.type = "triangle";
      o.frequency.setValueAtTime(pitch, t);
      o.frequency.exponentialRampToValueAtTime(220, t + 0.018);
      g.gain.setValueAtTime(0.055 * vel, t);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.022);
      o.connect(g).connect(ctx.destination);
      o.start(t);
      o.stop(t + 0.026);
    }
    setDrone(on, level = 0.032) {
      if (on === this.droneOn) return;
      const ctx = this.ensure();
      if (!ctx) return;
      if (on) {
        const g = ctx.createGain();
        g.gain.setValueAtTime(0.0001, ctx.currentTime);
        g.gain.linearRampToValueAtTime(level, ctx.currentTime + 0.4);
        const o1 = ctx.createOscillator(); o1.type = "sine"; o1.frequency.value = 55;   // A1 sub
        const o2 = ctx.createOscillator(); o2.type = "sine"; o2.frequency.value = 220;  // A3 AI_drone_A
        const o3 = ctx.createOscillator(); o3.type = "triangle"; o3.frequency.value = 440;
        const g3 = ctx.createGain(); g3.gain.value = 0.16;
        o1.connect(g); o2.connect(g); o3.connect(g3).connect(g);
        g.connect(ctx.destination);
        o1.start(); o2.start(); o3.start();
        this._droneNodes = [o1, o2, o3, g];
        this.droneGain = g;
        this.droneOn = true;
      } else if (this._droneNodes) {
        const g = this.droneGain;
        const nodes = this._droneNodes;
        try {
          g.gain.setTargetAtTime(0.0001, ctx.currentTime, 0.08);
          setTimeout(() => nodes.forEach((n) => { try { n.stop && n.stop(); n.disconnect(); } catch (_) {} }), 300);
        } catch (_) {}
        this._droneNodes = null;
        this.droneOn = false;
      }
    }
  }

  /* Unified Transport Controller: syncs animation loop to real WAV or internal high-precision clock */
  class Transport {
    constructor(opts) {
      this.trackId = opts.trackId || 1;
      this.duration = opts.duration || 167.45;
      this.wavUrl = opts.wavUrl || null;
      this.onTick = opts.onTick || (() => {});
      this.onState = opts.onState || (() => {});
      this.time = opts.startTime || 0;
      this.playing = false;
      this.audio = null;
      this.audioReady = false;
      this.useAudio = false;
      this.muted = false;
      this.synth = new SynthVoice();
      this._raf = null;
      this._lastPerf = 0;

      if (this.wavUrl) {
        this._initAudio(this.wavUrl);
      }
    }

    _initAudio(url) {
      const a = new Audio();
      a.preload = "metadata";
      a.src = url;
      a.addEventListener("loadedmetadata", () => {
        this.audioReady = true;
        this.useAudio = true;
        if (isFinite(a.duration) && a.duration > 1) {
          this.duration = Math.max(this.duration, a.duration);
        }
        this.onState({ audioMode: "wav", ready: true });
      });
      a.addEventListener("error", () => {
        this.audioReady = false;
        this.useAudio = false;
        this.onState({ audioMode: "synth", ready: false });
      });
      a.addEventListener("ended", () => {
        if (this.time >= this.duration - 0.5) {
          this.pause();
        }
      });
      this.audio = a;
    }

    play() {
      if (this.playing) return;
      this.playing = true;
      this._lastPerf = performance.now();
      if (this.useAudio && this.audio) {
        try {
          this.audio.currentTime = Math.min(this.time, Math.max(0, (this.audio.duration || this.duration) - 0.05));
          this.audio.muted = this.muted;
          this.audio.play().catch(() => {
            this.useAudio = false;
            this.onState({ audioMode: "synth", ready: false });
          });
        } catch (_) {
          this.useAudio = false;
        }
      }
      this.onState({ playing: true, audioMode: this.useAudio ? "wav" : "synth" });
      this._loop();
    }

    pause() {
      if (!this.playing) return;
      this.playing = false;
      if (this._raf) cancelAnimationFrame(this._raf);
      if (this.audio) {
        try { this.audio.pause(); } catch (_) {}
      }
      this.synth.setDrone(false);
      this.onState({ playing: false });
    }

    toggle() {
      if (this.playing) this.pause(); else this.play();
    }

    seek(sec) {
      this.time = Math.max(0, Math.min(this.duration, sec));
      if (this.useAudio && this.audio && this.audioReady) {
        try {
          this.audio.currentTime = Math.min(this.time, Math.max(0, (this.audio.duration || this.duration) - 0.05));
        } catch (_) {}
      }
      this.onTick(this.time, 0, true);
    }

    setMuted(m) {
      this.muted = !!m;
      if (this.audio) this.audio.muted = this.muted;
      if (this.muted) this.synth.setDrone(false);
    }

    _loop() {
      if (!this.playing) return;
      const now = performance.now();
      const dt = Math.min(0.1, (now - this._lastPerf) / 1000);
      this._lastPerf = now;

      if (this.useAudio && this.audio && !this.audio.paused && !this.audio.ended) {
        this.time = this.audio.currentTime;
      } else {
        this.time += dt;
      }
      if (this.time >= this.duration) {
        this.time = this.duration;
        this.onTick(this.time, dt, false);
        this.pause();
        return;
      }
      this.onTick(this.time, dt, false);
      this._raf = requestAnimationFrame(() => this._loop());
    }
  }

  /* E9 · a guard against telling, the same list as screens/simulations/lib/aiayn.js (A.BANNED). In capture mode every string that
     reaches the screen, on a canvas or in the DOM, is checked; each match is logged once and kept in AIAYNStudio.guardHits. */
  const BANNED = [/#[0-9A-F]{6}\b/i, /\d+\s?K\b/, /\d+\s?mm\b/, /Notepad/i, /Windows/, /LOVE STORY/, /\bRULE\b/, /BIBLE/i, /NO HARDWARE/, /UNSTOPPABLE/i, /OMITTED/];
  const guardHits = [], guardSeen = new Set();
  const inCapture = () => document.body && document.body.classList.contains("capture-mode");
  function guard(text, where) {
    if (!text) return;
    for (const re of BANNED) if (re.test(text)) { const k = `${re} :: ${text}`;
      if (!guardSeen.has(k)) { guardSeen.add(k); guardHits.push({ re: String(re), text, where }); console.warn("telling on screen:", k); } }
  }
  function installGuard() {
    if (installGuard.done) return; installGuard.done = true;
    for (const m of ["fillText", "strokeText"]) { const orig = CanvasRenderingContext2D.prototype[m];
      CanvasRenderingContext2D.prototype[m] = function (text, ...rest) { if (inCapture()) guard(String(text), "canvas"); return orig.call(this, text, ...rest); }; }
    let queued = false;
    const scan = () => { queued = false; if (!inCapture()) return; const root = document.querySelector(".stage-viewport") || document.body;
      const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) { const el = n.parentElement; if (el && el.getClientRects().length) guard(n.nodeValue.trim(), "dom"); } };
    new MutationObserver(() => { if (!queued) { queued = true; setTimeout(scan, 500); } })
      .observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ["class"] });
    scan();
  }

  /* Capture mode + safe-zone toggles + exporters */
  function initStudioChrome(opts = {}) {
    const params = qs();
    const stageEl = opts.stageEl || document.querySelector(".stage-viewport");
    installGuard();

    const setCapture = (on, interactive = false) => {
      document.body.classList.toggle("capture-mode", !!on);
      document.body.classList.toggle("interactive-capture", !!on && interactive);
    };

    if (params.get("capture") === "1") {
      setCapture(true, false);
    }
    if (params.get("reels") === "1" && stageEl) {
      stageEl.classList.add("show-reels");
    }
    if (params.get("crt") === "1" && stageEl) {
      stageEl.classList.add("crt-on");
    }

    // Add hover exit pill for interactive capture mode
    let exitBtn = document.querySelector(".capture-exit-hint");
    if (!exitBtn) {
      exitBtn = document.createElement("button");
      exitBtn.className = "capture-exit-hint";
      exitBtn.type = "button";
      exitBtn.textContent = "ESC · EXIT OBS CAPTURE";
      exitBtn.onclick = () => setCapture(false, false);
      document.body.appendChild(exitBtn);
    }

    document.addEventListener("keydown", (e) => {
      if (e.target && (e.target.tagName === "INPUT" || e.target.tagName === "TEXTAREA" || e.target.isContentEditable)) return;
      if (e.key === "Escape" && document.body.classList.contains("capture-mode")) {
        setCapture(false, false);
      } else if (e.key.toLowerCase() === "c" && !e.ctrlKey && !e.metaKey && opts.allowCaptureHotkey !== false) {
        const next = !document.body.classList.contains("capture-mode");
        setCapture(next, true);
      } else if (e.key.toLowerCase() === "r" && !e.ctrlKey && !e.metaKey && stageEl) {
        stageEl.classList.toggle("show-reels");
      }
    });

    return { setCapture };
  }

  function downloadJSON(filename, obj) {
    const blob = new Blob([JSON.stringify(obj, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  }

  function downloadText(filename, text, mime = "text/plain") {
    const blob = new Blob([text], { type: mime });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = filename;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  }

  function downloadCanvasPNG(canvas, filename) {
    const a = document.createElement("a");
    a.href = canvas.toDataURL("image/png");
    a.download = filename;
    a.click();
  }

  global.AIAYNStudio = {
    FPS,
    qs,
    formatTC,
    formatSec,
    secToBarBeat,
    SynthVoice,
    Transport,
    initStudioChrome,
    downloadJSON,
    downloadText,
    downloadCanvasPNG,
    guardHits,
  };
})(window);
