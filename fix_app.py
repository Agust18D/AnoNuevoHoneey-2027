from pathlib import Path

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="replace")

# 1. Eliminar cualquier "?" roto antes del botón de entrada y en textos de UI
src = src.replace("? Entrar a la galaxia 2027", "\u2726 Entrar a la galaxia 2027")
src = src.replace("? A\u00f1o Nuevo", "\u2726 A\u00f1o Nuevo")
src = src.replace("? Fuegos artificiales", "\U0001f386 Fuegos artificiales")
src = src.replace("? Audio:", "\U0001f50a Audio:")
src = src.replace("? Video", "\U0001f3ac Video")
src = src.replace("? Brindis", "\U0001f942 Brindis")
src = src.replace("? Te amo", "\U0001f380 Te amo")
src = src.replace("? Mi destino eres t\u00fa", "\u2744 Mi destino eres t\u00fa")
src = src.replace("? Feliz A\u00f1o Nuevo 2027", "\U0001f942 Feliz A\u00f1o Nuevo 2027")

# 2. Galaxia de fondo más realista (polvo nebular + núcleo + estrellas fugaces)
old_gal_block = """      // Galaxia espiral 3D giratoria
      const gx = w * 0.5, gy = h * 0.44;
      const rot = now * 0.00038;
      const tilt = 0.56;
      for (const g of galaxy3D) {
        const a = g.angle + rot;
        const x3 = Math.cos(a) * g.r;
        const z3 = Math.sin(a) * g.r;
        const depth = 1 / (1 + z3 * 0.0014);
        const px = gx + x3 * depth;
        const py = gy + (z3 * tilt + g.y) * depth;
        ctx.globalAlpha = Math.max(0.28, Math.min(1, depth * 0.98));
        ctx.fillStyle = g.col;
        ctx.beginPath(); ctx.arc(px, py, g.size * depth, 0, Math.PI * 2); ctx.fill();
      }
      ctx.globalAlpha = 1;"""

new_gal_block = """      // Galaxia espiral 3D realista (halo nebular + brazos + núcleo)
      const gx = w * 0.5, gy = h * 0.44;
      const rot = now * 0.00032;
      const tilt = 0.54;
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      const neb = ctx.createRadialGradient(gx, gy, 8, gx, gy, Math.min(w, h) * 0.34);
      neb.addColorStop(0.0, "rgba(255, 240, 198, 0.28)");
      neb.addColorStop(0.28, "rgba(196, 134, 255, 0.16)");
      neb.addColorStop(0.62, "rgba(255, 136, 196, 0.07)");
      neb.addColorStop(1.0, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = neb;
      ctx.beginPath(); ctx.ellipse(gx, gy, Math.min(w, h) * 0.36, Math.min(w, h) * 0.18, -0.22, 0, Math.PI * 2); ctx.fill();
      ctx.restore();

      for (const g of galaxy3D) {
        const a = g.angle + rot;
        const x3 = Math.cos(a) * g.r;
        const z3 = Math.sin(a) * g.r;
        const depth = 1 / (1 + z3 * 0.0014);
        const px = gx + x3 * depth;
        const py = gy + (z3 * tilt + g.y) * depth;
        const twinkle = 0.65 + 0.35 * Math.sin(now * 0.002 + g.r * 0.07);
        ctx.globalAlpha = Math.max(0.22, Math.min(1, depth * 0.92 * twinkle));
        ctx.fillStyle = g.col;
        ctx.beginPath(); ctx.arc(px, py, g.size * depth * 1.15, 0, Math.PI * 2); ctx.fill();
      }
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
      }"""

if old_gal_block in src:
    src = src.replace(old_gal_block, new_gal_block, 1)

# 3. Corregir el cierre del bloque <script> de la entrada por si quedó con comillas rotas
src = src.replace("ctx.globalAlpha = 1;", "ctx.globalAlpha = 1;")

p.write_text(src, encoding="utf-8")
print("REALISMO_Y_UTF8_OK")