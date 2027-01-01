
/* GH_PAGES_FALLBACK_2027 */
(function() {
  const STORAGE_KEY = "anonuevohoneey_2027_deseos_v1";
  const SEED = [{"id": "b81f4eef", "autor": "wsw", "dedicado_a": "wsws", "categoria": "wssw", "mensaje": "wwss", "fecha": "2026-12-31 21:14", "cumplido": false}];
  const origFetch = window.fetch.bind(window);

  function readLocal() {
    try {
      const saved = JSON.parse(localStorage.getItem(STORAGE_KEY) || "null");
      if (Array.isArray(saved) && saved.length) return saved;
    } catch (e) {}
    localStorage.setItem(STORAGE_KEY, JSON.stringify(SEED));
    return SEED.slice();
  }

  function writeLocal(list) {
    try { localStorage.setItem(STORAGE_KEY, JSON.stringify(list)); } catch (e) {}
  }

  window.fetch = async function(input, init) {
    const url = typeof input === "string" ? input : (input && input.url) || "";
    if (url.includes("/api/deseos")) {
      const method = ((init && init.method) || "GET").toUpperCase();
      let list = readLocal();
      if (method === "GET") {
        return new Response(JSON.stringify(list), { status: 200, headers: { "Content-Type": "application/json" } });
      }
      if (method === "POST") {
        let body = {};
        try { body = JSON.parse((init && init.body) || "{}"); } catch (e) {}
        const item = Object.assign({
          id: "local-" + Date.now().toString(36),
          fecha: new Date().toISOString().slice(0, 10)
        }, body);
        list = [item].concat(list);
        writeLocal(list);
        return new Response(JSON.stringify(item), { status: 201, headers: { "Content-Type": "application/json" } });
      }
      if (method === "DELETE") {
        const id = url.split("/api/deseos/")[1] || "";
        list = list.filter(x => String(x.id) !== decodeURIComponent(id));
        writeLocal(list);
        return new Response(JSON.stringify({ ok: true }), { status: 200, headers: { "Content-Type": "application/json" } });
      }
    }
    return origFetch(input, init);
  };
})();

// === SPRITES_PIXEL_GEOMETRICOS_START ===
function createQuantizedCast(scale = 2) {
  const W = 176;
  const H = 92;
  const off = document.createElement("canvas");
  off.width = W;
  off.height = H;
  const g = off.getContext("2d");
  g.imageSmoothingEnabled = false;

  const outline = "#24162c";

  function blob(x, y, rx, ry, col, rot = 0) {
    g.save();
    g.translate(x, y);
    g.rotate(rot);
    g.fillStyle = col;
    g.beginPath();
    g.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
    g.fill();
    g.restore();
  }

  function pill(x, y, w, h, r, col) {
    g.fillStyle = col;
    g.beginPath();
    g.roundRect(x, y, w, h, r);
    g.fill();
  }

  // --- SILUETA UNIFICADA DE LA PAREJA (evita cortes raros y piezas sueltas) ---
  // Chico (izquierda)
  blob(34, 24, 12.5, 12.5, outline);
  pill(16, 38, 36, 46, 15, outline);
  blob(24, 43, 11, 9, outline);

  // Chica (derecha, sentada pegada a ?l)
  blob(60, 31, 11.5, 12, outline);
  pill(48, 36, 26, 40, 12, outline);
  pill(44, 60, 35, 24, 11, outline);

  // Brazo envolviendo suavemente
  pill(28, 52, 42, 12, 6, outline);

  // --- RELLENO CHICO (sudadera azul-pizarra + cabello suave) ---
  pill(18.5, 40.5, 31, 41, 12.5, "#394d6b");
  blob(21, 56, 3.5, 17, "#6782a8"); // brillo suave del lado de los fuegos
  blob(45, 59, 5, 16, "#28364d");   // sombra interior
  blob(25, 44, 8.2, 6.4, "#2c3c56"); // capucha

  // Rostro 3/4 limpio (sin nariz picuda)
  blob(36, 28.5, 9.2, 9.2, "#6c483e");
  blob(41, 30, 5.2, 6.4, "#7e5549");
  // Cabello con flequillo suave
  blob(34, 19.5, 11.5, 7.6, "#3a2730", -0.08);
  blob(26, 23, 4.2, 6.5, "#3a2730", 0.22);
  blob(39, 17.5, 7.5, 5.5, "#4f3642", 0.08);

  // --- RELLENO CHICA (melena con ca?da + su?ter rosa + falda) ---
  pill(50.5, 38, 21, 36, 10, "#492a39");
  blob(54, 56, 5.5, 15, "#673c50");
  blob(62, 32, 8.2, 8.5, "#7b4e44");
  blob(60, 26.5, 9.8, 7.4, "#492a39", -0.1);
  blob(66, 28, 5.2, 9.5, "#492a39", 0.14);

  // Su?ter rosa malva y falda vino
  pill(48.5, 46, 25, 20, 8.5, "#c982a3");
  blob(56, 49.5, 8.5, 4.2, "#e3a6c2");
  pill(46.5, 62, 30.5, 19.5, 9, "#753d59");
  blob(59, 66.5, 10.5, 5.2, "#945273");

  // Brazo del chico + mano tierna
  pill(30.5, 54.2, 37, 7.6, 3.8, "#455e85");
  blob(68.2, 58, 3.2, 2.8, "#7e5549");

  // --- TRES CONEJITOS (Motita, Mimi, Canelita: se conservan intactos) ---
  function drawBunny(cx, baseY, body, shade, spot, earInner, earScale = 1) {
    for (const [ox, ang] of [[-5, -0.12], [4, 0.12]]) {
      g.save();
      g.translate(cx + ox, baseY - 27);
      g.rotate(ang);
      blob(0, -11 * earScale, 4.2, 12 * earScale, outline);
      blob(0, -11 * earScale, 2.8, 10 * earScale, body);
      blob(0, -11 * earScale, 1.3, 6.5 * earScale, earInner);
      g.restore();
    }
    blob(cx, baseY - 20, 9.5, 9, outline);
    blob(cx, baseY - 20, 8, 7.5, body);
    blob(cx, baseY - 6, 12.5, 13.5, outline);
    blob(cx, baseY - 6, 10.8, 11.8, body);
    blob(cx - 5, baseY - 4, 4.5, 7, shade);
    if (spot) {
      blob(cx + 3, baseY - 8, 4.2, 4.8, spot);
      blob(cx - 2, baseY - 22, 3.2, 2.8, spot);
    }
    blob(cx - 10, baseY - 2, 4.2, 4.2, outline);
    blob(cx - 10, baseY - 2, 3, 3, shade);
  }

  drawBunny(95,  84, "#f7f3ff", "#dfd7ee", "#726885", "#f4adc2", 1.04);
  drawBunny(123, 84, "#f5e6d8", "#e3c9b5", "#d99ab0", "#f2b2c4", 0.98);
  drawBunny(150, 84, "#c98a5b", "#9e623a", "#7d4928", "#e6a48c", 0.92);

  const out = document.createElement("canvas");
  out.width = W * scale;
  out.height = H * scale;
  const octx = out.getContext("2d");
  octx.imageSmoothingEnabled = false;
  octx.drawImage(off, 0, 0, out.width, out.height);
  return out;
}

const QUANTIZED_CAST = createQuantizedCast(2);

function drawIdenticalCast(now) {
  if (!ctx || !QUANTIZED_CAST) return;
  const sc = Math.max(0.85, Math.min(1.45, w / 1050));
  const bx = w < 720 ? w * 0.06 : Math.max(120, Math.min(w * 0.20, 270));
  const by = h * 0.75;
  const breath = Math.round(Math.sin(now * 0.0024) * 2);

  ctx.save();
  ctx.imageSmoothingEnabled = false;

  // Sombra suave sobre la ladera
  ctx.fillStyle = "rgba(16, 12, 24, 0.42)";
  ctx.beginPath();
  ctx.ellipse(bx + QUANTIZED_CAST.width * 0.5 * sc, by + QUANTIZED_CAST.height * sc - 8, 120 * sc, 16 * sc, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.drawImage(
    QUANTIZED_CAST,
    bx,
    by + breath,
    QUANTIZED_CAST.width * sc,
    QUANTIZED_CAST.height * sc
  );
  ctx.restore();
}
// === SPRITES_PIXEL_GEOMETRICOS_END ===

const canvas = document.getElementById("sky-canvas");
const ctx = canvas ? canvas.getContext("2d") : null;
const AUDIO_SRC = "/static/audio/Instrumental.mp3";
const VIDEO_SRC = "/static/video/ILYseason.mp4";

let w = window.innerWidth, h = window.innerHeight;
let sceneCache = null;
let rockets = [], sparks = [], lanterns = [], fireflies = [], stars = [];
let lastRocket = 0, lastNow = performance.now(), userMuted = false;
let allWishes = [], activeFilter = "Todas";

const PALETTES = [
  ["#ffe7a3", "#ff9ec4", "#fff6db"],
  ["#ff9ec4", "#e2b8ff", "#ffe7a3"],
  ["#ffd486", "#fff2c6", "#ffb8d9"],
];

const glowGold = (() => {
  const c = document.createElement("canvas"); c.width = 64; c.height = 64;
  const g = c.getContext("2d");
  const gr = g.createRadialGradient(32, 32, 2, 32, 32, 30);
  gr.addColorStop(0, "rgba(255, 246, 212, 1)");
  gr.addColorStop(0.4, "rgba(255, 198, 112, 0.45)");
  gr.addColorStop(1, "rgba(255, 198, 112, 0)");
  g.fillStyle = gr; g.fillRect(0, 0, 64, 64); return c;
})();

function seededRand(seed) {
  let s = seed % 2147483647;
  if (s <= 0) s += 2147483646;
  return () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; };
}

function renderPixelGrid(grid, palette, px = 3) {
  const rows = grid.length, cols = grid[0].length;
  const c = document.createElement("canvas");
  c.width = cols * px; c.height = rows * px;
  const g = c.getContext("2d");
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const ch = grid[y][x];
      if (ch === "." || !palette[ch]) continue;
      g.fillStyle = palette[ch];
      g.fillRect(x * px, y * px, px, px);
    }
  }
  return c;
}

// Sprites pixel-art con contorno y sombreado (estilo postal)
const coupleSprite = renderPixelGrid([
  "....BBBBBBBB........RRRRRRRR....",
  "..BBBBBBBBBBBB....RRRRRRRRRRRR..",
  ".BBBBBBBBBBBBBB..RRRRRRRRRRRRRR.",
  ".BBhhhhhhhBBBBBB.RRRRRRRRRRRRRR.",
  ".BhhhhhhhhhBBBBB.RRhhhhhhhhhRRR.",
  ".BhhhhhhhhhBBBBB.RRhhhhhhhhhRRR.",
  ".BhhssshhhhBBBBB.RRhssshhhhhRRR.",
  ".BhhssshhhhBBBBB.RRhssshhhhhRRR.",
  "..BhhhhhhhBBBBBB..RRhhhhhhhhRRR.",
  "...BBBBBBBBBBBB....RRRRRRRRRRR..",
  "..DDDDDDDDDDDDDD..PPPPPPPPPPPP..",
  ".DDDDddddddddDDDDPPPPppppppPPPP.",
  ".DDDddddddddddddPPPPppppppppPPP.",
  ".DDDddddddddddddPPPPppppppppPPP.",
  ".DDDddddddddddddPPPPppppppppPPP.",
  ".DDDddddddddddddPPPPppppppppPPP.",
  "..DDDDDDDDDDDDDD..PPPPPPPPPPPP..",
  "..DDDDDDDDDDDDDD..SSSSssssSSSS..",
  "..DDDDDDDDDDDDDD..SSSSssssSSSS..",
  "..DDDDDDDDDDDDDD..SSSSssssSSSS..",
], {
  B: "#261a36", R: "#3d2035",
  h: "#5c3d35", s: "#7c5246",
  D: "#364c73", d: "#4e6b9c",
  P: "#ab5f86", p: "#c97ca4",
  S: "#6e385c", s: "#8f4e79",
}, 3);

function makeBunnySprite(body, shade, spot, earInner) {
  return renderPixelGrid([
    "..OO....OO..",
    ".OIIO..OIIO.",
    ".OIIO..OIIO.",
    ".OBBO..OBBO.",
    "..BBBBBBBB..",
    ".BBBBsBBBBBB",
    ".BBBBBBBBBBB",
    "OBBBBBBBBBBB",
    "OBBBssBBBBBB",
    ".BBBBBBBBBB.",
    "CCBBBBBBBB..",
    ".BBBBBBBB...",
  ], { O: body, I: earInner, B: body, s: spot, C: shade }, 3);
}

const motitaSprite   = makeBunnySprite("#fbf8ff", "#e2dcf0", "#6e657d", "#f5a9bc");
const mimiSprite     = makeBunnySprite("#f6e7d8", "#e5cbb5", "#d99ab0", "#f3b2c4");
const canelitaSprite = makeBunnySprite("#c98a5b", "#a6693e", "#854f2b", "#e6a48c");

function buildSceneCache() {
  const c = document.createElement("canvas");
  c.width = Math.max(1, Math.floor(w));
  c.height = Math.max(1, Math.floor(h));
  const g = c.getContext("2d");
  const rand = seededRand(202701);

  const sky = g.createLinearGradient(0, 0, 0, h * 0.78);
  sky.addColorStop(0, "#241644");
  sky.addColorStop(0.46, "#6d3e75");
  sky.addColorStop(0.78, "#d48d9f");
  sky.addColorStop(1, "#f2b5a6");
  g.fillStyle = sky;
  g.fillRect(0, 0, w, h * 0.8);

  for (let i = 0; i < 28; i++) {
    const cx = rand() * w, cy = h * (0.14 + rand() * 0.48);
    g.fillStyle = rand() > 0.5 ? "rgba(244, 178, 188, 0.22)" : "rgba(116, 68, 128, 0.26)";
    g.beginPath(); g.ellipse(cx, cy, 55 + rand() * 115, 18 + rand() * 34, 0, 0, Math.PI * 2); g.fill();
  }

  g.fillStyle = "#563d69";
  g.beginPath();
  g.moveTo(0, h * 0.75); g.lineTo(w * 0.14, h * 0.62); g.lineTo(w * 0.31, h * 0.69);
  g.lineTo(w * 0.52, h * 0.60); g.lineTo(w * 0.76, h * 0.67); g.lineTo(w, h * 0.61);
  g.lineTo(w, h * 0.78); g.lineTo(0, h * 0.78); g.closePath(); g.fill();

  const bay = g.createLinearGradient(0, h * 0.66, 0, h * 0.82);
  bay.addColorStop(0, "rgba(222, 152, 166, 0.58)");
  bay.addColorStop(0.55, "rgba(92, 58, 114, 0.78)");
  bay.addColorStop(1, "rgba(25, 19, 49, 0.96)");
  g.fillStyle = bay; g.fillRect(0, h * 0.66, w, h * 0.16);

  const bridgeY = h * 0.71;
  g.strokeStyle = "rgba(255, 214, 164, 0.78)"; g.lineWidth = 3;
  g.beginPath(); g.moveTo(w * 0.45, bridgeY); g.lineTo(w * 0.73, bridgeY); g.stroke();
  for (const tx of [w * 0.52, w * 0.65]) {
    g.fillStyle = "#f2c19b"; g.fillRect(tx - 2.5, bridgeY - 28, 5, 32);
    g.strokeStyle = "rgba(255, 232, 184, 0.58)"; g.lineWidth = 1.6;
    g.beginPath(); g.moveTo(tx - 54, bridgeY); g.quadraticCurveTo(tx, bridgeY - 28, tx + 54, bridgeY); g.stroke();
  }

  let x = w * 0.36;
  while (x < w * 1.02) {
    const bw = 18 + Math.floor(rand() * 26), bh = 24 + Math.floor(rand() * 64), by = h * 0.76 - bh;
    g.fillStyle = "#311f47"; g.fillRect(x, by, bw, bh + 34);
    for (let wy = by + 6; wy < h * 0.76; wy += 9) {
      for (let wx = x + 4; wx < x + bw - 5; wx += 7) {
        if (rand() < 0.38) {
          g.fillStyle = rand() > 0.25 ? "rgba(255, 224, 148, 0.85)" : "rgba(255, 166, 206, 0.65)";
          g.fillRect(wx, wy, 3, 4);
        }
      }
    }
    x += bw + 3;
  }

  const treeX = w * 0.06, treeY = h * 0.70;
  g.fillStyle = "#4b314d"; g.fillRect(treeX - 6, treeY, 12, h * 0.14);
  for (const [ox, oy, r, col] of [[-20,-4,28,"#6f4b7a"],[18,-2,26,"#8d5b88"],[0,-22,34,"#a96b96"],[8,-14,22,"#d88ea8"]]) {
    g.fillStyle = col; g.beginPath(); g.arc(treeX + ox, treeY + oy, r, 0, Math.PI * 2); g.fill();
  }

  const hill = g.createLinearGradient(0, h * 0.72, 0, h);
  hill.addColorStop(0, "#466e56"); hill.addColorStop(0.5, "#325243"); hill.addColorStop(1, "#1e332c");
  g.fillStyle = hill;
  g.beginPath();
  g.moveTo(0, h); g.lineTo(0, h * 0.75);
  g.quadraticCurveTo(w * 0.18, h * 0.70, w * 0.36, h * 0.79);
  g.quadraticCurveTo(w * 0.62, h * 0.89, w, h * 0.80);
  g.lineTo(w, h); g.closePath(); g.fill();

  for (const [fx, fy] of [[0.04,0.89],[0.08,0.93],[0.13,0.87],[0.17,0.94],[0.82,0.91],[0.87,0.88],[0.92,0.93],[0.96,0.86]]) {
    const x0 = w * fx, y0 = h * fy;
    g.fillStyle = "#5c8c69"; g.fillRect(x0 - 2, y0, 4, 18);
    for (let p = 0; p < 5; p++) {
      const a = (Math.PI * 2 * p) / 5;
      g.fillStyle = p % 2 === 0 ? "#f6a9bf" : "#ffd6e4";
      g.beginPath(); g.arc(x0 + Math.cos(a) * 6, y0 + Math.sin(a) * 6, 5.2, 0, Math.PI * 2); g.fill();
    }
    g.fillStyle = "#fff0a6"; g.beginPath(); g.arc(x0, y0, 3.4, 0, Math.PI * 2); g.fill();
  }

  sceneCache = c;
}

function initParticles() {
  stars = Array.from({ length: w < 820 ? 70 : 135 }, () => ({
    x: Math.random() * w, y: Math.random() * (h * 0.56), r: Math.random() * 1.7 + 0.6, phase: Math.random() * Math.PI * 2,
  }));
  fireflies = Array.from({ length: w < 820 ? 18 : 34 }, () => ({
    x: Math.random() * w, y: h * (0.64 + Math.random() * 0.32),
    vx: (Math.random() - 0.5) * 0.25, vy: (Math.random() - 0.5) * 0.18, phase: Math.random() * Math.PI * 2,
  }));
}

function resize() {
  if (!canvas || !ctx) return;
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  w = window.innerWidth; h = window.innerHeight;
  canvas.width = Math.floor(w * dpr); canvas.height = Math.floor(h * dpr);
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.imageSmoothingEnabled = false;
  buildSceneCache();
  initParticles();
}
window.addEventListener("resize", resize);
resize();

function drawCoupleAndSprites(now) {
  const sc = Math.max(1.05, Math.min(1.65, w / 960));
  const bx = w < 720 ? w * 0.14 : Math.max(150, Math.min(w * 0.23, 310));
  const by = h * 0.77;
  const hop = Math.round(Math.sin(now * 0.0028) * 2);

  ctx.save();
  ctx.fillStyle = "rgba(10, 7, 20, 0.45)";
  ctx.beginPath(); ctx.ellipse(bx + 115 * sc, by + 62 * sc, 118 * sc, 16 * sc, 0, 0, Math.PI * 2); ctx.fill();

  ctx.drawImage(coupleSprite, bx, by - 10 * sc, coupleSprite.width * sc, coupleSprite.height * sc);

  const buns = [
    { sp: motitaSprite,   dx: 108, dy: 24 },
    { sp: mimiSprite,     dx: 144, dy: 25 },
    { sp: canelitaSprite, dx: 180, dy: 24 },
  ];
  for (const b of buns) {
    ctx.drawImage(b.sp, bx + b.dx * sc, by + (b.dy + hop * 0.4) * sc, b.sp.width * sc, b.sp.height * sc);
  }
  ctx.restore();
}

function explode(x, y, pal) {
  const cols = pal || PALETTES[0];
  for (let i = 0; i < 64; i++) {
    const a = (Math.PI * 2 * i) / 64, sp = 1.7 + (i % 3) * 1.1;
    sparks.push({ x, y, px: x, py: y, vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, alpha: 1, decay: 0.011 + Math.random() * 0.005, col: cols[i % cols.length] });
  }
}

function launchRocket(tx = null) {
  rockets.push({ x: tx ?? w * (0.52 + Math.random() * 0.40), y: h * 0.68, vy: -(4.9 + Math.random() * 1.5), ty: h * (0.14 + Math.random() * 0.22), pal: PALETTES[Math.floor(Math.random() * PALETTES.length)] });
}

function salvoFuegos(rounds = 9) {
  explode(w * 0.72, h * 0.24, PALETTES[0]); explode(w * 0.85, h * 0.30, PALETTES[1]);
  for (let i = 0; i < rounds; i++) setTimeout(() => launchRocket(w * (0.52 + Math.random() * 0.40)), i * 310);
}

canvas?.addEventListener("pointerdown", (e) => explode(e.clientX, e.clientY, PALETTES[Math.floor(Math.random() * PALETTES.length)]));

function loop(now = performance.now()) {
  const dt = Math.min(36, Math.max(8, now - lastNow));
  lastNow = now; const s = dt / 16.67;

  if (ctx) {
    if (sceneCache) ctx.drawImage(sceneCache, 0, 0, w, h);
    for (const st of stars) {
      const a = 0.35 + 0.65 * Math.abs(Math.sin(now * 0.002 + st.phase));
      ctx.fillStyle = `rgba(255, 246, 220, ${a})`;
      ctx.beginPath(); ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2); ctx.fill();
    }
    if (lanterns.length < 8) lanterns.push({ x: w * (0.46 + Math.random() * 0.44), y: h * (0.52 + Math.random() * 0.20), vy: -0.25, phase: Math.random() * 6 });

    ctx.save(); ctx.globalCompositeOperation = "lighter";
    for (let i = lanterns.length - 1; i >= 0; i--) {
      const l = lanterns[i]; l.y += l.vy * s; l.x += Math.sin(now * 0.0013 + l.phase) * 0.28 * s;
      ctx.drawImage(glowGold, l.x - 18, l.y - 18, 36, 36);
      ctx.fillStyle = "#ff9f64"; ctx.fillRect(l.x - 5, l.y - 6, 10, 12);
      if (l.y < h * 0.14) lanterns.splice(i, 1);
    }
    if (now - lastRocket > 1750) { lastRocket = now; launchRocket(); }
    for (let i = rockets.length - 1; i >= 0; i--) {
      const r = rockets[i]; r.y += r.vy * s; r.vy += 0.088 * s;
      ctx.strokeStyle = r.pal[0]; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(r.x, r.y); ctx.lineTo(r.x, r.y + 13); ctx.stroke();
      if (r.vy >= -0.3 || r.y <= r.ty) { explode(r.x, r.y, r.pal); rockets.splice(i, 1); }
    }
    if (sparks.length > 960) sparks.splice(0, sparks.length - 960);
    for (let i = sparks.length - 1; i >= 0; i--) {
      const p = sparks[i]; p.px = p.x; p.py = p.y; p.x += p.vx * s; p.y += p.vy * s;
      p.vx *= 0.982; p.vy = p.vy * 0.982 + 0.048 * s; p.alpha -= p.decay * s;
      if (p.alpha <= 0.02) { sparks.splice(i, 1); continue; }
      ctx.globalAlpha = p.alpha; ctx.strokeStyle = p.col; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(p.px, p.py); ctx.lineTo(p.x, p.y); ctx.stroke();
    }
    for (const f of fireflies) {
      f.x += f.vx * s; f.y += f.vy * s;
      if (f.x < 0) f.x = w; if (f.x > w) f.x = 0;
      if (f.y < h * 0.60) f.y = h * 0.96; if (f.y > h * 0.98) f.y = h * 0.64;
      const pulse = 0.25 + 0.75 * Math.pow((Math.sin(now * 0.003 + f.phase) + 1) * 0.5, 2);
      ctx.globalAlpha = pulse * 0.8; ctx.drawImage(glowGold, f.x - 11, f.y - 11, 22, 22);
    }
    ctx.restore();
    drawIdenticalCast(now);
  }
  requestAnimationFrame(loop);
}
requestAnimationFrame(loop);

function updateCountdown() {
  const now = new Date(), next = new Date(now.getFullYear() + 1, 0, 1, 0, 0, 0), diff = Math.max(0, next - now);
  const set = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v).padStart(2, "0"); };
  set("cd-days", Math.floor(diff / 86400000)); set("cd-hours", Math.floor((diff % 86400000) / 3600000));
  set("cd-mins", Math.floor((diff % 3600000) / 60000)); set("cd-secs", Math.floor((diff % 60000) / 1000));
}
setInterval(updateCountdown, 1000); updateCountdown();

function showToast(msg) {
  const el = document.getElementById("sky-toast"); if (!el) return;
  el.textContent = msg; el.hidden = false; clearTimeout(window.__t); window.__t = setTimeout(() => { el.hidden = true; }, 3000);
}

const bgMusic = document.getElementById("bg-music"), btnAudio = document.getElementById("btn-audio");
const videoModal = document.getElementById("video-modal"), nyVideo = document.getElementById("ny-video");
if (bgMusic) { bgMusic.src = AUDIO_SRC; bgMusic.volume = 0.45; }

btnAudio?.addEventListener("click", async () => {
  if (!bgMusic) return;
  if (!bgMusic.paused) { userMuted = true; bgMusic.pause(); btnAudio.textContent = "?? Audio: OFF"; }
  else { userMuted = false; try { await bgMusic.play(); btnAudio.textContent = "?? Audio: ON"; } catch (_) { showToast("Revisa static/audio/instrumental.mp3"); } }
});
window.addEventListener("pointerdown", () => {
  if (!userMuted && bgMusic && bgMusic.paused && (!videoModal || videoModal.hidden)) {
    bgMusic.play().then(() => { if (btnAudio) btnAudio.textContent = "?? Audio: ON"; }).catch(() => {});
  }
}, { once: true });

document.getElementById("btn-salva")?.addEventListener("click", () => salvoFuegos(10));
const toastModal = document.getElementById("toast-modal");
document.getElementById("btn-brindis")?.addEventListener("click", () => { if (toastModal) toastModal.hidden = false; });
document.getElementById("close-modal")?.addEventListener("click", () => { if (toastModal) toastModal.hidden = true; });
document.getElementById("btn-modal-salva")?.addEventListener("click", () => { if (toastModal) toastModal.hidden = true; salvoFuegos(14); });

document.getElementById("btn-video")?.addEventListener("click", () => {
  if (!videoModal) return; bgMusic?.pause(); videoModal.hidden = false;
  if (nyVideo) { nyVideo.src = VIDEO_SRC; nyVideo.load(); nyVideo.play().catch(() => {}); }
});
document.getElementById("close-video-modal")?.addEventListener("click", () => {
  if (videoModal) videoModal.hidden = true; nyVideo?.pause(); if (!userMuted) bgMusic?.play().catch(() => {});
});

function escapeHtml(s) { return String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;"); }
function renderWishes(list) {
  const c = document.getElementById("wish-list"); if (!c) return;
  const pill = document.getElementById("wish-count"); if (pill) pill.textContent = `${list.length} deseos`;
  const items = activeFilter === "Todas" ? list : list.filter((w) => w.categoria === activeFilter);
  c.innerHTML = items.length ? items.map((w) => `<div class="wish-item"><strong>${escapeHtml(w.autor)} ? ${escapeHtml(w.dedicado_a)}:</strong> ${escapeHtml(w.mensaje)}</div>`).join("") : `<div class="wish-item">A?n no hay deseos aqu?.</div>`;
}
async function loadWishes() {
  try { const r = await fetch("/api/deseos"); const d = await r.json(); allWishes = Array.isArray(d.deseos) ? d.deseos : []; } catch (_) { allWishes = []; }
  renderWishes(allWishes);
}
document.getElementById("wish-form")?.addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    autor: document.getElementById("wish-autor")?.value.trim() || "",
    dedicado_a: document.getElementById("wish-para")?.value.trim() || "",
    categoria: document.getElementById("wish-cat")?.value.trim() || "Deseo",
    mensaje: document.getElementById("wish-msg")?.value.trim() || "",
  };
  if (!payload.autor || !payload.dedicado_a || !payload.mensaje) return;
  const r = await fetch("/api/deseos", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
  if (r.ok) { e.target.reset(); lanterns.push({ x: w * 0.62, y: h * 0.68, vy: -0.34, phase: Math.random() * 6 }); salvoFuegos(7); showToast("Linterna enviada para " + payload.dedicado_a); loadWishes(); }
});
loadWishes();
