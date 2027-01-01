from pathlib import Path
import shutil

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="replace")

# Respaldo rápido antes de tocar
shutil.copy2(p, Path("app.py.bak"))

start_marker = "    const canvas = document.getElementById(\"sky-canvas\");"
end_marker = "  </script>\n</body>"

s_idx = src.find(start_marker)
e_idx = src.find(end_marker)

if s_idx == -1 or e_idx == -1:
    raise RuntimeError("No se encontraron los marcadores del script principal en app.py")

clean_js = r"""    const canvas = document.getElementById("sky-canvas");
    const ctx = canvas.getContext("2d");
    let w = 0, h = 0;
    let stars = [], galaxy3D = [], fireflies = [], rockets = [], sparks = [], lanterns = [], city = [];
    let holdTimer = null, lastNow = performance.now(), shapeIdx = 0;

    function buildCity() {
      city = [];
      let x = 0, seed = 2027;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
      while (x < w + 40) {
        const bw = 10 + Math.floor(rnd() * 18);
        const bh = 16 + Math.floor(rnd() * 52);
        const wins = [];
        for (let wy = 6; wy < bh - 6; wy += 7) {
          for (let wx = 3; wx < bw - 4; wx += 6) {
            if (rnd() < 0.35) wins.push([wx, wy]);
          }
        }
        city.push({ x, bw, bh, wins });
        x += bw + 1;
      }
    }

    function buildGalaxy3D() {
      galaxy3D = [];
      let seed = 8821;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
      const arms = 4;
      for (let i = 0; i < 1100; i++) {
        const isCore = i < 220;
        const r = isCore ? Math.pow(rnd(), 1.6) * 78 : 35 + Math.pow(rnd(), 0.72) * 340;
        const arm = i % arms;
        const twist = r * 0.021 + (arm * Math.PI * 2) / arms;
        const scatter = (rnd() + rnd() - 1) * (isCore ? 0.55 : 0.34);
        const speed = 0.00058 / (1 + r * 0.011);
        const warm = rnd();
        galaxy3D.push({
          r,
          angle: twist + scatter,
          speed,
          y: (rnd() + rnd() - 1) * (isCore ? 14 : 26 + r * 0.06),
          size: isCore ? 0.9 + rnd() * 1.8 : 0.45 + rnd() * 1.5,
          dust: !isCore && rnd() < 0.22,
          col: isCore
            ? (warm < 0.65 ? "#fff1c2" : "#ffd2ea")
            : (warm < 0.45 ? "#cbb0ff" : (warm < 0.78 ? "#ffaad0" : "#9ed8ff"))
        });
      }
    }

    function resize() {
      const dpr = Math.min(devicePixelRatio || 1, 2);
      w = innerWidth; h = innerHeight;
      canvas.width = w * dpr; canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      stars = Array.from({ length: 260 }, () => ({
        x: Math.random() * w,
        y: Math.random() * h * 0.88,
        r: Math.random() * 1.4 + 0.35,
        p: Math.random() * 6.28
      }));
      fireflies = Array.from({ length: 28 }, () => ({
        x: Math.random() * w,
        y: h * (0.28 + Math.random() * 0.55),
        vx: (Math.random() - 0.5) * 0.25,
        vy: (Math.random() - 0.5) * 0.2,
        p: Math.random() * 6.28,
        r: 1.5 + Math.random() * 1.5
      }));
      buildGalaxy3D();
      buildCity();
    }
    addEventListener("resize", resize);
    resize();

    function spawnShapeBurst(x, y, shape) {
      const pal = ["#fff3c4", "#ff9ec4", "#b68cff", "#ffd18a", "#9ce8ff"];
      const pts = [];
      if (shape === "heart") {
        for (let i = 0; i < 64; i++) {
          const t = (i / 64) * Math.PI * 2;
          const vx = 16 * Math.pow(Math.sin(t), 3) * 0.19;
          const vy = -(13 * Math.cos(t) - 5 * Math.cos(2*t) - 2 * Math.cos(3*t) - Math.cos(4*t)) * 0.19;
          pts.push({ vx, vy, col: "#ff9ec4" });
        }
      } else if (shape === "star") {
        for (let i = 0; i < 60; i++) {
          const t = (i / 60) * Math.PI * 2;
          const rad = (i % 12 < 6 ? 3.6 : 1.5);
          pts.push({ vx: Math.cos(t) * rad, vy: Math.sin(t) * rad, col: "#fff2c6" });
        }
      } else {
        for (let i = 0; i < 72; i++) {
          const a = (Math.PI * 2 * i) / 72;
          const sp = i % 3 === 0 ? 1.5 : 3.4;
          pts.push({ vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, col: pal[i % pal.length] });
        }
      }
      for (const pt of pts) {
        sparks.push({ x, y, vx: pt.vx, vy: pt.vy, life: 1.0, col: pt.col, trail: [] });
      }
    }

    function launchRocket(targetX, targetY) {
      const shapes = ["heart", "ring", "star"];
      const shape = shapes[shapeIdx++ % shapes.length];
      rockets.push({
        x: targetX + (Math.random() - 0.5) * 90,
        y: h * 0.89,
        tx: targetX,
        ty: targetY,
        vy: -7.5 - Math.random() * 2.2,
        shape,
        trail: []
      });
    }

    function salvo() {
      for (let i = 0; i < 5; i++) {
        setTimeout(() => launchRocket(w * (0.18 + Math.random() * 0.64), h * (0.18 + Math.random() * 0.26)), i * 240);
      }
    }

    function launchLantern() {
      lanterns.push({
        x: w * (0.22 + Math.random() * 0.56),
        y: h * 0.84,
        vy: -0.9 - Math.random() * 0.45,
        p: Math.random() * 6.28
      });
    }

    canvas.addEventListener("pointerdown", e => {
      launchRocket(e.clientX, Math.min(e.clientY, h * 0.62));
      holdTimer = setInterval(() => launchRocket(e.clientX + (Math.random() - 0.5) * 140, h * (0.18 + Math.random() * 0.28)), 260);
    });
    addEventListener("pointerup", () => { clearInterval(holdTimer); holdTimer = null; });

    function loop(now = performance.now()) {
      const dt = Math.min(36, Math.max(8, now - lastNow));
      lastNow = now;
      const s = dt / 16.67;

      ctx.fillStyle = "rgba(6, 4, 16, 0.26)";
      ctx.fillRect(0, 0, w, h);

      // Luna
      const mx = w * 0.88, my = h * 0.2;
      const mg = ctx.createRadialGradient(mx, my, 4, mx, my, 64);
      mg.addColorStop(0, "rgba(255,246,214,0.95)");
      mg.addColorStop(0.35, "rgba(255,224,164,0.22)");
      mg.addColorStop(1, "rgba(255,224,164,0)");
      ctx.fillStyle = mg; ctx.beginPath(); ctx.arc(mx, my, 64, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#fff6d8"; ctx.beginPath(); ctx.arc(mx, my, 9, 0, Math.PI * 2); ctx.fill();

      // Estrellas
      for (const st of stars) {
        const a = 0.25 + 0.72 * Math.abs(Math.sin(now * 0.0018 + st.p));
        ctx.fillStyle = `rgba(255,248,236,${a})`;
        ctx.beginPath(); ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2); ctx.fill();
      }

      // Galaxia espiral realista (núcleo difuso + rotación diferencial)
      const gx = w * 0.5, gy = h * 0.43;
      const tilt = 0.48;
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      const coreGlow = ctx.createRadialGradient(gx, gy, 2, gx, gy, Math.min(w, h) * 0.24);
      coreGlow.addColorStop(0.0, "rgba(255, 242, 206, 0.24)");
      coreGlow.addColorStop(0.45, "rgba(176, 120, 255, 0.11)");
      coreGlow.addColorStop(1.0, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = coreGlow;
      ctx.beginPath();
      ctx.ellipse(gx, gy, Math.min(w, h) * 0.34, Math.min(w, h) * 0.14, -0.18, 0, Math.PI * 2);
      ctx.fill();

      for (const g of galaxy3D) {
        const a = g.angle + now * g.speed;
        const x3 = Math.cos(a) * g.r;
        const z3 = Math.sin(a) * g.r;
        const depth = 1 / (1 + z3 * 0.0011);
        const px = gx + x3 * depth;
        const py = gy + (z3 * tilt + g.y) * depth;
        if (g.dust) {
          const rad = g.size * depth * 11;
          const dg = ctx.createRadialGradient(px, py, 0.5, px, py, rad);
          dg.addColorStop(0, "rgba(184, 134, 255, 0.075)");
          dg.addColorStop(1, "rgba(0, 0, 0, 0)");
          ctx.fillStyle = dg;
          ctx.beginPath(); ctx.arc(px, py, rad, 0, Math.PI * 2); ctx.fill();
        } else {
          const tw = 0.65 + 0.35 * Math.sin(now * 0.002 + g.r * 0.07 + g.angle);
          ctx.globalAlpha = Math.max(0.16, Math.min(0.92, depth * tw));
          ctx.fillStyle = g.col;
          ctx.beginPath(); ctx.arc(px, py, g.size * depth, 0, Math.PI * 2); ctx.fill();
        }
      }
      ctx.restore();
      ctx.globalAlpha = 1;

      // Estrellas fugaces sutiles
      const shootPhase = (now % 5400) / 5400;
      if (shootPhase < 0.16) {
        const p = shootPhase / 0.16;
        const sx = w * 0.16 + p * w * 0.44;
        const sy = h * 0.12 + p * h * 0.18;
        const grad = ctx.createLinearGradient(sx, sy, sx - 90, sy - 36);
        grad.addColorStop(0, "rgba(255, 248, 224, 0.95)");
        grad.addColorStop(1, "rgba(255, 248, 224, 0)");
        ctx.strokeStyle = grad; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx - 90, sy - 36); ctx.stroke();
      }

      // Luciérnagas
      for (const ff of fireflies) {
        ff.x += (ff.vx + Math.sin(now * 0.0012 + ff.p) * 0.16) * s;
        ff.y += (ff.vy + Math.cos(now * 0.0014 + ff.p) * 0.12) * s;
        if (ff.x < 0) ff.x = w; if (ff.x > w) ff.x = 0;
        if (ff.y < h * 0.22) ff.y = h * 0.84; if (ff.y > h * 0.86) ff.y = h * 0.24;
        const glowA = 0.2 + 0.55 * Math.abs(Math.sin(now * 0.003 + ff.p));
        const fg = ctx.createRadialGradient(ff.x, ff.y, 0.5, ff.x, ff.y, ff.r * 5);
        fg.addColorStop(0, `rgba(255, 232, 145, ${glowA})`);
        fg.addColorStop(1, "rgba(255, 190, 110, 0)");
        ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(ff.x, ff.y, ff.r * 5, 0, Math.PI * 2); ctx.fill();
      }

      // Cohetes con estela
      rockets = rockets.filter(rk => {
        rk.trail.push([rk.x, rk.y]);
        if (rk.trail.length > 8) rk.trail.shift();
        rk.x += (rk.tx - rk.x) * 0.03 * s;
        rk.y += rk.vy * s;
        rk.vy += 0.09 * s;
        ctx.strokeStyle = "rgba(255, 224, 150, 0.7)";
        ctx.lineWidth = 2;
        ctx.beginPath();
        rk.trail.forEach(([tx, ty], i) => i ? ctx.lineTo(tx, ty) : ctx.moveTo(tx, ty));
        ctx.stroke();
        if (rk.vy >= -0.8 || rk.y <= rk.ty) {
          spawnShapeBurst(rk.x, rk.y, rk.shape);
          return false;
        }
        return true;
      });

      // Chispas realistas con estela
      sparks = sparks.filter(p => {
        p.trail.push([p.x, p.y]);
        if (p.trail.length > 5) p.trail.shift();
        p.x += p.vx * s; p.y += p.vy * s;
        p.vx *= 0.985; p.vy = p.vy * 0.985 + 0.038 * s;
        p.life -= 0.014 * s;
        ctx.globalAlpha = Math.max(0, p.life);
        ctx.strokeStyle = p.col; ctx.lineWidth = 1.8;
        ctx.beginPath();
        p.trail.forEach(([tx, ty], i) => i ? ctx.lineTo(tx, ty) : ctx.moveTo(tx, ty));
        ctx.stroke();
        return p.life > 0.03;
      });
      ctx.globalAlpha = 1;

      // Linternas lanzadas
      lanterns = lanterns.filter(l => {
        l.y += l.vy * s;
        l.x += Math.sin(now * 0.002 + l.p) * 0.5 * s;
        const lg = ctx.createRadialGradient(l.x, l.y, 2, l.x, l.y, 38);
        lg.addColorStop(0, "rgba(255, 222, 130, 0.95)");
        lg.addColorStop(1, "rgba(255, 118, 86, 0)");
        ctx.fillStyle = lg; ctx.beginPath(); ctx.arc(l.x, l.y, 38, 0, Math.PI * 2); ctx.fill();
        ctx.fillStyle = "#ffe59e"; ctx.fillRect(l.x - 6, l.y - 8, 12, 16);
        return l.y > -45;
      });

      // Skyline
      const baseY = h * 0.89;
      ctx.fillStyle = "#070512"; ctx.fillRect(0, baseY, w, h - baseY);
      for (const b of city) {
        ctx.fillStyle = "#0d091c"; ctx.fillRect(b.x, baseY - b.bh, b.bw, b.bh);
        ctx.fillStyle = "rgba(255,216,120,0.72)";
        for (const [wx, wy] of b.wins) ctx.fillRect(b.x + wx, baseY - b.bh + wy, 2.2, 2.4);
      }

      requestAnimationFrame(loop);
    }
    requestAnimationFrame(loop);

    // Tilt 3D suave en linterna y cápsula
    document.querySelectorAll(".tilt-3d").forEach(el => {
      el.addEventListener("pointermove", e => {
        const r = el.getBoundingClientRect();
        const rx = ((e.clientY - r.top) / r.height - 0.5) * -9;
        const ry = ((e.clientX - r.left) / r.width - 0.5) * 11;
        el.style.transform = `rotateX(${rx.toFixed(1)}deg) rotateY(${ry.toFixed(1)}deg)`;
      });
      el.addEventListener("pointerleave", () => { el.style.transform = ""; });
    });

    // Tarjetas orbitales limpias
    const pm = document.getElementById("promise-modal");
    const openPromise = (dateTxt, title, body) => {
      document.getElementById("pm-date").textContent = dateTxt;
      document.getElementById("pm-title").textContent = title;
      document.getElementById("pm-body").textContent = body;
      pm.hidden = false;
    };
    const closePm = document.getElementById("close-promise");
    if (closePm) closePm.onclick = () => { pm.hidden = true; };

    const fixedCards = [
      { label: "\u{1F942} Feliz A\u00f1o Nuevo 2027", date: "01 ENE 2027", title: "Brindo por nosotros", body: "Que este 2027 nos traiga calma, risas y metas cumplidas." },
      { label: "\u{1F380} Te amo", date: "SIEMPRE", title: "Mi bella flor de cerezo", body: "Gracias por estar en cada etapa y hacer que todo tenga sentido." },
      { label: "\u2744 Mi destino eres t\u00fa", date: "PROMESAS 2027", title: "Promesas para 2027", body: "Cuidarnos, escucharnos y volver realidad nuestros deseos." },
    ];
    let orbitItems = [...fixedCards];
    const layer = document.getElementById("orbit-layer");
    const orbitBtns = [];

    function renderOrbit(now) {
      if (layer) {
        while (orbitBtns.length < orbitItems.length) {
          const b = document.createElement("button");
          b.type = "button"; b.className = "orbit-card";
          layer.appendChild(b); orbitBtns.push(b);
        }
        const cx = innerWidth * 0.5, cy = innerHeight * 0.37;
        orbitItems.forEach((item, i) => {
          const b = orbitBtns[i];
          b.textContent = item.label;
          b.onclick = () => openPromise(item.date, item.title, item.body);
          const ang = now * 0.00024 + (i / orbitItems.length) * Math.PI * 2;
          const rx = Math.min(innerWidth * 0.34, 330);
          const ry = Math.min(innerHeight * 0.13, 92);
          const x = cx + Math.cos(ang) * rx;
          const y = Math.min(innerHeight * 0.54, cy + Math.sin(ang) * ry);
          b.style.left = `${x}px`; b.style.top = `${y}px`;
          b.style.transform = `translate(-50%, -50%) scale(${(0.92 + 0.12 * Math.sin(ang)).toFixed(2)})`;
        });
      }
      requestAnimationFrame(renderOrbit);
    }
    requestAnimationFrame(renderOrbit);

    function tickCD() {
      const n = new Date(), t = new Date(n.getFullYear() + 1, 0, 1, 0, 0, 0), d = Math.max(0, t - n);
      const put = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v).padStart(2, "0"); };
      put("cd-d", Math.floor(d / 86400000));
      put("cd-h", Math.floor((d % 86400000) / 3600000));
      put("cd-m", Math.floor((d % 3600000) / 60000));
      put("cd-s", Math.floor((d % 60000) / 1000));
    }
    setInterval(tickCD, 1000); tickCD();

    const msgEl = document.getElementById("w-msg"), lenEl = document.getElementById("w-len");
    if (msgEl && lenEl) msgEl.addEventListener("input", () => lenEl.textContent = `${msgEl.value.length}/280`);

    const esc = s => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
    let allWishes = [], activeCat = "Todas";

    function syncOrbitWithWishes() {
      const wCards = allWishes
        .filter(w => (w.msg || w.deseo || "").trim())
        .slice(0, 4)
        .map(w => ({
          label: `\u{1F3EE} ${w.to || "2027"}: ${(w.msg || w.deseo || "").slice(0, 18)}`,
          date: w.fecha || "CÁPSULA 2027",
          title: `${w.from || "Alguien"} → ${w.to || "2027"}`,
          body: w.msg || w.deseo || ""
        }));
      orbitItems = [...fixedCards, ...wCards];
    }

    function renderFilters() {
      const row = document.getElementById("cat-filter-row");
      if (!row) return;
      const cats = ["Todas", ...new Set(allWishes.map(w => w.cat || w.categoria || "Libre"))];
      row.innerHTML = cats.map(c =>
        `<button type="button" class="filter-btn ${c === activeCat ? "active" : ""}" data-cat="${esc(c)}">${esc(c)}</button>`
      ).join("");
      row.querySelectorAll("button").forEach(b => b.onclick = () => { activeCat = b.dataset.cat; renderList(); });
    }

    function renderList() {
      const listEl = document.getElementById("w-list");
      if (!listEl) return;
      const rows = activeCat === "Todas" ? allWishes : allWishes.filter(w => (w.cat || w.categoria || "Libre") === activeCat);
      const cntEl = document.getElementById("w-count");
      if (cntEl) cntEl.textContent = `${allWishes.length} deseos`;
      if (!rows.length) { listEl.textContent = "Aún no hay deseos aquí."; return; }
      listEl.innerHTML = rows.map(w => {
        const id = w.id || "";
        const from = w.from || w.de || "Alguien";
        const to = w.to || w.para || "2027";
        const msg = w.msg || w.deseo || "";
        const done = Boolean(w.cumplido);
        return `<div class="wish-entry ${done ? "done" : ""}">
          <div><strong>${esc(from)} → ${esc(to)}:</strong> ${esc(msg)}</div>
          ${id ? `<div class="wish-actions">
            <button type="button" class="mini-btn" data-act="done" data-id="${esc(id)}">✓</button>
            <button type="button" class="mini-btn" data-act="del" data-id="${esc(id)}">🗑</button>
          </div>` : ""}
        </div>`;
      }).join("");
      listEl.querySelectorAll(".mini-btn").forEach(btn => {
        btn.onclick = async () => {
          const id = btn.dataset.id;
          if (btn.dataset.act === "done") await fetch(`/api/deseos/${encodeURIComponent(id)}`, { method: "PATCH" });
          else await fetch(`/api/deseos/${encodeURIComponent(id)}`, { method: "DELETE" });
          fetchW();
        };
      });
    }

    async function fetchW() {
      try {
        const res = await fetch("/api/deseos");
        if (!res.ok) return;
        const data = await res.json();
        allWishes = Array.isArray(data) ? data : (data.deseos || []);
        syncOrbitWithWishes(); renderFilters(); renderList();
      } catch (_) {}
    }

    const formEl = document.getElementById("wish-form");
    if (formEl) {
      formEl.onsubmit = async e => {
        e.preventDefault();
        const payload = {
          from: document.getElementById("w-from").value.trim(),
          to: document.getElementById("w-to").value.trim(),
          cat: document.getElementById("w-cat").value.trim() || "Libre",
          msg: msgEl.value.trim(),
        };
        const res = await fetch("/api/deseos", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        if (res.ok) {
          const data = await res.json();
          allWishes = Array.isArray(data) ? data : (data.deseos || allWishes);
          syncOrbitWithWishes(); renderFilters(); renderList();
        }
        e.target.reset(); if (lenEl) lenEl.textContent = "0/280";
        launchLantern(); salvo();
      };
    }
    fetchW();

    const btnFx = document.getElementById("btn-fx");
    if (btnFx) btnFx.onclick = salvo;
    const bgm = document.getElementById("bgm"), btnAudio = document.getElementById("btn-audio");
    if (btnAudio && bgm) {
      btnAudio.onclick = async () => {
        if (bgm.paused) {
          try { await bgm.play(); btnAudio.textContent = "\u{1F50A} Audio: ON"; }
          catch (_) { btnAudio.textContent = "\u{1F507} Sin audio"; }
        } else { bgm.pause(); btnAudio.textContent = "\u{1F507} Audio: OFF"; }
      };
    }
    const toastM = document.getElementById("toast-modal");
    if (toastM) {
      document.getElementById("btn-toast").onclick = () => toastM.hidden = false;
      document.getElementById("close-toast").onclick = () => toastM.hidden = true;
    }
    const vidM = document.getElementById("video-modal"), vid = document.getElementById("vid");
    if (vidM && vid) {
      document.getElementById("btn-video").onclick = () => { if (bgm) bgm.pause(); if (btnAudio) btnAudio.textContent = "\u{1F507} Audio: OFF"; vidM.hidden = false; vid.play().catch(()=>{}); };
      document.getElementById("close-video").onclick = () => { vid.pause(); vidM.hidden = true; };
    }
"""

src = src[:s_idx] + clean_js + "\n" + src[e_idx:]
p.write_text(src, encoding="utf-8")
compile(src, "app.py", "exec")
print("SCRIPT_LIMPIO_Y_COMPILADO_OK")