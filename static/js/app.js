const canvas = document.getElementById("sky-canvas");
const ctx = canvas.getContext("2d");

let rockets = [];
let sparks = [];
let smoke = [];
let lanterns = [];
let bgStars = [];
let galaxyStars = [];
let heartParticles = [];
let shootingStars = [];
let skyline = [];
let fireflies = [];
let allWishes = [];
let orbitItems = [];
let activeFilter = "Todas";
let audioCtx = null;
let audioEnabled = true;
let pointerHoldTimer = null;
let toastTimer = null;
let salvoTimers = [];
let lastStarSpawn = 0;

function initGalaxyAndHeart() {
  const arms = 5;
  galaxyStars = Array.from({ length: 560 }, (_, i) => {
    const isCore = i < 100;
    const arm = i % arms;
    const radius = isCore
      ? Math.pow(Math.random(), 2.0) * 0.24
      : 0.12 + Math.pow(Math.random(), 0.74) * 0.94;
    const angle = radius * 6.8 + (arm * Math.PI * 2) / arms + (Math.random() - 0.5) * (0.34 + radius * 0.55);
    const palette = isCore
      ? ["#fff8e2", "#ffe4a3", "#ffd166"]
      : i % 6 === 0
        ? ["#8be9ff", "#bde8ff"]
        : i % 4 === 0
          ? ["#ffb3dc", "#ff7aa8"]
          : i % 3 === 0
            ? ["#c59bff", "#9c78ff"]
            : ["#f6efe4", "#ffe8b8"];
    return {
      dist: radius,
      angle,
      speed: 0.00012 + (1 - Math.min(radius, 1)) * 0.00024,
      size: isCore ? 0.85 + Math.random() * 1.8 : 0.55 + Math.random() * 1.55,
      color: palette[Math.floor(Math.random() * palette.length)],
      alpha: isCore ? 0.5 + Math.random() * 0.45 : 0.18 + Math.random() * 0.62,
      twinklePhase: Math.random() * Math.PI * 2,
      isDust: !isCore && i % 5 === 0,
    };
  });

  heartParticles = Array.from({ length: 140 }, () => {
    const t = Math.random() * Math.PI * 2;
    const scale = Math.pow(Math.random(), 0.55);
    const hx = 16 * Math.pow(Math.sin(t), 3);
    const hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
    return {
      x: hx * scale * 4.8,
      y: hy * scale * 4.8,
      phase: Math.random() * Math.PI * 2,
      size: 0.95 + Math.random() * 1.9,
      color: Math.random() < 0.62 ? "#ff7aa8" : Math.random() < 0.85 ? "#ffc8e5" : "#ffe29a",
    };
  });
}

function buildSkyline(w, h) {
  const horizonY = h * 0.88;
  skyline = [];
  let x = 0;
  while (x < w + 60) {
    const bw = 28 + Math.random() * 54;
    const bh = 28 + Math.random() * 108;
    const windows = [];
    for (let wy = horizonY - bh + 10; wy < horizonY - 12; wy += 12) {
      for (let wx = x + 6; wx < x + bw - 8; wx += 10) {
        if (Math.random() < 0.34) windows.push({ wx, wy, warm: Math.random() > 0.25 });
      }
    }
    skyline.push({ x, y: horizonY - bh, w: bw, h: bh, windows });
    x += bw - 2;
  }
}

function initFireflies(w, h) {
  const horizonY = h * 0.88;
  const count = w < 768 ? 20 : 42;
  fireflies = Array.from({ length: count }, () => ({
    x: Math.random() * w,
    y: h * 0.3 + Math.random() * Math.max(80, horizonY - h * 0.32),
    vx: (Math.random() - 0.5) * 0.32,
    vy: (Math.random() - 0.5) * 0.22,
    angle: Math.random() * Math.PI * 2,
    turnSpeed: (Math.random() - 0.5) * 0.04,
    phase: Math.random() * Math.PI * 2,
    pulseSpeed: 0.0022 + Math.random() * 0.003,
    warm: Math.random() < 0.82,
  }));
}

function resize() {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const w = window.innerWidth;
  const h = window.innerHeight;
  canvas.width = Math.floor(w * dpr);
  canvas.height = Math.floor(h * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  if (!bgStars.length) {
    bgStars = Array.from({ length: 170 }, () => ({
      x: Math.random() * w,
      y: Math.random() * (h * 0.82),
      r: Math.random() * 1.5 + 0.35,
      a: Math.random() * Math.PI * 2,
      s: Math.random() * 0.025 + 0.006,
    }));
  }
  buildSkyline(w, h);
  initFireflies(w, h);
}

initGalaxyAndHeart();
window.addEventListener("resize", resize);
resize();

function ensureAudio() {
  if (!audioEnabled) return null;
  const AC = window.AudioContext || window.webkitAudioContext;
  if (!AC) return null;
  audioCtx = audioCtx || new AC();
  if (audioCtx.state === "suspended") audioCtx.resume().catch(() => {});
  return audioCtx;
}

function playCrackle() {
  const ac = ensureAudio();
  if (!ac) return;
  try {
    const len = Math.floor(ac.sampleRate * 0.2);
    const buf = ac.createBuffer(1, len, ac.sampleRate);
    const ch = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      const env = Math.pow(1 - i / len, 2.2);
      ch[i] = (Math.random() * 2 - 1) * env * (Math.random() > 0.72 ? 1 : 0.15);
    }
    const src = ac.createBufferSource();
    src.buffer = buf;
    const filter = ac.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = 2400;
    const gain = ac.createGain();
    gain.gain.value = 0.09;
    src.connect(filter);
    filter.connect(gain);
    gain.connect(ac.destination);
    src.start();
  } catch (_) {}
}

function randomShape() {
  const shapes = ["chrysanthemum", "heart", "star", "ring"];
  return shapes[Math.floor(Math.random() * shapes.length)];
}

function launchRocket(targetX = Math.random() * window.innerWidth, style = null) {
  const w = Math.max(320, window.innerWidth);
  const h = Math.max(320, window.innerHeight);
  const palettes = [
    ["#ffd166", "#ff6ea8", "#fff3b0"],
    ["#ff6ea8", "#ffb3dc", "#b46cff"],
    ["#b46cff", "#e0aaff", "#7be7ff"],
    ["#7be7ff", "#ffd166", "#ff6ea8"],
  ];
  rockets.push({
    x: Math.max(30, Math.min(w - 30, targetX)),
    y: h * 0.88,
    vx: (Math.random() - 0.5) * 1.2,
    vy: -(Math.random() * 3.4 + 9.2),
    targetY: h * (0.18 + Math.random() * 0.28),
    palette: palettes[Math.floor(Math.random() * palettes.length)],
    style: style || randomShape(),
    age: 0,
  });
}

function shapeVelocity(i, count, style) {
  const t = (Math.PI * 2 * i) / count;
  if (style === "heart") {
    const hx = 16 * Math.pow(Math.sin(t), 3);
    const hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
    return { vx: hx * 0.26, vy: hy * 0.26, gravity: 0.024, drag: 0.972, star: i % 8 === 0 };
  }
  if (style === "star") {
    const arm = i % 10;
    const radius = arm % 2 === 0 ? 5.8 : 2.3;
    const angle = (Math.PI * 2 * arm) / 10 - Math.PI / 2 + Math.floor(i / 10) * 0.04;
    return { vx: Math.cos(angle) * radius, vy: Math.sin(angle) * radius, gravity: 0.028, drag: 0.974, star: true };
  }
  if (style === "ring") {
    const r = i % 3 === 0 ? 2.2 : 5.0;
    return { vx: Math.cos(t) * r, vy: Math.sin(t) * r, gravity: 0.034, drag: 0.975, star: i % 6 === 0 };
  }
  const spd = Math.random() * 5.1 + 1.5;
  return { vx: Math.cos(t) * spd, vy: Math.sin(t) * spd, gravity: 0.072, drag: 0.984, star: i % 7 === 0 };
}

function explode(x, y, palette, style = "chrysanthemum") {
  playCrackle();
  const colors = Array.isArray(palette) ? palette : ["#ffd166", "#ff6ea8", "#b46cff"];
  const count = style === "heart" ? 90 : 78;
  for (let i = 0; i < count; i++) {
    const v = shapeVelocity(i, count, style);
    sparks.push({
      x,
      y,
      prevX: x,
      prevY: y,
      vx: v.vx,
      vy: v.vy,
      gravity: v.gravity,
      drag: v.drag,
      alpha: 1,
      decay: 0.012 + Math.random() * 0.01,
      color: colors[i % colors.length],
      size: v.star ? 3.0 : 2.1,
      isStar: Boolean(v.star),
    });
  }
  smoke.push({ x, y, r: 16, alpha: 0.14 });
}

function clearSalvoTimers() {
  for (const id of salvoTimers) clearTimeout(id);
  salvoTimers = [];
}

function salvoFormas(rounds = 12) {
  clearSalvoTimers();
  const w = Math.max(320, window.innerWidth || 1280);
  const h = Math.max(320, window.innerHeight || 720);
  explode(w * 0.5, h * 0.28, ["#ffd166", "#ff6ea8", "#b46cff"], "heart");
  for (let i = 0; i < rounds; i++) {
    const id = setTimeout(() => {
      const ratio = 0.14 + ((i * 0.19 + Math.random() * 0.14) % 0.72);
      launchRocket(w * ratio, i % 3 === 0 ? "heart" : randomShape());
    }, i * 230);
    salvoTimers.push(id);
  }
}

function spawnLantern(tag = "") {
  const w = window.innerWidth;
  const h = window.innerHeight;
  lanterns.push({
    x: w * (0.2 + Math.random() * 0.6),
    y: h * 0.87,
    vy: -(0.55 + Math.random() * 0.35),
    sway: Math.random() * Math.PI * 2,
    flicker: Math.random() * 10,
    tag: tag.slice(0, 28),
  });
}

canvas.addEventListener("pointerdown", (e) => {
  const rect = canvas.getBoundingClientRect();
  explode(e.clientX - rect.left, e.clientY - rect.top, ["#ffd166", "#ff6ea8", "#b46cff"], randomShape());
  clearInterval(pointerHoldTimer);
  pointerHoldTimer = setInterval(() => launchRocket(e.clientX + (Math.random() - 0.5) * 90), 260);
});
window.addEventListener("pointerup", () => clearInterval(pointerHoldTimer));

function drawGalaxyAndHeart(now, w, h) {
  const cx = w * 0.5;
  const cy = h * 0.34;
  const rx = Math.min(w * 0.48, 490);
  const ry = Math.min(h * 0.22, 168);

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(-0.18);

  const nebulaLayers = [
    { rad: rx * 1.05, c0: "rgba(124, 92, 255, 0.14)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.58, c0: "rgba(255, 132, 190, 0.16)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.24, c0: "rgba(255, 238, 196, 0.34)", c1: "rgba(5, 5, 16, 0)" },
  ];
  for (const l of nebulaLayers) {
    const g = ctx.createRadialGradient(0, 0, 8, 0, 0, l.rad);
    g.addColorStop(0, l.c0);
    g.addColorStop(1, l.c1);
    ctx.save();
    ctx.scale(1, ry / Math.max(1, rx));
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(0, 0, l.rad, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  for (const g of galaxyStars) {
    g.angle += g.speed * 16;
    const x = Math.cos(g.angle) * g.dist * rx;
    const y = Math.sin(g.angle) * g.dist * ry;
    const depth = 0.62 + 0.38 * Math.sin(g.angle);
    const twinkle = 0.72 + 0.28 * Math.sin(now * 0.0028 + g.twinklePhase);
    ctx.globalAlpha = Math.min(0.95, g.alpha * depth * twinkle);
    if (g.isDust) {
      const dg = ctx.createRadialGradient(x, y, 0.5, x, y, g.size * 6.4);
      dg.addColorStop(0, g.color);
      dg.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = dg;
      ctx.beginPath();
      ctx.arc(x, y, g.size * 6.4, 0, Math.PI * 2);
      ctx.fill();
    } else {
      ctx.fillStyle = g.color;
      ctx.beginPath();
      ctx.arc(x, y, g.size * depth, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();

  const pulse = 1 + Math.sin(now * 0.003) * 0.05;
  const hcy = h * 0.29;
  ctx.save();
  for (const p of heartParticles) {
    const px = cx + p.x * pulse;
    const py = hcy + p.y * pulse;
    const glow = 0.5 + 0.5 * Math.sin(now * 0.004 + p.phase);
    ctx.globalAlpha = 0.22 + glow * 0.6;
    ctx.fillStyle = p.color;
    ctx.beginPath();
    ctx.arc(px, py, p.size, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

function drawMoon(w, h) {
  const mx = w * 0.86;
  const my = h * 0.16;
  const glow = ctx.createRadialGradient(mx, my, 12, mx, my, 115);
  glow.addColorStop(0, "rgba(255, 224, 150, 0.38)");
  glow.addColorStop(0.55, "rgba(180, 108, 255, 0.14)");
  glow.addColorStop(1, "rgba(255, 240, 185, 0)");
  ctx.fillStyle = glow;
  ctx.beginPath();
  ctx.arc(mx, my, 115, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = "#fff3c4";
  ctx.beginPath();
  ctx.arc(mx, my, 26, 0, Math.PI * 2);
  ctx.fill();
}

function drawHorizonAndWater(now, w, h) {
  const horizonY = h * 0.88;
  const waterGrad = ctx.createLinearGradient(0, horizonY, 0, h);
  waterGrad.addColorStop(0, "rgba(22, 18, 52, 0.92)");
  waterGrad.addColorStop(1, "rgba(4, 5, 16, 0.99)");
  ctx.fillStyle = waterGrad;
  ctx.fillRect(0, horizonY, w, h - horizonY);

  ctx.save();
  for (let i = 0; i < 14; i++) {
    const y = horizonY + 8 + i * ((h - horizonY) / 15);
    const alpha = 0.11 * (1 - i / 16);
    const shift = Math.sin(now * 0.0014 + i * 0.7) * 28;
    ctx.strokeStyle = i % 2 === 0 ? `rgba(255, 110, 168, ${alpha})` : `rgba(123, 231, 255, ${alpha})`;
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.moveTo(Math.max(0, w * 0.16 + shift), y);
    ctx.lineTo(Math.min(w, w * 0.84 + shift), y);
    ctx.stroke();
  }
  ctx.restore();

  ctx.fillStyle = "#060916";
  for (const b of skyline) {
    ctx.fillRect(b.x, b.y, b.w, b.h + 10);
    for (const win of b.windows) {
      ctx.fillStyle = win.warm ? "rgba(255, 209, 102, 0.62)" : "rgba(180, 108, 255, 0.42)";
      ctx.fillRect(win.wx, win.wy, 4, 6);
      ctx.fillStyle = "#060916";
    }
  }
}

function drawFireflies(now, w, h) {
  const horizonY = h * 0.88;
  for (const f of fireflies) {
    f.angle += f.turnSpeed + (Math.random() - 0.5) * 0.03;
    f.vx = f.vx * 0.92 + Math.cos(f.angle) * 0.025;
    f.vy = f.vy * 0.92 + Math.sin(f.angle) * 0.02;
    f.x += f.vx;
    f.y += f.vy;
    if (f.x < 12) { f.x = 12; f.angle = 0; }
    if (f.x > w - 12) { f.x = w - 12; f.angle = Math.PI; }
    if (f.y < h * 0.18) { f.y = h * 0.18; f.angle = Math.PI * 0.5; }
    if (f.y > horizonY - 12) { f.y = horizonY - 12; f.angle = -Math.PI * 0.5; }
    const glow = Math.pow((Math.sin(now * f.pulseSpeed + f.phase) + 1) * 0.5, 2.3);
    const halo = f.warm ? "255, 209, 102" : "255, 110, 168";
    const radius = 12 + glow * 14;
    const grad = ctx.createRadialGradient(f.x, f.y, 0.5, f.x, f.y, radius);
    grad.addColorStop(0, `rgba(255, 255, 235, ${0.14 + glow * 0.72})`);
    grad.addColorStop(0.4, `rgba(${halo}, ${glow * 0.36})`);
    grad.addColorStop(1, `rgba(${halo}, 0)`);
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(f.x, f.y, radius, 0, Math.PI * 2);
    ctx.fill();
  }
}

const BASE_ORBIT = [
  { label: "Feliz 2027", meta: "Brindis", title: "Para mi bella flor de cerezo", body: "Que este nuevo a\u00f1o nos traiga calma, risas largas y d\u00edas bonitos." },
  { label: "Nuevas ma\u00f1anas", meta: "Recuerdo", title: "Lo que guardamos", body: "Cada conversaci\u00f3n, cada paseo y cada detalle que construimos juntos." },
  { label: "Cuidarnos", meta: "Deseo", title: "Siempre presentes", body: "Acompa\u00f1arnos en lo simple y celebrar cada logro que venga." },
];

function rebuildOrbitChips(wishes) {
  const layer = document.getElementById("orbit-layer");
  if (!layer) return;
  const userItems = wishes.slice(0, 4).map((w) => ({
    label: `${w.dedicado_a}`,
    meta: `${w.autor} \u00b7 ${w.categoria}`,
    title: `Para ${w.dedicado_a}`,
    body: w.mensaje,
  }));
  const all = [...BASE_ORBIT, ...userItems];
  orbitItems = all.map((item, idx) => ({
    ...item,
    angle: (idx / Math.max(1, all.length)) * Math.PI * 2,
    radiusX: window.innerWidth < 768 ? 128 : 310,
    radiusY: window.innerWidth < 768 ? 68 : 104,
    speed: 0.00032 + (idx % 2) * 0.0001,
    el: null,
  }));
  layer.innerHTML = "";
  orbitItems.forEach((item) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "orbit-chip";
    btn.textContent = item.label;
    btn.addEventListener("click", () => openOrbitModal(item));
    layer.appendChild(btn);
    item.el = btn;
  });
}

function updateOrbitChips(now) {
  const cx = window.innerWidth * 0.5;
  const cy = window.innerHeight * 0.34;
  for (const item of orbitItems) {
    if (!item.el) continue;
    const a = item.angle + now * item.speed;
    const bob = Math.sin(now * 0.0022 + item.angle * 3) * 8;
    item.el.style.left = `${cx + Math.cos(a) * item.radiusX}px`;
    item.el.style.top = `${cy + Math.sin(a) * item.radiusY + bob}px`;
    item.el.style.opacity = `${0.72 + 0.28 * ((Math.sin(a) + 1) * 0.5)}`;
  }
}

let lastTime = performance.now();
function loop(now = performance.now()) {
  const dt = Math.min(50, Math.max(8, now - lastTime));
  lastTime = now;
  const scale = dt / 16.67;

  const w = window.innerWidth;
  const h = window.innerHeight;
  ctx.clearRect(0, 0, w, h);

  const bg = ctx.createLinearGradient(0, 0, 0, h);
  bg.addColorStop(0, "#050510");
  bg.addColorStop(0.55, "#140c29");
  bg.addColorStop(1, "#050612");
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, w, h);

  drawGalaxyAndHeart(now, w, h);
  drawMoon(w, h);

  for (const s of bgStars) {
    s.a += s.s;
    ctx.fillStyle = `rgba(255,248,235,${0.22 + Math.abs(Math.sin(s.a)) * 0.72})`;
    ctx.beginPath();
    ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
    ctx.fill();
  }

  if (now - lastStarSpawn > 4400 && Math.random() < 0.04) {
    lastStarSpawn = now;
    shootingStars.push({ x: w * (0.1 + Math.random() * 0.6), y: h * (0.06 + Math.random() * 0.22), vx: 7.5, vy: 2.6, life: 1 });
  }
  for (let i = shootingStars.length - 1; i >= 0; i--) {
    const st = shootingStars[i];
    st.x += st.vx * scale;
    st.y += st.vy * scale;
    st.life -= 0.025 * scale;
    if (st.life <= 0) { shootingStars.splice(i, 1); continue; }
    ctx.strokeStyle = `rgba(123, 231, 255, ${st.life})`;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(st.x, st.y);
    ctx.lineTo(st.x - st.vx * 7, st.y - st.vy * 7);
    ctx.stroke();
  }

  drawFireflies(now, w, h);

  for (let i = smoke.length - 1; i >= 0; i--) {
    const sm = smoke[i];
    sm.r += 0.25 * scale;
    sm.alpha -= 0.002 * scale;
    if (sm.alpha <= 0) { smoke.splice(i, 1); continue; }
    ctx.fillStyle = `rgba(190, 180, 235, ${sm.alpha})`;
    ctx.beginPath();
    ctx.arc(sm.x, sm.y, sm.r, 0, Math.PI * 2);
    ctx.fill();
  }

  for (let i = lanterns.length - 1; i >= 0; i--) {
    const l = lanterns[i];
    l.y += l.vy * scale;
    l.sway += 0.022 * scale;
    const lx = l.x + Math.sin(l.sway) * 16;
    const glow = 0.8 + Math.sin(now * 0.012 + l.flicker) * 0.2;
    const halo = ctx.createRadialGradient(lx, l.y, 3, lx, l.y, 38);
    halo.addColorStop(0, `rgba(255, 190, 92, ${0.46 * glow})`);
    halo.addColorStop(1, "rgba(255, 190, 92, 0)");
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(lx, l.y, 38, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "#e87a24";
    ctx.beginPath();
    ctx.roundRect(lx - 12, l.y - 16, 24, 28, 7);
    ctx.fill();
    ctx.fillStyle = "#fff1b8";
    ctx.beginPath();
    ctx.arc(lx, l.y + 6, 4.5, 0, Math.PI * 2);
    ctx.fill();
    if (l.tag) {
      ctx.save();
      ctx.font = "600 11px 'Plus Jakarta Sans',sans-serif";
      ctx.textAlign = "center";
      ctx.fillStyle = "rgba(255, 241, 184, 0.92)";
      ctx.fillText(l.tag, lx, l.y - 24);
      ctx.restore();
    }
    if (l.y < -50) lanterns.splice(i, 1);
  }

  if (rockets.length > 32) rockets.splice(0, rockets.length - 32);
  for (let i = rockets.length - 1; i >= 0; i--) {
    const r = rockets[i];
    r.age += dt;
    r.x += r.vx * scale;
    r.y += r.vy * scale;
    r.vy += 0.16 * scale;
    ctx.strokeStyle = r.palette[0];
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(r.x, r.y);
    ctx.lineTo(r.x - r.vx * 3, r.y - r.vy * 3);
    ctx.stroke();
    if (r.age > 2400 || r.vy >= -0.35 || r.y <= r.targetY) {
      explode(r.x, r.y, r.palette, r.style);
      rockets.splice(i, 1);
    }
  }

  if (sparks.length > 1600) sparks.splice(0, sparks.length - 1600);
  for (let i = sparks.length - 1; i >= 0; i--) {
    const p = sparks[i];
    p.prevX = p.x;
    p.prevY = p.y;
    p.x += p.vx * scale;
    p.y += p.vy * scale;
    const d = Math.pow(p.drag, scale);
    p.vx *= d;
    p.vy = p.vy * d + p.gravity * scale;
    p.alpha -= p.decay * scale;
    if (p.alpha <= 0.01) { sparks.splice(i, 1); continue; }
    ctx.save();
    ctx.globalAlpha = p.alpha;
    ctx.strokeStyle = p.color;
    ctx.fillStyle = p.color;
    ctx.lineWidth = p.size;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(p.prevX, p.prevY);
    ctx.lineTo(p.x, p.y);
    ctx.stroke();
    if (p.isStar && p.alpha > 0.35) {
      ctx.beginPath();
      for (let k = 0; k < 5; k++) {
        const a1 = (k * Math.PI * 2) / 5 - Math.PI / 2;
        const a2 = a1 + Math.PI / 5;
        const r1 = p.size * 1.9;
        const r2 = p.size * 0.75;
        if (k === 0) ctx.moveTo(p.x + Math.cos(a1) * r1, p.y + Math.sin(a1) * r1);
        else ctx.lineTo(p.x + Math.cos(a1) * r1, p.y + Math.sin(a1) * r1);
        ctx.lineTo(p.x + Math.cos(a2) * r2, p.y + Math.sin(a2) * r2);
      }
      ctx.closePath();
      ctx.fill();
    }
    ctx.restore();
  }

  drawHorizonAndWater(now, w, h);
  updateOrbitChips(now);
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);

function updateCountdown() {
  const now = new Date();
  const nextYear = now.getMonth() === 0 && now.getDate() === 1 && now.getHours() === 0 ? now.getFullYear() : now.getFullYear() + 1;
  const diff = Math.max(0, new Date(nextYear, 0, 1, 0, 0, 0) - now);
  document.getElementById("cd-days").textContent = String(Math.floor(diff / 86400000)).padStart(2, "0");
  document.getElementById("cd-hours").textContent = String(Math.floor((diff % 86400000) / 3600000)).padStart(2, "0");
  document.getElementById("cd-mins").textContent = String(Math.floor((diff % 3600000) / 60000)).padStart(2, "0");
  document.getElementById("cd-secs").textContent = String(Math.floor((diff % 60000) / 1000)).padStart(2, "0");
}
setInterval(updateCountdown, 1000);
updateCountdown();

function showSkyToast(msg, isErr = false) {
  const el = document.getElementById("sky-toast");
  if (!el) return;
  el.textContent = msg;
  el.style.borderColor = isErr ? "rgba(255,110,168,.85)" : "rgba(255,209,102,.75)";
  el.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { el.hidden = true; }, 2800);
}

const orbitModal = document.getElementById("orbit-modal");
function openOrbitModal(item) {
  document.getElementById("orbit-modal-meta").textContent = item.meta;
  document.getElementById("orbit-modal-title").textContent = item.title;
  document.getElementById("orbit-modal-body").textContent = item.body;
  if (orbitModal) orbitModal.hidden = false;
}
document.getElementById("close-orbit-modal")?.addEventListener("click", () => { if (orbitModal) orbitModal.hidden = true; });
orbitModal?.addEventListener("click", (e) => { if (e.target === orbitModal) orbitModal.hidden = true; });
document.getElementById("btn-orbit-burst")?.addEventListener("click", () => {
  if (orbitModal) orbitModal.hidden = true;
  salvoFormas(8);
});

document.getElementById("btn-salva")?.addEventListener("click", () => {
  showSkyToast("Lanzando fuegos artificiales");
  salvoFormas(12);
});
document.getElementById("btn-audio")?.addEventListener("click", (e) => {
  audioEnabled = !audioEnabled;
  e.currentTarget.textContent = audioEnabled ? "\uD83D\uDD0A Audio: ON" : "\uD83D\uDD07 Audio: OFF";
});

const modal = document.getElementById("toast-modal");
document.getElementById("btn-brindis")?.addEventListener("click", () => { if (modal) modal.hidden = false; });
document.getElementById("close-modal")?.addEventListener("click", () => { if (modal) modal.hidden = true; });
document.getElementById("btn-modal-salva")?.addEventListener("click", () => {
  if (modal) modal.hidden = true;
  showSkyToast("Lluvia de fuegos artificiales");
  salvoFormas(14);
});

const videoModal = document.getElementById("video-modal");
const nyVideo = document.getElementById("ny-video");
let audioPrev = true;
function openVideoModal() {
  audioPrev = audioEnabled;
  audioEnabled = false;
  const b = document.getElementById("btn-audio");
  if (b) b.textContent = "\uD83D\uDD07 Audio: OFF";
  if (videoModal) videoModal.hidden = false;
  if (nyVideo) { nyVideo.load(); nyVideo.play().catch(() => {}); }
}
function closeVideoModal() {
  if (videoModal) videoModal.hidden = true;
  if (nyVideo) nyVideo.pause();
  audioEnabled = audioPrev;
  const b = document.getElementById("btn-audio");
  if (b) b.textContent = audioEnabled ? "\uD83D\uDD0A Audio: ON" : "\uD83D\uDD07 Audio: OFF";
}
document.getElementById("btn-video")?.addEventListener("click", openVideoModal);
document.getElementById("close-video-modal")?.addEventListener("click", closeVideoModal);
videoModal?.addEventListener("click", (e) => { if (e.target === videoModal) closeVideoModal(); });

function escapeHtml(str) {
  return String(str).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function renderFilters(list) {
  const row = document.getElementById("wish-filters");
  if (!row) return;
  const cats = ["Todas", ...new Set(list.map((w) => w.categoria).filter(Boolean))];
  if (!cats.includes(activeFilter)) activeFilter = "Todas";
  row.innerHTML = cats.map((c) => `<button type="button" class="filter-btn ${c === activeFilter ? "active" : ""}" data-filter="${escapeHtml(c)}">${escapeHtml(c)}</button>`).join("");
  row.querySelectorAll(".filter-btn").forEach((b) => b.addEventListener("click", () => {
    activeFilter = b.dataset.filter || "Todas";
    renderWishes(allWishes);
  }));
}

async function loadWishes() {
  try {
    const r = await fetch("/api/deseos");
    const d = await r.json();
    allWishes = Array.isArray(d.deseos) ? d.deseos : [];
    rebuildOrbitChips(allWishes);
    renderFilters(allWishes);
    renderWishes(allWishes);
  } catch (_) {
    rebuildOrbitChips([]);
    showSkyToast("No se pudo cargar la c\u00e1psula", true);
  }
}

function renderWishes(list) {
  const c = document.getElementById("wish-list");
  if (!c) return;
  const done = list.filter((w) => w.cumplido).length;
  const pill = document.getElementById("wish-count");
  if (pill) pill.textContent = `${list.length} deseos \u00b7 ${done} cumplidos`;
  const items = activeFilter === "Todas" ? list : list.filter((w) => w.categoria === activeFilter);
  if (!items.length) {
    c.innerHTML = `<p class="subtitle">A\u00fan no hay deseos aqu\u00ed. Escribe el primero.</p>`;
    return;
  }
  c.innerHTML = items.map((w) => `
    <div class="wish-item ${w.cumplido ? "done" : ""}">
      <div class="wish-meta">
        <span>${escapeHtml(w.autor)} &rarr; ${escapeHtml(w.dedicado_a)} &middot; ${escapeHtml(w.categoria)}</span>
        <span class="wish-actions">
          <button class="btn-icon btn-done" data-id="${escapeHtml(w.id)}" title="Cumplido">&#10003;</button>
          <button class="btn-icon btn-del" data-id="${escapeHtml(w.id)}" title="Borrar">&times;</button>
        </span>
      </div>
      <p class="wish-body">${escapeHtml(w.mensaje)}</p>
    </div>
  `).join("");
  c.querySelectorAll(".btn-done").forEach((b) => b.addEventListener("click", async () => {
    await fetch(`/api/deseos/${b.dataset.id}`, { method: "PATCH" });
    loadWishes();
  }));
  c.querySelectorAll(".btn-del").forEach((b) => b.addEventListener("click", async () => {
    await fetch(`/api/deseos/${b.dataset.id}`, { method: "DELETE" });
    loadWishes();
  }));
}

const form = document.getElementById("wish-form");
const msgEl = document.getElementById("wish-msg");
const cntEl = document.getElementById("wish-counter");
const fbEl = document.getElementById("wish-feedback");
msgEl?.addEventListener("input", () => { if (cntEl) cntEl.textContent = `${msgEl.value.length} / 280`; });

form?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    autor: document.getElementById("wish-autor").value.trim(),
    dedicado_a: document.getElementById("wish-para").value.trim(),
    categoria: document.getElementById("wish-cat").value.trim(),
    mensaje: msgEl.value.trim(),
  };
  if (!payload.autor || !payload.dedicado_a || !payload.categoria || !payload.mensaje) {
    if (fbEl) { fbEl.textContent = "Completa todos los campos."; fbEl.classList.add("error"); }
    return;
  }
  const btn = document.getElementById("btn-wish-submit");
  if (btn) { btn.disabled = true; btn.textContent = "Soltando linterna..."; }
  if (fbEl) { fbEl.textContent = ""; fbEl.classList.remove("error"); }
  try {
    const r = await fetch("/api/deseos", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(d.error || "No se pudo guardar.");
    form.reset();
    if (cntEl) cntEl.textContent = "0 / 280";
    spawnLantern(`${payload.dedicado_a} \u00b7 ${payload.categoria}`);
    launchRocket(window.innerWidth * 0.5, "heart");
    showSkyToast(`Linterna enviada para ${payload.dedicado_a}`);
    await loadWishes();
  } catch (err) {
    if (fbEl) { fbEl.textContent = err.message; fbEl.classList.add("error"); }
  } finally {
    if (btn) { btn.disabled = false; btn.textContent = "Soltar linterna"; }
  }
});

loadWishes();

// === UNIVERSO_MEJORADO_START ===
function initGalaxyAndHeart() {
  const arms = 6;
  galaxyStars = Array.from({ length: 820 }, (_, i) => {
    const isCore = i < 150;
    const arm = i % arms;
    const radius = isCore
      ? Math.pow(Math.random(), 2.2) * 0.22
      : 0.1 + Math.pow(Math.random(), 0.68) * 1.05;
    const twist = radius * 7.8 + (arm * Math.PI * 2) / arms;
    const scatter = (Math.random() - 0.5) * (0.24 + radius * 0.48);
    const angle = twist + scatter;
    const palette = isCore
      ? ["#fffdf2", "#ffe8a3", "#ffd166"]
      : i % 7 === 0
        ? ["#7be7ff", "#c7f5ff"]
        : i % 4 === 0
          ? ["#ff8ec7", "#ffc2e2"]
          : i % 3 === 0
            ? ["#c39bff", "#956bff"]
            : ["#f7f2ea", "#ffe6b3"];
    return {
      dist: radius,
      angle,
      speed: 0.0001 + (1 - Math.min(radius, 1)) * 0.00022,
      size: isCore ? 0.9 + Math.random() * 2.0 : 0.45 + Math.random() * 1.5,
      color: palette[Math.floor(Math.random() * palette.length)],
      alpha: isCore ? 0.55 + Math.random() * 0.45 : 0.16 + Math.random() * 0.68,
      twinklePhase: Math.random() * Math.PI * 2,
      isDust: !isCore && i % 6 === 0,
      isSpark: i % 29 === 0,
    };
  });

  heartParticles = Array.from({ length: 170 }, () => {
    const t = Math.random() * Math.PI * 2;
    const scale = Math.pow(Math.random(), 0.52);
    const hx = 16 * Math.pow(Math.sin(t), 3);
    const hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
    return {
      x: hx * scale * 4.9,
      y: hy * scale * 4.9,
      phase: Math.random() * Math.PI * 2,
      size: 0.9 + Math.random() * 1.8,
      color: Math.random() < 0.6 ? "#ff7aa8" : Math.random() < 0.84 ? "#ffd1ea" : "#ffe59e",
    };
  });
}

function drawGalaxyAndHeart(now, w, h) {
  const cx = w * 0.5;
  const cy = h * 0.34;
  const rx = Math.min(w * 0.52, 540);
  const ry = Math.min(h * 0.24, 185);

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(-0.2);

  // Capas de nebulosa profunda
  const clouds = [
    { rad: rx * 1.18, c0: "rgba(88, 62, 215, 0.16)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.78, c0: "rgba(255, 110, 168, 0.15)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.44, c0: "rgba(123, 231, 255, 0.11)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.22, c0: "rgba(255, 240, 198, 0.42)", c1: "rgba(5, 5, 16, 0)" },
  ];
  for (const c of clouds) {
    const grad = ctx.createRadialGradient(0, 0, 6, 0, 0, c.rad);
    grad.addColorStop(0, c.c0);
    grad.addColorStop(1, c.c1);
    ctx.save();
    ctx.scale(1, ry / Math.max(1, rx));
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(0, 0, c.rad, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  for (const g of galaxyStars) {
    g.angle += g.speed * 16;
    const x = Math.cos(g.angle) * g.dist * rx;
    const y = Math.sin(g.angle) * g.dist * ry;
    const depth = 0.65 + 0.35 * Math.sin(g.angle);
    const twinkle = 0.68 + 0.32 * Math.sin(now * 0.003 + g.twinklePhase);
    ctx.globalAlpha = Math.min(0.98, g.alpha * depth * twinkle);

    if (g.isDust) {
      const dg = ctx.createRadialGradient(x, y, 0.5, x, y, g.size * 8);
      dg.addColorStop(0, g.color);
      dg.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = dg;
      ctx.beginPath();
      ctx.arc(x, y, g.size * 8, 0, Math.PI * 2);
      ctx.fill();
    } else {
      ctx.fillStyle = g.color;
      ctx.beginPath();
      ctx.arc(x, y, g.size * depth, 0, Math.PI * 2);
      ctx.fill();
      if (g.isSpark && twinkle > 0.85) {
        ctx.strokeStyle = g.color;
        ctx.lineWidth = 0.8;
        ctx.beginPath();
        ctx.moveTo(x - 6, y); ctx.lineTo(x + 6, y);
        ctx.moveTo(x, y - 6); ctx.lineTo(x, y + 6);
        ctx.stroke();
      }
    }
  }
  ctx.restore();

  const pulse = 1 + Math.sin(now * 0.0032) * 0.055;
  const hcy = h * 0.29;
  ctx.save();
  for (const p of heartParticles) {
    const px = cx + p.x * pulse;
    const py = hcy + p.y * pulse;
    const glow = 0.5 + 0.5 * Math.sin(now * 0.0042 + p.phase);
    ctx.globalAlpha = 0.25 + glow * 0.65;
    ctx.fillStyle = p.color;
    ctx.beginPath();
    ctx.arc(px, py, p.size, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}
initGalaxyAndHeart();
// === UNIVERSO_MEJORADO_END ===

// === GALAXIA_REALISTA_Y_FORMAS_EXTRA_START ===
function initGalaxyAndHeart() {
  const arms = 4;
  galaxyStars = Array.from({ length: 960 }, (_, i) => {
    const isCore = i < 160;
    const arm = i % arms;
    const radius = isCore
      ? Math.pow(Math.random(), 2.4) * 0.22
      : 0.12 + Math.pow(Math.random(), 0.68) * 1.08;
    const swirl = radius * 6.4 + (arm * Math.PI * 2) / arms;
    const bandNoise = (Math.random() - 0.5) * (0.22 + radius * 0.52);
    const angle = swirl + bandNoise;
    const palette = isCore
      ? ["#fff8e4", "#ffe4a8", "#ffd166"]
      : i % 8 === 0
        ? ["#7be7ff", "#b8ecff"]
        : i % 4 === 0
          ? ["#ffb3dc", "#ff82b8"]
          : i % 3 === 0
            ? ["#c5a3ff", "#9b78ff"]
            : ["#eef2ff", "#ffe9c2"];
    return {
      dist: radius,
      angle,
      speed: 0.00009 + (1 - Math.min(radius, 1)) * 0.00018,
      size: isCore ? 0.9 + Math.random() * 2.1 : 0.45 + Math.random() * 1.5,
      color: palette[Math.floor(Math.random() * palette.length)],
      alpha: isCore ? 0.55 + Math.random() * 0.45 : 0.14 + Math.random() * 0.66,
      twinklePhase: Math.random() * Math.PI * 2,
      isDust: !isCore && i % 5 === 0,
      isLane: !isCore && i % 11 === 0,
    };
  });

  heartParticles = Array.from({ length: 110 }, () => {
    const t = Math.random() * Math.PI * 2;
    const scale = Math.pow(Math.random(), 0.58);
    const hx = 16 * Math.pow(Math.sin(t), 3);
    const hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
    return {
      x: hx * scale * 3.4,
      y: hy * scale * 3.4,
      phase: Math.random() * Math.PI * 2,
      size: 0.8 + Math.random() * 1.4,
      color: Math.random() < 0.65 ? "#ff82b8" : "#ffe6ad",
    };
  });
}

function drawGalaxyAndHeart(now, w, h) {
  const cx = w * 0.5;
  const cy = h * 0.35;
  const rx = Math.min(w * 0.54, 560);
  const ry = Math.min(h * 0.25, 195);

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(-0.14);

  const clouds = [
    { rad: rx * 1.15, c0: "rgba(70, 92, 168, 0.22)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.72, c0: "rgba(186, 132, 210, 0.17)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.36, c0: "rgba(255, 226, 168, 0.34)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.12, c0: "rgba(255, 250, 232, 0.72)", c1: "rgba(5, 5, 16, 0)" },
  ];
  for (const c of clouds) {
    const grad = ctx.createRadialGradient(0, 0, 4, 0, 0, c.rad);
    grad.addColorStop(0, c.c0);
    grad.addColorStop(1, c.c1);
    ctx.save();
    ctx.scale(1, ry / Math.max(1, rx));
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(0, 0, c.rad, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  for (const g of galaxyStars) {
    g.angle += g.speed * 16;
    const x = Math.cos(g.angle) * g.dist * rx;
    const y = Math.sin(g.angle) * g.dist * ry;
    const depth = 0.62 + 0.38 * Math.sin(g.angle);
    const twinkle = 0.7 + 0.3 * Math.sin(now * 0.0028 + g.twinklePhase);
    ctx.globalAlpha = Math.min(0.96, g.alpha * depth * twinkle);

    if (g.isLane) {
      ctx.fillStyle = "rgba(8, 6, 14, 0.42)";
      ctx.beginPath();
      ctx.arc(x, y, g.size * 4.2, 0, Math.PI * 2);
      ctx.fill();
    } else if (g.isDust) {
      const dg = ctx.createRadialGradient(x, y, 0.5, x, y, g.size * 7.5);
      dg.addColorStop(0, g.color);
      dg.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = dg;
      ctx.beginPath();
      ctx.arc(x, y, g.size * 7.5, 0, Math.PI * 2);
      ctx.fill();
    } else {
      ctx.fillStyle = g.color;
      ctx.beginPath();
      ctx.arc(x, y, g.size * depth, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();

  // Coraz?n sutil en el n?cleo sin tapar el contador
  const pulse = 1 + Math.sin(now * 0.003) * 0.045;
  const hcy = h * 0.33;
  ctx.save();
  for (const p of heartParticles) {
    const px = cx + p.x * pulse;
    const py = hcy + p.y * pulse;
    const glow = 0.45 + 0.55 * Math.sin(now * 0.004 + p.phase);
    ctx.globalAlpha = 0.16 + glow * 0.42;
    ctx.fillStyle = p.color;
    ctx.beginPath();
    ctx.arc(px, py, p.size, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

function randomShape() {
  const shapes = ["chrysanthemum", "heart", "star", "ring", "willow", "burst"];
  return shapes[Math.floor(Math.random() * shapes.length)];
}

function shapeVelocity(i, count, style) {
  const t = (Math.PI * 2 * i) / count;
  if (style === "heart") {
    const hx = 16 * Math.pow(Math.sin(t), 3);
    const hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
    return { vx: hx * 0.27, vy: hy * 0.27, gravity: 0.024, drag: 0.972, star: i % 8 === 0 };
  }
  if (style === "star") {
    const arm = i % 10;
    const radius = arm % 2 === 0 ? 6.1 : 2.3;
    const angle = (Math.PI * 2 * arm) / 10 - Math.PI / 2 + Math.floor(i / 10) * 0.03;
    return { vx: Math.cos(angle) * radius, vy: Math.sin(angle) * radius, gravity: 0.026, drag: 0.974, star: true };
  }
  if (style === "ring") {
    const inner = i % 4 === 0;
    const r = inner ? 2.4 : 5.4;
    return { vx: Math.cos(t) * r, vy: Math.sin(t) * r, gravity: 0.032, drag: 0.976, star: i % 5 === 0 };
  }
  if (style === "willow") {
    const angle = (Math.PI * 2 * (i % 36)) / 36 + (Math.random() - 0.5) * 0.08;
    const spd = 2.8 + (i % 3) * 1.45;
    return { vx: Math.cos(angle) * spd, vy: Math.sin(angle) * spd - 1.2, gravity: 0.105, drag: 0.985, star: false };
  }
  if (style === "burst") {
    const rays = 14;
    const rayAngle = (Math.PI * 2 * (i % rays)) / rays;
    const spd = 1.6 + Math.random() * 4.9;
    return { vx: Math.cos(rayAngle) * spd, vy: Math.sin(rayAngle) * spd, gravity: 0.06, drag: 0.98, star: i % 4 === 0 };
  }
  const spd = Math.random() * 5.3 + 1.4;
  return { vx: Math.cos(t) * spd, vy: Math.sin(t) * spd, gravity: 0.072, drag: 0.984, star: i % 7 === 0 };
}

initGalaxyAndHeart();
// === GALAXIA_REALISTA_Y_FORMAS_EXTRA_END ===

// === LINTERNA_3D_TILT_START ===
(function () {
  const panel = document.querySelector(".panel-launch.balloon-panel");
  if (!panel) return;
  if (!panel.querySelector(".lantern-ribs")) {
    const ribs = document.createElement("div");
    ribs.className = "lantern-ribs";
    ribs.setAttribute("aria-hidden", "true");
    panel.prepend(ribs);
  }
  panel.addEventListener("pointermove", (e) => {
    if (window.innerWidth <= 820) return;
    const r = panel.getBoundingClientRect();
    const nx = ((e.clientX - r.left) / Math.max(1, r.width)) - 0.5;
    const ny = ((e.clientY - r.top) / Math.max(1, r.height)) - 0.5;
    const ry = nx * 12;
    const rx = -ny * 9 + 2;
    panel.style.setProperty("--lantern-tilt", `rotateX(${rx.toFixed(2)}deg) rotateY(${ry.toFixed(2)}deg) translateZ(8px)`);
  });
  panel.addEventListener("pointerleave", () => {
    panel.style.setProperty("--lantern-tilt", "rotateX(3deg) rotateY(0deg)");
  });
})();
// === LINTERNA_3D_TILT_END ===

// === CAPSULA_3D_INTERACTIVA_START ===
(function () {
  function attachTilt(el, varName, restTransform, maxYaw, maxPitch) {
    if (!el) return;
    el.addEventListener("pointermove", (e) => {
      if (window.innerWidth <= 900) return;
      const r = el.getBoundingClientRect();
      const nx = ((e.clientX - r.left) / Math.max(1, r.width)) - 0.5;
      const ny = ((e.clientY - r.top) / Math.max(1, r.height)) - 0.5;
      const ry = (nx * maxYaw).toFixed(2);
      const rx = (-ny * maxPitch).toFixed(2);
      el.style.setProperty(varName, `rotateX(${rx}deg) rotateY(${ry}deg) translateZ(10px)`);
    });
    el.addEventListener("pointerleave", () => {
      el.style.setProperty(varName, restTransform);
    });
  }

  const lantern = document.querySelector(".panel-launch.balloon-panel");
  const capsule = document.querySelector(".panel-capsule.balloon-panel");

  if (capsule && !capsule.querySelector(".capsule-glass-sheen")) {
    const sheen = document.createElement("div");
    sheen.className = "capsule-glass-sheen";
    sheen.setAttribute("aria-hidden", "true");
    capsule.prepend(sheen);
  }

  attachTilt(lantern, "--lantern-tilt", "rotateX(3deg) rotateY(0deg)", 11, 8);
  attachTilt(capsule, "--capsule-tilt", "rotateX(2deg) rotateY(0deg)", 7, 5);
})();
// === CAPSULA_3D_INTERACTIVA_END ===

// === GALAXIA_ESPIRAL_REAL_START ===
function initGalaxyAndHeart() {
  const arms = 2;
  galaxyStars = Array.from({ length: 1200 }, (_, i) => {
    const isCore = i < 210;
    const arm = i % arms;
    const radius = isCore
      ? Math.pow(Math.random(), 2.6) * 0.24
      : 0.14 + Math.pow(Math.random(), 0.72) * 1.12;
    const logSpiral = Math.log(1 + radius * 7.5) * 2.45 + arm * Math.PI;
    const scatter = (Math.random() - 0.5) * (0.28 + radius * 0.52);
    const angle = logSpiral + scatter;
    const palette = isCore
      ? ["#fffdf5", "#ffebc2", "#ffd166"]
      : i % 9 === 0
        ? ["#9cecff", "#d8f7ff"]
        : i % 5 === 0
          ? ["#ffc2e2", "#ff8ec7"]
          : i % 4 === 0
            ? ["#d2b8ff", "#9b78ff"]
            : ["#eef2ff", "#ffe9c4"];
    return {
      dist: radius,
      angle,
      speed: 0.00007 + (1 - Math.min(radius, 1)) * 0.00014,
      size: isCore ? 0.95 + Math.random() * 2.1 : 0.45 + Math.random() * 1.45,
      color: palette[Math.floor(Math.random() * palette.length)],
      alpha: isCore ? 0.62 + Math.random() * 0.38 : 0.16 + Math.random() * 0.66,
      twinklePhase: Math.random() * Math.PI * 2,
      isDust: !isCore && i % 4 === 0,
      isLane: !isCore && i % 10 === 0,
    };
  });

  heartParticles = Array.from({ length: 70 }, () => {
    const t = Math.random() * Math.PI * 2;
    const scale = Math.pow(Math.random(), 0.65);
    const hx = 16 * Math.pow(Math.sin(t), 3);
    const hy = -(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t));
    return {
      x: hx * scale * 2.2,
      y: hy * scale * 2.2,
      phase: Math.random() * Math.PI * 2,
      size: 0.7 + Math.random() * 1.2,
      color: "#ffe9c4",
    };
  });
}

function drawGalaxyAndHeart(now, w, h) {
  const cx = w * 0.52;
  const cy = h * 0.39;
  const rx = Math.min(w * 0.56, 610);
  const ry = Math.min(h * 0.27, 210);

  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(-0.18);

  const layers = [
    { rad: rx * 1.18, c0: "rgba(62, 84, 152, 0.24)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.76, c0: "rgba(168, 126, 198, 0.19)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.36, c0: "rgba(255, 226, 174, 0.42)", c1: "rgba(5, 5, 16, 0)" },
    { rad: rx * 0.11, c0: "rgba(255, 252, 240, 0.85)", c1: "rgba(5, 5, 16, 0)" },
  ];
  for (const l of layers) {
    const grad = ctx.createRadialGradient(0, 0, 4, 0, 0, l.rad);
    grad.addColorStop(0, l.c0);
    grad.addColorStop(1, l.c1);
    ctx.save();
    ctx.scale(1, ry / Math.max(1, rx));
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(0, 0, l.rad, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  for (const g of galaxyStars) {
    g.angle += g.speed * 16;
    const x = Math.cos(g.angle) * g.dist * rx;
    const y = Math.sin(g.angle) * g.dist * ry;
    const depth = 0.62 + 0.38 * Math.sin(g.angle);
    const twinkle = 0.7 + 0.3 * Math.sin(now * 0.0026 + g.twinklePhase);
    ctx.globalAlpha = Math.min(0.98, g.alpha * depth * twinkle);

    if (g.isLane) {
      ctx.fillStyle = "rgba(7, 6, 14, 0.48)";
      ctx.beginPath();
      ctx.arc(x, y, g.size * 4.8, 0, Math.PI * 2);
      ctx.fill();
    } else if (g.isDust) {
      const dg = ctx.createRadialGradient(x, y, 0.5, x, y, g.size * 8.2);
      dg.addColorStop(0, g.color);
      dg.addColorStop(1, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = dg;
      ctx.beginPath();
      ctx.arc(x, y, g.size * 8.2, 0, Math.PI * 2);
      ctx.fill();
    } else {
      ctx.fillStyle = g.color;
      ctx.beginPath();
      ctx.arc(x, y, g.size * depth, 0, Math.PI * 2);
      ctx.fill();
    }
  }
  ctx.restore();

  const pulse = 1 + Math.sin(now * 0.003) * 0.04;
  const hcy = h * 0.37;
  ctx.save();
  for (const p of heartParticles) {
    const px = cx + p.x * pulse;
    const py = hcy + p.y * pulse;
    const glow = 0.4 + 0.6 * Math.sin(now * 0.004 + p.phase);
    ctx.globalAlpha = 0.10 + glow * 0.28;
    ctx.fillStyle = p.color;
    ctx.beginPath();
    ctx.arc(px, py, p.size, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}
initGalaxyAndHeart();
// === GALAXIA_ESPIRAL_REAL_END ===
