from pathlib import Path
import re

p = Path("app.py")
src = p.read_text(encoding="utf-8", errors="replace")

clean_intro = """    // 1. Entrada automática limpia (sin líneas cruzadas ni saltos de wrap)
    (() => {
      const intro = document.getElementById("galaxy-intro");
      const ic = document.getElementById("intro-canvas");
      if (!intro || !ic) return;
      const ictx = ic.getContext("2d");
      const t0 = performance.now();
      const particles = Array.from({ length: 420 }, (_, i) => ({
        arm: i % 4,
        r: 24 + Math.random() * 640,
        sp: 1.8 + Math.random() * 3.4,
        size: 0.9 + Math.random() * 2.1,
        col: i % 3 === 0 ? "#fff3c8" : (i % 2 === 0 ? "#c9a4ff" : "#ffa8d0")
      }));
      function fit() {
        const dpr = Math.min(devicePixelRatio || 1, 2);
        ic.width = innerWidth * dpr;
        ic.height = innerHeight * dpr;
        ictx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }
      addEventListener("resize", fit);
      fit();
      function frame(now) {
        const el = now - t0;
        const prog = Math.min(1, el / 1850);
        const w = innerWidth, h = innerHeight, cx = w * 0.5, cy = h * 0.5;
        ictx.clearRect(0, 0, w, h);
        const bg = ictx.createRadialGradient(cx, cy, 4, cx, cy, Math.max(w, h) * 0.55);
        bg.addColorStop(0, "rgba(255, 226, 170, 0.24)");
        bg.addColorStop(0.35, "rgba(116, 56, 196, 0.22)");
        bg.addColorStop(1, "rgba(5, 3, 12, 0.95)");
        ictx.fillStyle = bg;
        ictx.fillRect(0, 0, w, h);
        const baseRot = now * 0.00055;
        for (const pt of particles) {
          pt.r -= pt.sp + prog * 4.2;
          if (pt.r < 18) pt.r = Math.max(w, h) * 0.58;
          const ang = pt.arm * (Math.PI * 0.5) + pt.r * 0.0085 + baseRot;
          const x = cx + Math.cos(ang) * pt.r;
          const y = cy + Math.sin(ang) * pt.r * 0.68;
          const fade = Math.min(1, pt.r / 90) * (1 - prog * 0.55);
          ictx.globalAlpha = Math.max(0, Math.min(0.92, fade));
          ictx.fillStyle = pt.col;
          ictx.beginPath();
          ictx.arc(x, y, pt.size, 0, Math.PI * 2);
          ictx.fill();
        }
        ictx.globalAlpha = 1;
        if (el >= 1350) intro.classList.add("out");
        if (el >= 2250) {
          intro.hidden = true;
          removeEventListener("resize", fit);
          return;
        }
        requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    })();"""

pattern = re.compile(
    r'    // 1\. Entrada automática.*?requestAnimationFrame\(frame\);\n    \}\)\(\);',
    re.S
)
if not pattern.search(src):
    raise RuntimeError("No se encontró el bloque de entrada en app.py")

src = pattern.sub(clean_intro, src, count=1)
p.write_text(src, encoding="utf-8")
compile(src, "app.py", "exec")
print("INTRO_LIMPIA_OK")