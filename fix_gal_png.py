from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="replace")

# 1. Reemplazar el dibujo de la galaxia por una fusión orgánica sin recorte ovalado
gal_re = re.compile(
    r'      const gx = w \* 0\.5 \+ ptrX \* 22, gy = h \* 0\.42 \+ ptrY \* 14;[\s\S]*?ctx\.globalAlpha = 1;',
    re.S
)

org_gal = """      const gx = w * 0.5 + ptrX * 26, gy = h * 0.43 + ptrY * 16;

      // Niebla cósmica difusa integrada al cielo (sin borde de PNG)
      ctx.save();
      ctx.globalCompositeOperation = "screen";
      const outerFog = ctx.createRadialGradient(gx, gy, 10, gx, gy, Math.max(w, h) * 0.44);
      outerFog.addColorStop(0.0, "rgba(255, 244, 212, 0.24)");
      outerFog.addColorStop(0.22, "rgba(182, 118, 255, 0.14)");
      outerFog.addColorStop(0.52, "rgba(255, 134, 196, 0.06)");
      outerFog.addColorStop(1.0, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = outerFog;
      ctx.fillRect(0, 0, w, h);

      // Núcleo suave con respiración
      const pulse = 1 + 0.07 * Math.sin(now * 0.0024);
      const coreR = Math.min(w, h) * 0.34 * pulse;
      if (galCoreSprite) {
        ctx.globalAlpha = 0.52;
        ctx.drawImage(galCoreSprite, gx - coreR * 0.5, gy - coreR * 0.52, coreR, coreR * 0.62);
      }

      // Brazos abiertos y dinámicos (sin aplastar en disco rígido)
      for (let i = 0; i < galaxy.length; i++) {
        const g = galaxy[i];
        const speedMul = 3.2 + 1.1 * Math.sin(now * 0.0006 + i * 0.015);
        const a = g.angle + now * g.speed * speedMul;
        const rad = g.r * (0.94 + 0.06 * Math.sin(now * 0.001 + g.r * 0.02));
        const x = gx + Math.cos(a) * rad * 1.18;
        const y = gy + Math.sin(a) * rad * 0.44 + g.y * 0.55;

        if (g.cloud && galNebSprite) {
          const cs = g.size * 24 * pulse;
          ctx.globalAlpha = 0.19;
          ctx.drawImage(galNebSprite, x - cs * 0.5, y - cs * 0.5, cs, cs);
        } else {
          const aPrev = a - 0.065;
          const px = gx + Math.cos(aPrev) * rad * 1.18;
          const py = gy + Math.sin(aPrev) * rad * 0.44 + g.y * 0.55;
          const edgeFade = Math.max(0, 1 - (g.r / 420));
          const tw = 0.55 + 0.45 * Math.sin(now * 0.003 + i * 0.37);
          ctx.globalAlpha = Math.max(0.08, Math.min(0.88, (0.25 + edgeFade * 0.75) * tw));
          ctx.strokeStyle = g.col;
          ctx.lineWidth = Math.max(0.7, g.size * 0.95);
          ctx.beginPath();
          ctx.moveTo(px, py);
          ctx.lineTo(x, y);
          ctx.stroke();
        }
      }
      ctx.restore();
      ctx.globalAlpha = 1;"""

if gal_re.search(src):
    src = gal_re.sub(org_gal, src, count=1)

# 2. Suavizar el fondo del canvas para que el rastro no forme anillos duros
src = src.replace(
    'ctx.fillStyle = "rgba(6, 4, 16, 0.26)";',
    'ctx.fillStyle = "rgba(6, 4, 16, 0.42)";'
)

p.write_text(src, encoding="utf-8")
compile(src, "app.py", "exec")
print("GALAXIA_SIN_PNG_OK")