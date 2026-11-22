/* The automatic checks before each stop (fix prompt section 9), run inside 00_the_night.html?capture&w=640&h=360.
   _build/check_night.sh evaluates this file, then calls AIAYN_CHECK.part(name) for each part and AIAYN_CHECK.report().
   Frames are 24 fps; frame 0 = bar 1. Checks that need later phases report "pending" instead of passing. */
(() => {
  const A = AIAYN, N = window.NIGHT, c = document.getElementById("c"), fps = 24, R = {};
  const small = document.createElement("canvas"); small.width = 64; small.height = 36; const sg = small.getContext("2d", { willReadFrequently: true });
  const lum = (t) => { A.renderAt(t); sg.drawImage(c, 0, 0, 64, 36); const d = sg.getImageData(0, 0, 64, 36).data; let s = 0;
    for (let i = 0; i < d.length; i += 4) s += 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; return s / (d.length / 4) / 255; };
  const frameOf = (s) => Math.round(s * fps);
  // light law: rises in frame-mean luminance against note onsets. Returns the lag (frames) at which they line up best: >0 = light after the note
  const lightLaw = (track, f0, f1) => { const L = []; for (let f = f0 - 1; f <= f1; f++) L.push(lum(f / fps));
    const D = L.slice(1).map((v, i) => Math.max(0, v - L[i])), on = new Set(A.notes(track, f0 / fps, f1 / fps).map((n) => Math.ceil(n[0] * fps - 1e-6)));
    const score = (lag) => { let s = 0; D.forEach((v, i) => { if (on.has(f0 + i - lag)) s += v; }); return s; };
    const lags = [-4, -3, -2, -1, 0, 1, 2, 3, 4].map((g) => [g, score(g)]); lags.sort((a, b) => b[1] - a[1]);
    return { bestLag: lags[0][0], scores: Object.fromEntries(lags.map(([g, s]) => [g, +s.toFixed(4)])), onsets: on.size }; };
  const parts = {
    guard(k) { const cuts = [-NIGHT.PRE, ...[9, 17, 25, 33, 37, 41, 45, 51, 63].map((b) => A.secAtBar(b)), A.secAtBar(72) + 5];   // every eighth note of the film, in ten slices
      if (k == 0) { A.guardHits.length = 0; R.guard = { frames: 0 }; } let n = 0;
      for (let t = cuts[k]; t < cuts[+k + 1]; t += 60 / 128 / 2) { A.renderAt(t); n++; }
      R.guard.frames += n; R.guard.hits = A.guardHits.slice(); R.guard.pass = A.guardHits.length === 0; },
    light1() { const c1 = lightLaw("kick", frameOf(A.secAtBar(21)), frameOf(A.secAtBar(24)) - 1); R.lightLaw1 = { ...c1, pass: Math.abs(c1.bestLag) <= 1 }; },
    light2() { const c2 = lightLaw("kick", frameOf(A.secAtBar(37)), frameOf(A.secAtBar(40)) - 1); R.lightLaw2 = { ...c2, pass: c2.bestLag === -3 }; },
    blink() { const end = frameOf(A.secAtBar(72) + 5); const edges = []; let prev = A.blink(-NIGHT.PRE);
      for (let f = -144; f <= end; f++) { const b = A.blink(f / fps); if (b && !prev) edges.push(f); prev = b; }
      const gaps = edges.slice(1).map((e, i) => e - edges[i]), odd = gaps.map((g, i) => [edges[i], g]).filter(([, g]) => g !== 22 && g !== 23);
      const slide = edges.filter((e) => e >= frameOf(A.secAtBar(67)) && e < frameOf(A.secAtBar(72))), sg2 = slide.slice(1).map((e, i) => e - slide[i]);
      R.blink = { meanPeriod: +(gaps.filter((g) => g < 30).reduce((a, b) => a + b, 0) / gaps.filter((g) => g < 30).length).toFixed(3), irregular: odd,
        slideMean: +(sg2.reduce((a, b) => a + b, 0) / sg2.length).toFixed(3), missedAtFrame: odd.length === 1 ? odd[0][0] + 22 : null,
        pass: odd.length === 1 && odd[0][1] >= 44 && odd[0][1] <= 46 && Math.abs(odd[0][0] + 22.5 - 2256) <= 23 }; },
    furnace() { const f0 = frameOf(A.secAtBar(29)), f1 = frameOf(A.secAtBar(32)) - 1; let best = [f0, -1]; const L = [];
      for (let f = f0; f <= f1; f++) { const v = lum(f / fps); L.push(v); if (v > best[1]) best = [f, v]; }
      const word0 = Math.ceil((A.secAtBar(29.125)) * fps) - f0, rest = Math.max(...L.slice(word0));   // the margin: the downbeat against every frame after the first word
      R.furnace = { hottestFrame: best[0], bar29Frame: f0, hottest: +best[1].toFixed(4), hottestAfterWord0: +rest.toFixed(4), margin: +(best[1] / rest).toFixed(3), pass: best[0] - f0 <= 1 && best[1] / rest > 1.15 }; },
    softmax() { N.FAILS.length = 0; for (let f = frameOf(A.secAtBar(27)); f < frameOf(A.secAtBar(29)); f++) A.renderAt(f / fps); R.softmax = { fails: N.FAILS.slice(), pass: N.FAILS.length === 0 }; },
    format() { const at = (f) => { A.renderAt(f / fps); const p = N.picture(); return p.w * p.h; }, box = at(359), open = at(371), back = at(2391), before = at(2390);
      R.format = { box, open, ratio: +(open / box).toFixed(4), before2391: +(before / box).toFixed(4), at2391: +(back / box).toFixed(4), pass: Math.abs(open / box - 4 / 3) < 0.002 && back === box && before > box }; },
    tiles() { A._tileUsers.clear(); for (const b of [3.5, 7, 12, 18, 22, 27.5]) A.renderAt(A.secAtBar(b)); const need = ["INTRO", "VERSE 1", "PRE-CHORUS"];   // the floor scenes (chorus 1 is the rose window since phase 2: no tiles)
      R.tiles = { users: [...A._tileUsers], pass: need.every((s) => A._tileUsers.has(s)) }; },
    slide() { A.renderAt(3309 / fps); const sl = N.slide(), frac = sl.n / sl.total, st = N.stage(); A.renderAt(3310 / fps);
      const [hx, hy] = sl.head, px = c.getContext("2d").getImageData(Math.round(hx), Math.round(hy), 1, 1).data, lit = (px[0] + px[1] + px[2]) / 3;
      R.slide = { covered: +(frac * 100).toFixed(2), headAt: [Math.round(hx), Math.round(hy)], cursorPixelAt3310: lit, inCentreThird: Math.abs(hx - c.width / 2) < c.width / 6, pass: Math.abs(frac - 0.34) <= 0.005 && lit > 200 }; },
    centre(k) { const cuts = [0, 600, 1100, 1600, 2000, 2400, 3430]; if (k == 0) R.centre = { checked: 0, off: {} };   // the slot, the hands, the door handle: inside the centre third of the 16:9 stage?
      for (let f = cuts[k]; f < cuts[+k + 1]; f += 4) { A.renderAt(f / fps); for (const [kind, x, , scene] of N.marks()) { R.centre.checked++; if (Math.abs(x - c.width / 2) > c.width / 6) {
        const key = `${scene} · ${kind}`, o = R.centre.off[key] || (R.centre.off[key] = { from: f, to: f, n: 0 }); o.to = f; o.n++; } } }
      R.centre.pass = Object.keys(R.centre.off).length === 0; },
    dream() { const off = []; for (let f = 2391; f <= 3309; f += 3) { const t = f / fps, b = A.barAt(t + 1e-6).bar, s = N.sceneAt(t, b); if (N.dreamFor(s[1], b, t)) off.push(f); }
      const on = []; for (let f = 0; f < 2391; f += 6) { const t = f / fps, b = A.barAt(t + 1e-6).bar, s = N.sceneAt(t, b); if (!N.dreamFor(s[1], b, t) && !(b >= 20.75 && b < 21)) on.push(f); }
      R.dream = { dreamedAfterLightsOn: off, undreamedBefore: on, pass: off.length === 0 && on.length === 0 }; },
  };
  window.AIAYN_CHECK = { part: (k) => { const t0 = performance.now(), [name, arg] = k.split(":"); parts[name](arg); return `${k} ${Math.round(performance.now() - t0)} ms`; },
    report: () => JSON.stringify({ ...R, notes: { centreThird: "the robot hand's entrance from frame right (bars 33-34, fix prompt) is checked once it is placed", art: "manifest complete; skin over data: rose panes, crystal grains, pools" } }, null, 1) };
  return Object.keys(parts).join(" ");
})();
