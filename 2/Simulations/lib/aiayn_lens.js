/* AIAYN · the lens (2026-11-22): the p5.js layer of The Night. Instance mode, offscreen, on demand: the page's clock calls it and
   nothing here keeps time, so a frame rendered out of order (the capture driver) is the same frame.
   A.lens.layer(name, w, h)  a p5.Graphics the page draws into (its .drawingContext takes every AIAYN helper)
   A.lens.crt(job)           a camera close on a CRT: the framebuffer through beam, grille, glass and lens. Returns a canvas, or null
   A.lens.grade(job)         the sweep and the burst: vibrance, bloom, light leaks, shockwaves, heat, the flash. Returns a canvas, or null
   Without WebGL both return null and the page draws its plain 2D picture. p5 1.6.0 is vendored in lib/vendor (LGPL-2.1). */
(function () {
  const A = (window.AIAYN = window.AIAYN || {}), L = (A.lens = { p: null, gl: false, layers: {} });

  // one full-frame quad: p5's rect is the unit square, so aPosition is already 0..1
  const VERT = `attribute vec3 aPosition; void main() { vec4 p = vec4(aPosition, 1.0); p.xy = p.xy * 2.0 - 1.0; gl_Position = p; }`;
  const LIB = `precision highp float;
    vec3 lin(vec3 c) { return pow(max(c, 0.0), vec3(2.2)); }
    float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
      return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y); }
    float sdBox(vec2 p, vec2 b, float r) { vec2 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r; }
    vec3 film(vec3 x) { x *= 0.9; return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0); }`;

  // ------------------------------------------------------------------ the CRT, close. Units: q = framebuffer pixels; n = tube coordinates (y in -1..1)
  const CRT = LIB + `
    uniform sampler2D uFB, uPrev, uBlur;
    uniform vec2 uRes, uFBSize, uCenter, uDrift;
    uniform float uK, uTime, uFocus, uMacro, uRot;
    uniform vec3 uWall;
    vec3 fb(sampler2D s, vec2 q) { return lin(texture2D(s, q / uFBSize).rgb); }
    void main() {
      vec2 pix = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y), d = pix - 0.5 * uRes;
      float cr = cos(uRot), sr = sin(uRot); d = vec2(cr * d.x - sr * d.y, sr * d.x + cr * d.y);
      vec2 q = d / uK + uCenter, hf = 0.5 * uFBSize, n = (q - hf) / hf.y;
      float r2 = dot(n, n);
      vec2 nb = n * (1.0 + 0.045 * r2 + 0.012 * r2 * r2);              // the tube bulges toward the lens
      vec2 qs = nb * hf.y + hf;
      float aspect = uFBSize.x / uFBSize.y, edge = sdBox(nb, vec2(aspect, 1.0), 0.07);
      float focus = clamp(uFocus + uMacro * smoothstep(0.26, 0.5, abs(pix.y / uRes.y - 0.5)), 0.0, 1.0);
      vec3 col;
      if (edge < 0.0) {
        float row = floor(qs.y), fy = fract(qs.y), conv = 0.38 * n.x;
        vec3 beam = vec3(0.0);
        for (int k = -1; k <= 1; k++) {                                 // the beam: three rows, Gaussian, wider when brighter
          vec2 sp = vec2(qs.x, row + float(k) + 0.5);
          vec3 c = vec3(fb(uFB, sp + vec2(conv, 0.0)).r, fb(uFB, sp).g, fb(uFB, sp - vec2(conv, 0.0)).b);   // convergence drifts at the edges
          c = max(c, fb(uPrev, sp) * 0.34);                               // phosphor persistence: a fast scroll leaves light behind
          float sig = mix(0.24, 0.40, sqrt(dot(c, vec3(0.299, 0.587, 0.114)))), dy = fy - 0.5 - float(k);
          beam += c * exp(-0.5 * dy * dy / (sig * sig)) / (sig * 2.5066);
        }
        vec3 soft = fb(uFB, qs);
        col = mix(soft, beam, clamp((uK - 1.3) / 2.2, 0.0, 1.0));         // scanlines show once a line spans about two pixels
        float tx = fract(qs.x), gap = smoothstep(0.0, 0.17, tx) * smoothstep(1.0, 0.83, tx);   // aperture grille: one R G B triad per pixel, dark between triads
        vec3 m = vec3(exp(-pow((tx * 3.0 - 0.5) * 1.7, 2.0)), exp(-pow((tx * 3.0 - 1.5) * 1.7, 2.0)), exp(-pow((tx * 3.0 - 2.5) * 1.7, 2.0)));
        vec3 grille = mix(vec3(0.62 + 0.38 * gap) * 1.2, (0.2 + 0.8 * m) * (0.55 + 0.45 * gap) * 1.95, smoothstep(4.5, 7.5, uK));   // the stripes resolve at the 4K master
        col *= mix(vec3(1.0), grille, smoothstep(2.4, 3.6, uK));          // below three picture pixels per screen pixel the camera cannot see the grille
        col += lin(texture2D(uBlur, qs / uFBSize).rgb) * 0.32;           // halation inside the glass
        col *= 1.0 + 0.035 * exp(-pow((fract(qs.y / uFBSize.y - uTime * 0.11) - 0.5) * 7.0, 2.0));   // the roll bar a camera sees
        col *= (0.988 + 0.012 * sin(uTime * 45.9)) * (1.0 - 0.09 * r2);
        col = mix(col, lin(texture2D(uBlur, qs / uFBSize).rgb) * 0.92, focus);
        // the glass: its own black, the room's tubes mirrored in it, fingerprints and dust that only show in the glare
        vec2 g = nb - uDrift * 0.035; float refl = 0.0;
        for (int k = 0; k < 3; k++) { vec2 dd = (g - vec2(-0.82 + 0.82 * float(k), -0.9)) / vec2(0.3, 0.024); refl += exp(-dot(dd, dd) * 1.1); }
        refl = refl * 0.9 + 0.16 * smoothstep(0.5, -1.0, g.y) + 0.5 * exp(-pow((g.x * 0.55 + g.y * 0.85 + 0.25) / 0.42, 2.0));   // and the room, a broad sheen across the face
        float smudge = 0.45 + 0.55 * vnoise(g * 6.0 + 3.1) * vnoise(g * 17.0 + 1.7), dust = step(0.9982, hash(floor(g * 380.0)));
        col += vec3(0.80, 0.88, 0.86) * (refl * smudge * 0.055 + dust * (0.03 + refl * 0.35) + 0.009);
        col *= smoothstep(0.0, -0.035, edge) * 0.5 + 0.5;                // the face darkens into its rim
      } else {
        vec3 plastic = vec3(0.016, 0.017, 0.019) * (0.75 + 0.5 * vnoise(q * 0.9));
        float up = clamp(-nb.y / max(0.6, length(nb)), -1.0, 1.0), lip = exp(-edge * 55.0);
        col = plastic + vec3(0.11, 0.115, 0.11) * lip * max(0.0, up) - plastic * 0.6 * lip * max(0.0, -up);
        col += vec3(0.05) * exp(-pow((edge - 0.08) * 30.0, 2.0)) * max(0.0, up);   // the bezel's outer chamfer takes the tubes
        float outer = sdBox(nb, vec2(aspect + 0.26, 1.26), 0.12);
        if (outer > 0.0) col = lin(uWall) * (0.78 + 0.06 * vnoise(pix * 0.004)) * (1.0 - 0.45 * exp(-outer * 10.0));
      }
      col *= 1.0 - 0.34 * pow(length(d / uRes) * 1.25, 2.2);              // the lens's own falloff
      gl_FragColor = vec4(pow(film(col * 1.08), vec3(1.0 / 2.2)), 1.0);
    }`;

  // ------------------------------------------------------------------ the grade: the plate (2D, the page's) through a dream lens. Units: px of the picture
  const GRADE = LIB + `
    uniform sampler2D uPlate, uBloom;
    uniform vec2 uRes;
    uniform float uTime, uU, uFlash, uSat, uVib, uBloomAmt, uLeak, uWarm;
    uniform vec4 uB[12];     // bursts: x, y, age (s), strength (0 = none)
    uniform vec4 uHeat[3];   // fires: x, y, radius, amount
    void main() {
      vec2 pix = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y), off = vec2(0.0); float ring = 0.0;
      for (int i = 0; i < 12; i++) { vec4 b = uB[i]; if (b.w <= 0.0) continue;
        vec2 dv = pix - b.xy; float dist = length(dv) + 0.001, x = (dist - b.z * 900.0 * uU) / (30.0 * uU), env = exp(-b.z * 2.3) * b.w;
        off += dv / dist * x * exp(-x * x) * env * 18.0 * uU;               // a travelling lens: pushes ahead of the front, pulls behind it
        ring += exp(-x * x * 2.0) * env; }
      for (int i = 0; i < 3; i++) { vec4 h = uHeat[i]; if (h.w <= 0.0) continue; vec2 dv = pix - h.xy; float f = exp(-dot(dv, dv) / (h.z * h.z)) * h.w;
        off += vec2(sin(pix.y / uU * 0.08 + uTime * 9.0 + float(i) * 2.1), cos(pix.x / uU * 0.06 + uTime * 7.0)) * f * 2.6 * uU; }
      vec2 uv = (pix - off) / uRes, ca = off / uRes * 0.4 + (pix / uRes - 0.5) * 0.0018;
      vec3 c = lin(vec3(texture2D(uPlate, uv + ca).r, texture2D(uPlate, uv).g, texture2D(uPlate, uv - ca).b));
      vec3 bl = lin(texture2D(uBloom, pix / uRes).rgb);
      c += max(bl - 0.56, 0.0) * uBloomAmt * 1.7 * vec3(1.06, 0.92, 0.8) + bl * 0.03 * uBloomAmt;   // only highlights bloom; a thin veil of halation over all
      c += vec3(1.0, 0.82, 0.55) * ring * 0.16;
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722)), s = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
      c = max(mix(vec3(l), c, uSat * (1.0 + uVib * (1.0 - clamp(s * 3.0, 0.0, 1.0)))), 0.0);   // vibrance lifts the quiet colours most
      c += (1.0 - smoothstep(0.0, 0.22, l)) * vec3(-0.004, 0.0, 0.022) + smoothstep(0.25, 0.9, l) * vec3(0.028, 0.008, -0.02) * uWarm;   // night in the shadows, gold in the light
      vec2 p = pix / uRes;
      float k1 = exp(-dot((p - vec2(0.02 + 0.07 * sin(uTime * 0.21), 0.22 + 0.12 * sin(uTime * 0.13))) / vec2(0.32, 0.55), (p - vec2(0.02 + 0.07 * sin(uTime * 0.21), 0.22 + 0.12 * sin(uTime * 0.13))) / vec2(0.32, 0.55)));
      float k2 = exp(-dot((p - vec2(1.0 - 0.06 * sin(uTime * 0.17 + 1.0), 0.84)) / vec2(0.36, 0.4), (p - vec2(1.0 - 0.06 * sin(uTime * 0.17 + 1.0), 0.84)) / vec2(0.36, 0.4)));
      c += (vec3(1.0, 0.42, 0.2) * k1 * 0.09 + vec3(0.95, 0.3, 0.62) * k2 * 0.06) * uLeak;   // light leaks, drifting
      c *= 1.0 - 0.42 * pow(length((p - 0.5) * vec2(1.0, 0.86)) * 1.32, 2.4);
      c = mix(c, vec3(1.0, 0.96, 0.88) * 1.6, clamp(uFlash, 0.0, 0.92));
      gl_FragColor = vec4(pow(film(c * 1.02), vec3(1.0 / 2.2)), 1.0);
    }`;

  // ------------------------------------------------------------------ the dream lens (chorus 1, the lift): the plate is a plane in front of a camera.
  // It can tilt (uE1, uE2, uN: its axes; uF: focal length in px); depth gives the blur; light streams from uRayC through what is bright;
  // shadows lean to uLo, highlights to uHi. The plate is the page's own 2D drawing, so every number on it is still the page's.
  const DREAM = LIB + `
    uniform sampler2D uPlate, uBlur;
    uniform vec2 uRes, uPlateRes, uRayC;
    uniform vec3 uE1, uE2, uN, uLo, uHi;
    uniform vec4 uFlash;
    uniform float uF, uTime, uFocus, uDof, uDofY, uRays, uRayTh, uRayLen, uBloom, uBloomTh, uSat, uVib, uTone, uVig, uCA, uExpo;
    float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }
    void main() {
      vec2 pix = vec2(gl_FragCoord.x, uRes.y - gl_FragCoord.y);
      vec3 d = vec3(pix - 0.5 * uRes, uF), P0 = vec3(0.0, 0.0, uF);
      float tt = dot(uN, P0) / dot(uN, d); vec3 X = d * tt - P0;               // where this pixel's ray meets the tilted plate
      vec2 uv = (vec2(dot(X, uE1), dot(X, uE2)) + 0.5 * uPlateRes) / uPlateRes;
      float depth = tt, yy = abs(pix.y / uRes.y - 0.5) * 2.0;
      float coc = clamp(abs(depth - uFocus) * uDof + uDofY * yy * yy, 0.0, 1.0);
      vec2 ca = (pix / uRes - 0.5) * uCA * (0.4 + coc);
      vec3 sharp = lin(vec3(texture2D(uPlate, uv + ca).r, texture2D(uPlate, uv).g, texture2D(uPlate, uv - ca).b));
      vec3 soft = lin(texture2D(uBlur, uv).rgb), c = mix(sharp, soft, smoothstep(0.0, 1.0, coc));
      c += max(soft - uBloomTh, 0.0) * uBloom + soft * 0.035 * uBloom;           // bloom, and a veil of halation
      vec2 rp = uv, rd = (uRayC / uPlateRes - uv) * uRayLen / 24.0; float w = 1.0; vec3 rays = vec3(0.0);
      for (int k = 0; k < 24; k++) { rp += rd; rays += max(lin(texture2D(uBlur, rp).rgb) - uRayTh, 0.0) * w; w *= 0.93; }
      c += rays * uRays / 10.0;                                                  // light through the bright parts, toward the eye
      c *= uExpo;
      float l = luma(c), s = max(c.r, max(c.g, c.b)) - min(c.r, min(c.g, c.b));
      c = max(mix(vec3(l), c, uSat * (1.0 + uVib * (1.0 - clamp(s * 3.0, 0.0, 1.0)))), 0.0);
      vec3 tint = mix(uLo, uHi, smoothstep(0.02, 0.6, l)); c = mix(c, c * tint / max(luma(tint), 0.001), uTone);   // split tone, luminance kept
      c += uLo * 0.012;                                                          // velvet: the blacks are coloured, never dead
      c = mix(c, uFlash.rgb * 1.5, clamp(uFlash.a, 0.0, 0.9));
      c *= 1.0 - uVig * pow(length((pix / uRes - 0.5) * vec2(1.0, 0.86)) * 1.3, 2.4);
      gl_FragColor = vec4(pow(film(c), vec3(1.0 / 2.2)), 1.0);
    }`;

  L.ready = new Promise((res) => {
    if (!window.p5) { console.warn("lens: p5 missing"); return res(null); }
    p5.disableFriendlyErrors = true;
    const holder = document.createElement("div"); holder.style.display = "none"; document.body.appendChild(holder);
    new p5((p) => {
      p.setup = () => { p.pixelDensity(1);
        try { p.createCanvas(16, 16, p.WEBGL); L.crtSh = p.createShader(VERT, CRT); L.gradeSh = p.createShader(VERT, GRADE); L.dreamSh = p.createShader(VERT, DREAM); L.gl = true; }
        catch (e) { console.warn("lens: no WebGL, 2D fallback", e); p.createCanvas(16, 16); }
        p.noLoop(); p.noiseSeed(4417); L.p = p; res(p); };
      p.draw = () => { if (L._job) L._job(p); };
    }, holder);
  });
  L.layer = (name, w, h) => { w = Math.max(1, Math.round(w)); h = Math.max(1, Math.round(h)); let g = L.layers[name];
    if (!g || g.width !== w || g.height !== h) { if (g) g.remove(); g = L.p.createGraphics(w, h); g.pixelDensity(1); L.layers[name] = g; } return g; };
  const run = (w, h, fn) => { const p = L.p; w = Math.round(w); h = Math.round(h); if (p.width !== w || p.height !== h) p.resizeCanvas(w, h, true);
    L._job = fn; p.redraw(); L._job = null; return p.canvas; };
  const pass = (sh, w, h, uni) => run(w, h, (p) => { p.clear(); p.noStroke(); p.shader(sh); for (const k in uni) sh.setUniform(k, uni[k]); p.rect(0, 0, w, h); });
  // job: { w, h, fb, prev, blur (p5.Graphics), k, center [x, y], t, focus, macro, drift [x, y], rot, wall [r, g, b] }
  L.crt = (j) => !L.gl ? null : pass(L.crtSh, j.w, j.h, { uFB: j.fb, uPrev: j.prev, uBlur: j.blur, uRes: [j.w, j.h], uFBSize: [j.fb.width, j.fb.height],
    uCenter: j.center, uK: j.k, uTime: j.t, uFocus: j.focus || 0, uMacro: j.macro || 0, uDrift: j.drift || [0, 0], uRot: j.rot || 0, uWall: j.wall || [0.79, 0.81, 0.78] });
  // job: { w, h, plate, bloom (p5.Graphics), t, u, flash, sat, vib, bloomAmt, leak, warm, bursts [[x, y, age, strength] x <=12], heat [[x, y, r, amt] x <=3] }
  L.grade = (j) => { if (!L.gl) return null; const B = new Array(48).fill(0), Hh = new Array(12).fill(0);
    (j.bursts || []).slice(0, 12).forEach((b, i) => b.forEach((v, k) => (B[i * 4 + k] = v))); (j.heat || []).slice(0, 3).forEach((b, i) => b.forEach((v, k) => (Hh[i * 4 + k] = v)));
    return pass(L.gradeSh, j.w, j.h, { uPlate: j.plate, uBloom: j.bloom, uRes: [j.w, j.h], uTime: j.t, uU: j.u, uFlash: j.flash || 0, uSat: j.sat ?? 1.3,
      uVib: j.vib ?? 0.5, uBloomAmt: j.bloomAmt ?? 1, uLeak: j.leak ?? 1, uWarm: j.warm ?? 1, uB: B, uHeat: Hh }); };
  // the plate's axes after a tilt: ax about the horizontal axis (top away), ay about the vertical (right away)
  L.tilt = (ax = 0, ay = 0) => { const cx = Math.cos(ax), sx = Math.sin(ax), cy = Math.cos(ay), sy = Math.sin(ay);
    return { e1: [cy, 0, -sy], e2: [sy * sx, cx, cy * sx], n: [sy * cx, -sx, cy * cx] }; };
  // job: { w, h, plate, blur, t, ax, ay, f, focus, dof, dofY, rayC [x, y] (plate px), rays, rayTh, rayLen, bloom, bloomTh, sat, vib, lo, hi, tone, vig, ca, expo, flash [r, g, b, a] }
  L.dream = (j) => { if (!L.gl) return null; const T = L.tilt(j.ax || 0, j.ay || 0);
    return pass(L.dreamSh, j.w, j.h, { uPlate: j.plate, uBlur: j.blur, uRes: [j.w, j.h], uPlateRes: [j.plate.width, j.plate.height], uE1: T.e1, uE2: T.e2, uN: T.n,
      uF: j.f || j.h * 1.3, uTime: j.t, uFocus: j.focus ?? 1, uDof: j.dof || 0, uDofY: j.dofY || 0, uRayC: j.rayC || [j.plate.width / 2, 0], uRays: j.rays || 0,
      uRayTh: j.rayTh ?? 0.35, uRayLen: j.rayLen ?? 0.5, uBloom: j.bloom ?? 1, uBloomTh: j.bloomTh ?? 0.5, uSat: j.sat ?? 1.15, uVib: j.vib ?? 0.4,
      uLo: j.lo || [0.3, 0.3, 0.6], uHi: j.hi || [1, 0.9, 0.75], uTone: j.tone ?? 0.3, uVig: j.vig ?? 0.4, uCA: j.ca ?? 0.003, uExpo: j.expo ?? 1, uFlash: j.flash || [1, 1, 1, 0] }); };
})();
