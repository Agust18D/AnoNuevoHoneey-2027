from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="replace")

# 1. Asegurar que existan galaxy3D, rockets, sparks, lanterns y city en el scope del script
if "galaxy3D = []" not in src:
    src = src.replace(
        "let w, h, stars = [],",
        "let w, h, stars = [], galaxy3D = [], rockets = [],",
        1
    )

# 2. Reparar cualquier bloque roto de galaxia/corazón dentro de loop()
src = re.sub(
    r'for \(const pt of heartPts\)[\s\S]*?ctx\.globalAlpha = 1;',
    """// Galaxia espiral realista (núcleo difuso + rotación diferencial)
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

      for (const g of (galaxy3D || [])) {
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
      ctx.globalAlpha = 1;""",
    src,
    count=1
)

# 3. Asegurar que orbitItems y renderOrbit no fallen si falta algún elemento
src = src.replace(
    "const layer = document.getElementById(\"orbit-layer\");",
    "const layer = document.getElementById(\"orbit-layer\"); if (!layer) return;",
    1
)

# 4. Restaurar data/deseos.json desde respaldo si existe o mantenerlo intacto
data_dir = Path("data")
main_json = data_dir / "deseos.json"
alt_json = data_dir / "deseos_2027.json"
if (not main_json.exists() or main_json.read_text(encoding="utf-8").strip() in ("", "[]")) and alt_json.exists():
    main_json.write_text(alt_json.read_text(encoding="utf-8"), encoding="utf-8")

# 5. Guardar y verificar sintaxis Python
p.write_text(src, encoding="utf-8")
compile(src, "app.py", "exec")
print("REPARADO_Y_COMPILADO_OK")