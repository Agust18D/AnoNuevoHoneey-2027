from pathlib import Path
import json
import uuid
from datetime import datetime
from flask import Flask, Response, jsonify, request, send_from_directory

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DATA_FILE = DATA_DIR / "deseos.json"
if not DATA_FILE.exists() and (DATA_DIR / "deseos_2027.json").exists():
    DATA_FILE = DATA_DIR / "deseos_2027.json"

AUDIO_FILE = (
    "Instrumental.mp3"
    if (STATIC_DIR / "audio" / "Instrumental.mp3").exists()
    else "instrumental.mp3"
)

app = Flask(__name__, static_folder=None)


def load_wishes() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if isinstance(raw, dict) and isinstance(raw.get("deseos"), list):
            return raw["deseos"]
        return raw if isinstance(raw, list) else []
    except Exception:
        return []


def save_wishes(items: list[dict]) -> None:
    DATA_FILE.write_text(
        json.dumps(items[:150], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


HTML_PAGE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Nuestro Cielo 2027</title>
  <style>
    :root {
      --bg-deep: #05030d;
      --bg-mid: #13092b;
      --gold: #f5d38e;
      --gold-bright: #fff4cc;
      --rose: #ff9ec4;
      --violet: #b68cff;
      --ink: #f7f4ff;
      --muted: #c6badf;
      --border-gold: rgba(245, 211, 142, 0.72);
    }
    [hidden] { display: none !important; }
    *, *::before, *::after { box-sizing: border-box; }
    html, body {
      margin: 0;
      min-height: 100vh;
      overflow-x: hidden;
      background: radial-gradient(circle at 82% 20%, #24134c 0%, var(--bg-mid) 48%, var(--bg-deep) 100%);
      color: var(--ink);
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    }
    #sky-canvas { position: fixed; inset: 0; width: 100vw; height: 100vh; z-index: 1; display: block; }
    #galaxy-intro {
      position: fixed; inset: 0; z-index: 90; pointer-events: none;
      background: transparent;
      transition: opacity 1s ease, transform 1s ease;
    }
    #galaxy-intro.out { opacity: 0; transform: scale(1.18); }
    .orbit-layer { position: fixed; inset: 0; z-index: 6; pointer-events: none; overflow: hidden; }
    .orbit-card {
      position: absolute; pointer-events: auto; cursor: pointer;
      border: 1px solid rgba(245, 211, 142, 0.56);
      background: linear-gradient(145deg, rgba(44, 24, 82, 0.88), rgba(14, 10, 30, 0.92));
      color: #fff6e8; border-radius: 999px; padding: 5px 12px;
      font-size: 0.72rem; font-weight: 600; white-space: nowrap;
      box-shadow: 0 8px 22px rgba(0, 0, 0, 0.48);
    }
    .orbit-card:hover { border-color: var(--rose); color: var(--gold-bright); }
    .cd-wrap {
      position: fixed; top: 12px; left: 12px; z-index: 25;
      display: grid; grid-template-columns: repeat(4, 44px); gap: 5px;
    }
    .cd-box {
      background: rgba(15, 10, 32, 0.88); border: 1px solid rgba(245, 211, 142, 0.5);
      border-radius: 8px; padding: 5px 2px; text-align: center; backdrop-filter: blur(8px);
    }
    .cd-box strong { display: block; font-size: 0.9rem; color: var(--gold-bright); line-height: 1.05; }
    .cd-box small { font-size: 0.54rem; color: var(--muted); }
    .shell {
      position: relative; z-index: 12; min-height: 100vh; padding: 16px 24px 44px;
      display: flex; flex-direction: column; align-items: center; justify-content: space-between;
      pointer-events: none;
    }
    .shell button, .shell form, .shell .capsule-3d { pointer-events: auto; }
    .hero { display: flex; flex-direction: column; align-items: center; }
    .kicker { font-size: 0.7rem; letter-spacing: 0.18em; text-transform: uppercase; color: #e4daf7; }
    .top-pills { display: flex; flex-wrap: wrap; gap: 8px; justify-content: center; margin-top: 7px; }
    .pill-btn {
      border: 1px solid rgba(182, 140, 255, 0.52); background: rgba(24, 15, 48, 0.88);
      color: var(--ink); border-radius: 999px; padding: 5px 14px; font-size: 0.76rem; font-weight: 600; cursor: pointer;
    }
    .hint { margin-top: 8px; font-size: 0.62rem; letter-spacing: 0.14em; text-transform: uppercase; color: rgba(232, 222, 248, 0.8); text-align: center; }
    h1 {
      margin: 5px 0 0; font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(2rem, 4vw, 3.1rem); line-height: 1.08; text-align: center; color: var(--gold-bright);
    }
    h1 span {
      display: block; background: linear-gradient(90deg, #ff9ec4, #f5d38e, #b68cff);
      -webkit-background-clip: text; background-clip: text; color: transparent;
    }
    .toast-trigger {
      margin-top: 9px; border: 1px solid rgba(255, 196, 224, 0.6);
      background: linear-gradient(90deg, rgba(168, 92, 235, 0.88), rgba(224, 128, 182, 0.88));
      color: #fff8fc; border-radius: 999px; padding: 6px 18px; font-size: 0.8rem; font-weight: 600; cursor: pointer;
    }
    .stage-grid {
      margin-top: 220px; width: min(740px, 95vw); display: grid;
      grid-template-columns: 280px 1fr; gap: 28px; align-items: end; perspective: 1100px;
    }
    
.capsule-3d {
      position: relative; transform-style: preserve-3d; border-radius: 36px; padding: 20px;
      background: linear-gradient(155deg, rgba(38, 25, 66, 0.90) 0%, rgba(13, 10, 28, 0.96) 100%);
      border: 1.5px solid rgba(245, 211, 142, 0.62);
      box-shadow: 0 24px 48px rgba(0, 0, 0, 0.68);
    }
    .card-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 10px; }
    .card-head h2 { margin: 0; font-size: 1rem; color: var(--gold-bright); }
    .tag-pill {
      font-size: 0.64rem; padding: 2px 9px; border-radius: 999px;
      border: 1px solid rgba(245, 211, 142, 0.48); color: var(--gold); background: rgba(245, 211, 142, 0.1);
    }
    label { display: block; font-size: 0.7rem; color: #ece2ff; margin-top: 7px; font-weight: 600; }
    input, textarea {
      width: 100%; margin-top: 4px; padding: 7px 10px; border-radius: 10px;
      border: 1px solid rgba(245, 211, 142, 0.34); background: rgba(12, 10, 28, 0.82); color: #fff9f0; font-size: 0.8rem;
    }
    textarea { resize: none; min-height: 58px; }
    .submit-gold {
      width: 100%; margin-top: 12px; padding: 9px 14px; border: 1px solid rgba(255, 234, 182, 0.75);
      border-radius: 999px; font-size: 0.84rem; font-weight: 800; color: #1d1030;
      background: linear-gradient(90deg, #ffe39f 0%, #f5b8e3 52%, #b892ff 100%); cursor: pointer;
    }
    .filter-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    .filter-btn {
      border: 1px solid rgba(245, 211, 142, 0.3); background: rgba(255, 255, 255, 0.06);
      color: #ece4f8; border-radius: 999px; padding: 2px 10px; font-size: 0.68rem; cursor: pointer;
    }
    .filter-btn.active { background: rgba(245, 211, 142, 0.24); border-color: var(--gold); color: var(--gold-bright); }
    .wish-list { max-height: 175px; overflow-y: auto; font-size: 0.8rem; color: var(--muted); }
    .wish-entry {
      display: flex; justify-content: space-between; gap: 8px; padding: 7px 9px; margin-bottom: 6px;
      border-radius: 10px; background: rgba(255, 255, 255, 0.06); color: var(--ink);
    }
    .wish-entry.done { opacity: 0.62; text-decoration: line-through; }
    .wish-actions { display: flex; gap: 4px; flex-shrink: 0; }
    .mini-btn {
      border: 1px solid rgba(245, 211, 142, 0.34); background: rgba(18, 12, 34, 0.92);
      color: var(--gold-bright); border-radius: 6px; padding: 2px 6px; font-size: 0.7rem; cursor: pointer;
    }
    .modal-bg {
      position: fixed; inset: 0; z-index: 60; display: grid; place-items: center;
      background: rgba(6, 4, 14, 0.84); backdrop-filter: blur(7px);
    }
    .modal-box {
      width: min(560px, 92vw); padding: 22px; border-radius: 22px;
      background: #140e28; border: 1.5px solid var(--border-gold); position: relative;
    }
    .modal-x {
      position: absolute; top: 10px; right: 14px; background: transparent; border: 0;
      color: var(--gold); font-size: 1.4rem; cursor: pointer;
    }
    .modal-date { font-size: 0.72rem; letter-spacing: 0.12em; color: var(--gold); text-transform: uppercase; margin-bottom: 6px; }
    @media (max-width: 820px) {
      .stage-grid { grid-template-columns: 1fr; margin-top: 140px; }
      .cd-wrap { position: static; margin-bottom: 8px; }
      .orbit-layer { display: none; }
    }
  
    .lantern-3d {
      position: relative;
      max-width: 336px;
      width: 100%;
      margin: 0 auto;
      border-radius: 148px 148px 26px 26px;
      padding: 36px 18px 22px;
      overflow: visible;
      background:
        radial-gradient(ellipse 64% 32% at 50% 90%, rgba(255, 245, 198, 0.58), rgba(255, 148, 62, 0.22) 60%, transparent 100%),
        radial-gradient(ellipse 92% 76% at 50% 45%, rgba(255, 212, 148, 0.28), rgba(176, 72, 42, 0.88) 78%, rgba(68, 22, 18, 0.96) 100%),
        repeating-linear-gradient(
          90deg,
          rgba(62, 20, 12, 0.24) 0px,
          rgba(62, 20, 12, 0.24) 1px,
          rgba(255, 232, 184, 0.07) 8px,
          rgba(46, 14, 10, 0.18) 17px
        );
      border: 1px solid rgba(255, 214, 142, 0.36);
      box-shadow:
        inset 0 14px 26px rgba(255, 236, 186, 0.18),
        inset 0 -28px 40px rgba(255, 132, 42, 0.36),
        0 20px 44px rgba(0, 0, 0, 0.72),
        0 0 46px rgba(255, 146, 68, 0.20);
      animation: lanternBreath 4.8s ease-in-out infinite;
    }
    .lantern-3d > * { position: relative; z-index: 2; }
    .lantern-3d::before {
      content: "";
      position: absolute;
      top: -7px;
      left: 50%;
      transform: translateX(-50%);
      width: 78px;
      height: 10px;
      border-radius: 999px;
      background: linear-gradient(90deg, #2c140a, #9a6932, #e6be76, #875725, #241008);
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.55);
    }
    .lantern-3d::after {
      content: "";
      position: absolute;
      bottom: -8px;
      left: 50%;
      transform: translateX(-50%);
      width: 92px;
      height: 9px;
      border-radius: 5px 5px 10px 10px;
      background: linear-gradient(90deg, #241007, #8b5624, #ffd282, #73451b, #1d0c05);
      box-shadow: 0 0 20px 4px rgba(255, 162, 68, 0.42);
    }
    .lantern-3d .card-head { margin-bottom: 8px; }
    .lantern-3d h2 { font-size: 1rem; }
    .lantern-3d label { font-size: 0.76rem; color: #fff4df; text-shadow: 0 1px 3px rgba(0,0,0,.75); }
    .lantern-3d input, .lantern-3d textarea {
      padding: 8px 10px;
      font-size: 0.84rem;
      background: rgba(20, 10, 12, 0.78);
      border-color: rgba(255, 222, 158, 0.42);
    }
    .lantern-3d textarea { min-height: 68px; }
    .lantern-3d .btn,
    .lantern-3d button[type="submit"] {
      background: linear-gradient(135deg, #ffe5a3, #ff9b54) !important;
      color: #241008 !important;
      border: 1px solid rgba(255, 240, 198, 0.7) !important;
      box-shadow: 0 8px 22px rgba(255, 148, 62, 0.34) !important;
      padding: 10px 14px;
    }
    @keyframes lanternBreath {
      0%, 100% { filter: brightness(0.96); }
      50% { filter: brightness(1.04); }
    }

  
    

  
    

  
    

  
    

  
    /* === MASTER LAYOUT 2027 (LIMPIO Y SIN CHOQUES) === */
    .hero, header.hero, .hero-wrap {
      position: relative;
      z-index: 25;
      margin-top: 8px;
      margin-bottom: 10px;
      text-align: center;
    }
    .hero h1, header.hero h1 {
      font-size: clamp(1.6rem, 3.2vw, 2.55rem);
      line-height: 1.06;
    }
    .orbit-card, .orbital-card, .orbit-chip {
      z-index: 12;
      max-width: 190px;
    }

    /* Linterna de papel compacta y cálida (sin 3D ni lila) */
    form.lantern-3d, .lantern-3d {
      max-width: 272px;
      width: 100%;
      border-radius: 126px 126px 24px 24px;
      padding: 32px 16px 20px;
      overflow: visible;
      background:
        radial-gradient(ellipse 68% 34% at 50% 88%, rgba(255, 245, 198, 0.52), rgba(255, 148, 62, 0.20) 60%, transparent 100%),
        radial-gradient(ellipse 92% 76% at 50% 45%, rgba(255, 212, 148, 0.25), rgba(168, 68, 40, 0.90) 80%, rgba(62, 20, 16, 0.97) 100%);
      border: 1px solid rgba(255, 214, 142, 0.38);
      box-shadow: 0 20px 44px rgba(0, 0, 0, 0.72), 0 0 42px rgba(255, 146, 68, 0.18);
    }
    .lantern-3d > * { position: relative; z-index: 2; }
    .lantern-3d::before {
      content: "";
      position: absolute;
      top: -7px; left: 50%; transform: translateX(-50%);
      width: 74px; height: 9px; border-radius: 999px;
      background: linear-gradient(90deg, #2c140a, #a67238, #edd08c, #8a5926, #241008);
    }
    .lantern-3d::after {
      content: "";
      position: absolute;
      bottom: -8px; left: 50%; transform: translateX(-50%);
      width: 88px; height: 9px; border-radius: 5px 5px 10px 10px;
      background: linear-gradient(90deg, #241007, #8b5624, #ffd282, #73451b, #1d0c05);
      box-shadow: 0 0 18px 4px rgba(255, 162, 68, 0.38);
    }
    .lantern-3d .card-head { margin-bottom: 8px; }
    .lantern-3d h2 { font-size: 0.95rem; }
    .lantern-3d label { font-size: 0.72rem; color: #fff4df; }
    .lantern-3d input, .lantern-3d textarea {
      padding: 6px 9px; font-size: 0.80rem; border-radius: 10px;
      background: rgba(20, 10, 12, 0.78);
      border-color: rgba(255, 222, 158, 0.42);
    }
    .lantern-3d textarea { min-height: 54px; }
    .lantern-3d .btn, .lantern-3d button[type="submit"] {
      background: linear-gradient(135deg, #ffe5a3, #ff9b54);
      color: #241008;
      border: 1px solid rgba(255, 240, 198, 0.7);
      padding: 8px 12px; font-size: 0.84rem;
    }

    @media (min-width: 1024px) {
      form.lantern-3d, .lantern-3d {
        position: fixed;
        left: 20px;
        bottom: 24px;
        margin: 0;
        z-index: 26;
      }
      .capsule-3d {
        position: fixed;
        right: 20px;
        bottom: 24px;
        margin: 0;
        width: 330px;
        max-width: 330px;
        max-height: 34vh;
        overflow-y: auto;
        z-index: 26;
      }
    }

  
    /* === OPTIMIZACION MOVIL (ANTI-LAG) + CARTA ILY SEASON === */
    .letter-backdrop {
      position: fixed;
      inset: 0;
      z-index: 60;
      display: none;
      align-items: center;
      justify-content: center;
      padding: 16px;
      background: rgba(6, 3, 14, 0.78);
      backdrop-filter: blur(6px);
    }
    .letter-backdrop.open { display: flex; }
    .letter-paper {
      width: 100%;
      max-width: 560px;
      max-height: 86vh;
      overflow-y: auto;
      border-radius: 22px;
      padding: 24px 22px;
      background: linear-gradient(165deg, rgba(36, 17, 46, 0.96), rgba(18, 9, 28, 0.98));
      border: 1px solid rgba(255, 214, 156, 0.45);
      box-shadow: 0 24px 60px rgba(0, 0, 0, 0.75);
      color: #fff6ea;
      line-height: 1.65;
    }
    .letter-paper h3 {
      margin: 0 0 6px;
      font-size: 1.35rem;
      color: #ffe5a8;
    }
    .letter-dedication {
      margin: 0 0 14px;
      font-size: 0.96rem;
      color: #ffc6e2;
      font-weight: 600;
    }
    .letter-meaning {
      margin-top: 14px;
      padding: 12px 14px;
      border-radius: 14px;
      background: rgba(255, 214, 156, 0.09);
      border: 1px solid rgba(255, 214, 156, 0.24);
      font-size: 0.88rem;
      color: #f3e6ff;
    }
    .letter-actions {
      display: flex;
      gap: 10px;
      justify-content: flex-end;
      margin-top: 18px;
      flex-wrap: wrap;
    }

    @media (max-width: 768px) {
      body { text-rendering: optimizeSpeed; }
      .hero h1, header.hero h1 { font-size: 1.55rem; }
      .lantern-3d, .capsule-3d {
        backdrop-filter: none !important;
        box-shadow: 0 12px 26px rgba(0, 0, 0, 0.65) !important;
      }
      .lantern-3d { animation: none !important; }
      .orbit-card, .orbital-card, .orbit-chip {
        backdrop-filter: none !important;
      }
    }

  
    /* === CARTA DENTRO DEL MODAL DE VIDEO (TIMES NEW ROMAN) === */
    .video-letter-box {
      margin-top: 16px;
      padding: 20px 22px;
      border-radius: 16px;
      background: linear-gradient(160deg, rgba(255, 248, 236, 0.96), rgba(246, 233, 218, 0.94));
      color: #24161a;
      font-family: "Times New Roman", Times, Georgia, serif;
      border: 1px solid rgba(255, 218, 168, 0.72);
      box-shadow: inset 0 0 28px rgba(188, 128, 92, 0.16), 0 12px 28px rgba(0, 0, 0, 0.35);
    }
    .video-letter-box .letter-salutation {
      margin: 0 0 6px;
      font-size: 1.18rem;
      font-style: italic;
      color: #4b2434;
    }
    .video-letter-box .letter-dedication {
      margin: 0 0 12px;
      font-size: 1.04rem;
      font-style: italic;
      color: #7a3b4e;
    }
    .video-letter-box p {
      margin: 0 0 10px;
      font-size: 1.02rem;
      line-height: 1.68;
      text-align: justify;
    }
    .video-letter-box .letter-meaning {
      margin-top: 12px;
      padding-top: 10px;
      border-top: 1px solid rgba(75, 36, 52, 0.22);
      font-size: 0.95rem;
      line-height: 1.55;
      color: #3a242c;
    }
    .video-letter-box .letter-sign {
      margin: 12px 0 0;
      text-align: right;
      font-style: italic;
      font-size: 1.04rem;
      color: #4b2434;
    }

  
    /* === LECTURA COMPLETA DE CARTA DENTRO DEL MODAL DE VIDEO === */
    .video-letter-box {
      margin-top: 12px;
      padding: 16px 18px;
      border-radius: 14px;
      font-size: 0.96rem;
    }
    .video-letter-box p {
      font-size: 0.95rem;
      line-height: 1.52;
      margin-bottom: 8px;
      text-align: left;
    }
    .video-letter-box .letter-meaning {
      margin-top: 8px;
      padding-top: 8px;
      font-size: 0.88rem;
      line-height: 1.42;
    }
    .video-letter-box .letter-sign {
      margin-top: 8px;
      font-size: 0.96rem;
    }
    @media (min-width: 980px) {
      [id*="video"] .modal-card,
      [id*="video"] .modal-box,
      [id*="video"] .modal-content,
      [id*="video"] > div {
        max-width: 1060px !important;
        width: min(94vw, 1060px) !important;
        max-height: 88vh !important;
        overflow-y: auto !important;
      }
      .video-letter-box {
        margin-top: 14px;
        display: grid;
        grid-template-columns: 1.35fr 0.85fr;
        gap: 10px 18px;
        align-items: start;
      }
      .video-letter-box .letter-salutation { grid-column: 1 / -1; margin-bottom: 0; }
      .video-letter-box .letter-dedication { grid-column: 1 / -1; margin-bottom: 4px; }
      .video-letter-box .letter-meaning { margin-top: 0; padding-top: 0; border-top: 0; border-left: 1px solid rgba(75, 36, 52, 0.22); padding-left: 14px; }
      .video-letter-box .letter-sign { grid-column: 1 / -1; margin-top: 2px; }
    }

  
    /* === RECUPERACION LIMPIA: INTERACCION SIN SUPERPOSICIONES === */
    body, main, .wrap, .grid, .cards-row, .bottom-grid {
      overflow-x: hidden;
    }
    .hero, header.hero, .hero-wrap, .controls, .top-bar {
      position: relative;
      z-index: 30;
    }
    .orbit-card, .orbital-card, .orbit-chip {
      z-index: 14;
    }
    @media (min-width: 1080px) {
      form.lantern-3d, .lantern-3d {
        position: fixed !important;
        left: 20px !important;
        bottom: 22px !important;
        top: auto !important;
        right: auto !important;
        width: 278px !important;
        max-width: 278px !important;
        max-height: 76vh !important;
        overflow-y: auto !important;
        margin: 0 !important;
        z-index: 28 !important;
        transform: none !important;
      }
      .capsule-3d {
        position: fixed !important;
        right: 20px !important;
        bottom: 22px !important;
        top: auto !important;
        left: auto !important;
        width: 340px !important;
        max-width: 340px !important;
        max-height: 44vh !important;
        overflow-y: auto !important;
        margin: 0 !important;
        z-index: 28 !important;
        transform: none !important;
      }
    }
    @media (max-width: 1079px) {
      form.lantern-3d, .lantern-3d, .capsule-3d {
        position: relative !important;
        left: auto !important;
        right: auto !important;
        bottom: auto !important;
        width: 100% !important;
        max-width: 420px !important;
        margin: 14px auto !important;
        transform: none !important;
      }
    }
    /* Carta Times New Roman dentro del modal de video (sin desbordes) */
    .video-letter-box {
      display: block !important;
      width: 100% !important;
      box-sizing: border-box !important;
      margin-top: 14px !important;
      padding: 20px 22px !important;
      border-radius: 16px !important;
      background: linear-gradient(180deg, #fdf7ee 0%, #f5eadb 100%) !important;
      color: #26171d !important;
      font-family: "Times New Roman", Times, Georgia, serif !important;
    }
    .video-letter-box p {
      text-align: left !important;
      white-space: normal !important;
      overflow-wrap: break-word !important;
    }

  
    /* === CIERRE 2027: LINTERNA INTERACTIVA, CAPSULA LIMPIA Y CARTA EN PRIMERA PERSONA === */
    .video-letter-box {
      display: block !important;
      width: 100% !important;
      max-width: 100% !important;
      box-sizing: border-box !important;
      margin: 14px 0 4px !important;
      padding: 22px 24px !important;
      border-radius: 16px !important;
      background: linear-gradient(180deg, #fdf7ee 0%, #f4e8d8 100%) !important;
      color: #26171d !important;
      font-family: "Times New Roman", Times, Georgia, serif !important;
      border: 1px solid rgba(196, 152, 92, 0.55) !important;
      overflow-x: hidden !important;
    }
    .video-letter-box .letter-salutation {
      margin: 0 0 4px !important;
      font-size: 1.22rem !important;
      font-style: italic !important;
      color: #5b283d !important;
    }
    .video-letter-box .letter-dedication {
      margin: 0 0 12px !important;
      font-size: 1.03rem !important;
      font-style: italic !important;
      color: #8c465b !important;
      padding-bottom: 8px;
      border-bottom: 1px solid rgba(122, 68, 86, 0.22);
    }
    .video-letter-box p {
      margin: 0 0 10px !important;
      font-size: 1.02rem !important;
      line-height: 1.65 !important;
      color: #26171d !important;
      text-align: left !important;
      white-space: normal !important;
      overflow-wrap: break-word !important;
    }
    .video-letter-box .letter-sign {
      margin: 12px 0 0 !important;
      text-align: right !important;
      font-style: italic !important;
      font-size: 1.06rem !important;
      color: #5b283d !important;
    }
    @media (min-width: 1080px) {
      form.lantern-3d, .lantern-3d {
        position: fixed !important;
        left: 20px !important;
        bottom: 18px !important;
        width: 286px !important;
        max-width: 286px !important;
        max-height: none !important;
        overflow: visible !important;
        z-index: 28 !important;
      }
      .capsule-3d {
        position: fixed !important;
        right: 20px !important;
        bottom: 18px !important;
        width: 340px !important;
        max-width: 340px !important;
        max-height: 36vh !important;
        overflow-y: auto !important;
        z-index: 28 !important;
      }
    }
    @media (max-width: 768px) {
      .lantern-3d, .capsule-3d {
        backdrop-filter: none !important;
        animation: none !important;
      }
    }

  </style>
</head>
<body>
  <div id="galaxy-intro" aria-hidden="true">
    <canvas id="intro-canvas" style="width:100%;height:100%;display:block;"></canvas>
  </div>
  <canvas id="sky-canvas"></canvas>
  <div class="orbit-layer" id="orbit-layer"></div>

  <aside class="cd-wrap" aria-label="Cuenta regresiva">
    <div class="cd-box"><strong id="cd-d">00</strong><small>Días</small></div>
    <div class="cd-box"><strong id="cd-h">00</strong><small>Horas</small></div>
    <div class="cd-box"><strong id="cd-m">00</strong><small>Min</small></div>
    <div class="cd-box"><strong id="cd-s">00</strong><small>Seg</small></div>
  </aside>

  <main class="shell">
    <div class="hero">
      <div class="kicker">&#10022; Año Nuevo · 2027</div>
      <div class="top-pills">
        <button class="pill-btn" id="btn-fx" type="button">&#127878; Fuegos artificiales</button>
        <button class="pill-btn" id="btn-audio" type="button">&#128266; Audio: OFF</button>
        <button class="pill-btn" id="btn-video" type="button">&#127916; Video</button>
      </div>
      <div class="hint">Toca el cielo o una tarjeta orbital · Mantén pulsado para ráfaga</div>
      <h1>Feliz 2027, <span>mi bella flor de cerezo</span></h1>
      <button class="toast-trigger" id="btn-toast" type="button">&#129346; Brindis de medianoche</button>
    </div>

    <section class="stage-grid">
      <form class="lantern-3d tilt-3d" id="wish-form">
        <div class="card-head">
          <h2>Lanzar linterna</h2>
          
        </div>
        <label>De parte de <input id="w-from" required placeholder="Escribe tu nombre" /></label>
        <label>Para <input id="w-to" required placeholder="¿Para quién es?" /></label>
        <label>Categoría <input id="w-cat" placeholder="Escribe una categoría..." /></label>
        <label>Tu deseo <span id="w-len">0/280</span>
          <textarea id="w-msg" maxlength="280" required placeholder="Escribe tu deseo para 2027..."></textarea>
        </label>
        <button class="submit-gold" type="submit">&#127982; Soltar linterna</button>
      </form>

      <div class="capsule-3d tilt-3d">
        <div class="card-head">
          <h2>Cápsula del cielo</h2>
          <span class="tag-pill" id="w-count">0 deseos</span>
        </div>
        <div class="filter-row" id="cat-filter-row">
          <button type="button" class="filter-btn active" data-cat="Todas">Todas</button>
        </div>
        <div class="wish-list" id="w-list">Aún no hay deseos aquí.</div>
      </div>
    </section>
  </main>

  <div class="modal-bg" id="toast-modal" hidden>
    <div class="modal-box">
      <button class="modal-x" id="close-toast" type="button">×</button>
      <div class="modal-date">01 ENE 2027 · BRINDIS</div>
      <h2 style="margin-top:0;color:var(--gold-bright)">Brindis de medianoche</h2>
      <p>Por un 2027 lleno de calma, música, salud y deseos cumplidos.</p>
    </div>
  </div>

  <div class="modal-bg" id="promise-modal" hidden>
    <div class="modal-box">
      <button class="modal-x" id="close-promise" type="button">×</button>
      <div class="modal-date" id="pm-date">2027</div>
      <h2 id="pm-title" style="margin-top:0;color:var(--gold-bright)">Promesas para 2027</h2>
      <p id="pm-body" style="line-height:1.55;color:#f7f4ff;"></p>
    </div>
  </div>

  <div class="modal-bg" id="video-modal" hidden>
    <div class="modal-box">
      <button class="modal-x" id="close-video" type="button">×</button>
      <h2 style="margin-top:0;color:var(--gold-bright)">ILYseason</h2>
      <video id="vid" controls style="width:100%;border-radius:12px;background:#000" src="/static/video/ILYseason.mp4"></video>
      <div class="video-letter-box" id="video-letter">
        <p class="letter-salutation">Mi bella flor de cerezo,</p>
        <p class="letter-dedication">Te dedico esta canción hermosa iniciando el año.</p>
        <p>Quise abrir este 2027 dejándote estas líneas junto a este video, imaginando que tengo tu mano entre las mías mientras el cielo se llena de luces. Desde que llegaste, todo tiene un brillo distinto: tu risa me calma, tu voz me hace sentir en casa y cada momento contigo se me queda guardado como mi recuerdo favorito.</p>
        <p>Cuando escucho <em>ILY Season</em> de ENHYPEN solo puedo pensar en ti y en esa etapa hermosa en la que el corazón ya no quiere guardarse nada. Me nace quererte sin prisas y sin miedos, dejarte claro que no eres una casualidad en mi vida, sino la persona que más quiero cuidar y ver sonreír.</p>
        <p>Hoy, frente a este año que apenas comienza, te hago una promesa sincera: voy a estar ahí cuando te falte el aire, a abrazarte fuerte en los días difíciles y a elegirte una y mil veces más, tanto en las risas como en los silencios. Que este 2027 nos encuentre siempre juntos, enamorados de lo que somos y cumpliendo sueños de la mano.</p>
        <p class="letter-sign">Tuyo siempre, con todo mi amor, Walther.</p>
      </div>
</div>
  </div>

  <audio id="bgm" src="/static/audio/__AUDIO_FILE__" loop preload="auto"></audio>

  <script>
    // 1. Entrada realista tipo túnel galáctico + audio al entrar
    (() => {
      const intro = document.getElementById("galaxy-intro");
      const ic = document.getElementById("intro-canvas");
      if (!intro || !ic) return;
      const ictx = ic.getContext("2d");
      const t0 = performance.now();

      function makeSprite(size, stops) {
        const c = document.createElement("canvas");
        c.width = c.height = size;
        const g = c.getContext("2d");
        const r = size * 0.5;
        const grad = g.createRadialGradient(r, r, 0, r, r, r);
        for (const [pos, col] of stops) grad.addColorStop(pos, col);
        g.fillStyle = grad;
        g.fillRect(0, 0, size, size);
        return c;
      }

      const nebulaSp = makeSprite(260, [
        [0.0, "rgba(182, 118, 255, 0.22)"],
        [0.45, "rgba(255, 178, 120, 0.10)"],
        [1.0, "rgba(0, 0, 0, 0)"]
      ]);
      const starSp = makeSprite(48, [
        [0.0, "rgba(255, 252, 242, 1.0)"],
        [0.35, "rgba(240, 218, 255, 0.42)"],
        [1.0, "rgba(0, 0, 0, 0)"]
      ]);

      let seed = 202777;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;

      const stars = Array.from({ length: 520 }, () => {
        const ang = rnd() * Math.PI * 2;
        const rad = 140 + Math.pow(rnd(), 0.7) * 920;
        const t = rnd();
        return {
          x: Math.cos(ang) * rad,
          y: Math.sin(ang) * rad * 0.68,
          z: 80 + rnd() * 1500,
          col: t < 0.22 ? "#ffe8b0" : (t < 0.68 ? "#f6f0ff" : (t < 0.88 ? "#ffd0e8" : "#c4e2ff"))
        };
      });

      function fit() {
        const isMobile = innerWidth <= 768; const dpr = Math.min(devicePixelRatio || 1, isMobile ? 1.25 : 1.85);
        ic.width = innerWidth * dpr;
        ic.height = innerHeight * dpr;
        ictx.setTransform(dpr, 0, 0, dpr, 0, 0);
      }
      addEventListener("resize", fit);
      fit();

      let audioStarted = false;
      async function startGalaxyAudio() {
        if (audioStarted) return;
        audioStarted = true;
        const bgm = document.getElementById("bgm");
        const btnAudio = document.getElementById("btn-audio");
        if (!bgm) return;
        try {
          bgm.volume = 1.0;
          await bgm.play();
          if (btnAudio) btnAudio.textContent = "Audio: ON";
        } catch (_) {
          const unlock = async () => {
            try {
              bgm.volume = 1.0;
              await bgm.play();
              if (btnAudio) btnAudio.textContent = "Audio: ON";
            } catch (__) {}
            removeEventListener("pointerdown", unlock);
            removeEventListener("keydown", unlock);
          };
          addEventListener("pointerdown", unlock, { once: true });
          addEventListener("keydown", unlock, { once: true });
        }
      }

      function frame(now) {
        const el = now - t0;
        const duration = 2150;
        const prog = Math.min(1, el / duration);
        const ease = prog * prog * (3 - 2 * prog);
        const w = innerWidth, h = innerHeight, cx = w * 0.5, cy = h * 0.45;
        const speed = 10 + Math.pow(ease, 1.5) * 28;

        ictx.globalCompositeOperation = "source-over";
        ictx.fillStyle = "#05030d";
        ictx.fillRect(0, 0, w, h);

        ictx.globalCompositeOperation = "lighter";
        const nebSize = Math.max(w, h) * (0.55 + ease * 0.35);
        ictx.globalAlpha = 0.45 * (1 - ease * 0.45);
        ictx.drawImage(nebulaSp, cx - nebSize * 0.5, cy - nebSize * 0.5, nebSize, nebSize);

        const swirl = ease * 0.45;
        const cosS = Math.cos(swirl), sinS = Math.sin(swirl);
        const outFade = 1 - Math.max(0, (prog - 0.72) / 0.28);

        for (let i = 0; i < stars.length; i++) {
          const s = stars[i];
          s.z -= speed;
          if (s.z < 30) { s.z = 1580; continue; }
          const k = 420 / s.z;
          const rx = s.x * cosS - s.y * sinS;
          const ry = s.x * sinS + s.y * cosS;
          const sx = cx + rx * k;
          const sy = cy + ry * k;
          const depth = Math.min(1, (1580 - s.z) / 560);
          const alpha = Math.max(0, Math.min(0.95, depth * outFade));

          const dx = sx - cx, dy = sy - cy;
          const dist = Math.hypot(dx, dy) || 1;
          const tail = Math.min(48, k * (8 + ease * 20));
          const grad = ictx.createLinearGradient(sx, sy, sx - (dx / dist) * tail, sy - (dy / dist) * tail);
          grad.addColorStop(0, s.col);
          grad.addColorStop(1, "rgba(0, 0, 0, 0)");

          ictx.globalAlpha = alpha * 0.72;
          ictx.strokeStyle = grad;
          ictx.lineWidth = Math.max(0.8, Math.min(2.6, k * 0.9));
          ictx.beginPath(); ictx.moveTo(sx, sy); ictx.lineTo(sx - (dx / dist) * tail, sy - (dy / dist) * tail); ictx.stroke();

          const bSize = Math.max(3, Math.min(14, k * 5.2));
          ictx.globalAlpha = alpha * 0.75;
          ictx.drawImage(starSp, sx - bSize * 0.5, sy - bSize * 0.5, bSize, bSize);
        }
        ictx.globalAlpha = 1;

        if (el >= 1520) {
          intro.classList.add("out");
          startGalaxyAudio();
        }
        if (el >= duration + 220) {
          intro.hidden = true;
          removeEventListener("resize", fit);
          if (typeof salvo === "function") setTimeout(salvo, 200);
          return;
        }
        requestAnimationFrame(frame);
      }
      requestAnimationFrame(frame);
    })();

    // 2. Reloj regresivo (siempre activo)
    function tickCD() {
      const n = new Date();
      const t = new Date(n.getFullYear() + 1, 0, 1, 0, 0, 0);
      const d = Math.max(0, t - n);
      const put = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v).padStart(2, "0"); };
      put("cd-d", Math.floor(d / 86400000));
      put("cd-h", Math.floor((d % 86400000) / 3600000));
      put("cd-m", Math.floor((d % 3600000) / 60000));
      put("cd-s", Math.floor((d % 60000) / 1000));
    }
    setInterval(tickCD, 1000); tickCD();

    // 3. Canvas principal: galaxia diferencial + luciérnagas + fuegos artificiales con formas + skyline
    const canvas = document.getElementById("sky-canvas");
    const ctx = canvas.getContext("2d");
    let w = 0, h = 0, stars = [], galaxy = [], dustLanes = [], fireflies = [], rockets = [], sparks = [], lanterns = [], city = []; let galCoreSprite = null, galNebSprite = null;
    let holdTimer = null, lastNow = performance.now(), shapeIdx = 0, ptrX = 0, ptrY = 0;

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

    function makeGalSprite(size, stops) {
      const c = document.createElement("canvas");
      c.width = c.height = size;
      const g = c.getContext("2d");
      const r = size * 0.5;
      const grad = g.createRadialGradient(r, r, 0, r, r, r);
      for (const [pos, col] of stops) grad.addColorStop(pos, col);
      g.fillStyle = grad;
      g.fillRect(0, 0, size, size);
      return c;
    }

    function makeGalSprite(size, stops) {
      const c = document.createElement("canvas");
      c.width = c.height = size;
      const g = c.getContext("2d");
      const r = size * 0.5;
      const grad = g.createRadialGradient(r, r, 0, r, r, r);
      for (const [pos, col] of stops) grad.addColorStop(pos, col);
      g.fillStyle = grad;
      g.fillRect(0, 0, size, size);
      return c;
    }

    function buildGalaxy() {
      if (!galCoreSprite) {
        galCoreSprite = makeGalSprite(256, [
          [0.0, "rgba(255, 248, 226, 0.95)"],
          [0.25, "rgba(255, 206, 146, 0.36)"],
          [0.62, "rgba(154, 88, 232, 0.10)"],
          [1.0, "rgba(0, 0, 0, 0)"]
        ]);
        galNebSprite = makeGalSprite(192, [
          [0.0, "rgba(176, 104, 255, 0.18)"],
          [0.52, "rgba(255, 128, 192, 0.07)"],
          [1.0, "rgba(0, 0, 0, 0)"]
        ]);
      }
      galaxy = [];
      let seed = 202791;
      const rnd = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
      const arms = 4;

      for (let i = 0; i < 2400; i++) {
        const isHalo = i < 550;
        const arm = i % arms;
        const u = Math.pow(rnd(), isHalo ? 0.55 : 0.78);
        const r = isHalo ? 20 + u * 440 : 12 + u * 390;
        const logTwist = Math.log(1 + r * 0.042) * 4.4;
        const spread = (rnd() + rnd() + rnd() - 1.5) * (isHalo ? 0.95 : 0.52);
        const angle = arm * (Math.PI * 0.5) + logTwist + spread;
        const speed = 0.00028 / (1 + r * 0.0038);
        const warm = rnd();
        galaxy.push({
          r,
          angle,
          speed,
          y: (rnd() + rnd() - 1) * (16 + u * 44),
          size: isHalo ? (0.45 + rnd() * 1.1) : (0.55 + rnd() * 1.55) * (1.15 - u * 0.35),
          cloud: !isHalo && (i % 29 === 0),
          col: r < 72
            ? "#fff4cf"
            : (warm < 0.34 ? "#ffe4ad" : (warm < 0.68 ? "#d8b4ff" : (warm < 0.9 ? "#ffa8d4" : "#b8e2ff")))
        });
      }
    }

    function resize() {
      const isMobile = innerWidth <= 768; const dpr = Math.min(devicePixelRatio || 1, isMobile ? 1.25 : 1.85);
      w = innerWidth; h = innerHeight;
      canvas.width = w * dpr; canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      stars = Array.from({ length: 240 }, () => ({ x: Math.random() * w, y: Math.random() * h * 0.88, r: Math.random() * 1.4 + 0.35, p: Math.random() * 6.28 }));
      fireflies = Array.from({ length: 26 }, () => ({ x: Math.random() * w, y: h * (0.28 + Math.random() * 0.55), vx: (Math.random() - 0.5) * 0.25, vy: (Math.random() - 0.5) * 0.2, p: Math.random() * 6.28, r: 1.5 + Math.random() * 1.4 }));
      buildGalaxy(); buildCity();
    }
    addEventListener("resize", resize); resize();

    function spawnShapeBurst(x, y, shape) {
      const pal = ["#fff3c4", "#ff9ec4", "#b68cff", "#ffd18a", "#9ce8ff"];
      const pts = [];
      if (shape === "heart") {
        for (let i = 0; i < 64; i++) {
          const t = (i / 64) * Math.PI * 2;
          pts.push({ vx: 16 * Math.pow(Math.sin(t), 3) * 0.19, vy: -(13 * Math.cos(t) - 5 * Math.cos(2*t) - 2 * Math.cos(3*t) - Math.cos(4*t)) * 0.19, col: "#ff9ec4" });
        }
      } else if (shape === "star") {
        for (let i = 0; i < 60; i++) {
          const t = (i / 60) * Math.PI * 2;
          const rad = i % 12 < 6 ? 3.5 : 1.5;
          pts.push({ vx: Math.cos(t) * rad, vy: Math.sin(t) * rad, col: "#fff2c6" });
        }
      } else {
        for (let i = 0; i < 70; i++) {
          const a = (Math.PI * 2 * i) / 70;
          const sp = i % 3 === 0 ? 1.5 : 3.3;
          pts.push({ vx: Math.cos(a) * sp, vy: Math.sin(a) * sp, col: pal[i % pal.length] });
        }
      }
      for (const pt of pts) sparks.push({ x, y, vx: pt.vx, vy: pt.vy, life: 1, col: pt.col, trail: [] });
    }

    function launchRocket(tx, ty) {
      const shapes = ["heart", "ring", "star"];
      rockets.push({ x: tx + (Math.random() - 0.5) * 90, y: h * 0.89, tx, ty, vy: -7.5 - Math.random() * 2, shape: shapes[shapeIdx++ % shapes.length], trail: [] });
    }
    function salvo() { for (let i = 0; i < 5; i++) setTimeout(() => launchRocket(w * (0.18 + Math.random() * 0.64), h * (0.18 + Math.random() * 0.26)), i * 240); }
    function launchLantern() { lanterns.push({ x: w * (0.24 + Math.random() * 0.52), y: h * 0.84, vy: -0.95, p: Math.random() * 6.28 }); }

    canvas.addEventListener("pointerdown", e => {
      launchRocket(e.clientX, Math.min(e.clientY, h * 0.62));
      holdTimer = setInterval(() => launchRocket(e.clientX + (Math.random() - 0.5) * 140, h * (0.18 + Math.random() * 0.28)), 260);
    });
    addEventListener("pointerup", () => { clearInterval(holdTimer); holdTimer = null; });

    function loop(now = performance.now()) {
      const dt = Math.min(36, Math.max(8, now - lastNow)); lastNow = now; const s = dt / 16.67;
      ctx.fillStyle = "rgba(5, 3, 14, 0.46)";
      ctx.fillRect(0, 0, w, h);

      const mx = w * 0.88, my = h * 0.2;
      const mg = ctx.createRadialGradient(mx, my, 4, mx, my, 64);
      mg.addColorStop(0, "rgba(255,246,214,0.95)"); mg.addColorStop(0.35, "rgba(255,224,164,0.22)"); mg.addColorStop(1, "rgba(255,224,164,0)");
      ctx.fillStyle = mg; ctx.beginPath(); ctx.arc(mx, my, 64, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = "#fff6d8"; ctx.beginPath(); ctx.arc(mx, my, 9, 0, Math.PI * 2); ctx.fill();

      for (const st of stars) {
        const a = 0.25 + 0.72 * Math.abs(Math.sin(now * 0.0018 + st.p));
        ctx.fillStyle = `rgba(255,248,236,${a})`;
        ctx.beginPath(); ctx.arc(st.x, st.y, st.r, 0, Math.PI * 2); ctx.fill();
      }

      const gx = w * 0.5, gy = h * 0.44;
      ctx.save();
      ctx.globalCompositeOperation = "screen";

      // Niebla profunda extendida (sin recorte ovalado)
      const outer = ctx.createRadialGradient(gx, gy, 8, gx, gy, Math.max(w, h) * 0.58);
      outer.addColorStop(0.0, "rgba(255, 236, 184, 0.24)");
      outer.addColorStop(0.22, "rgba(164, 96, 240, 0.13)");
      outer.addColorStop(0.55, "rgba(92, 42, 168, 0.05)");
      outer.addColorStop(1.0, "rgba(0, 0, 0, 0)");
      ctx.fillStyle = outer;
      ctx.fillRect(0, 0, w, h);

      const breathe = 1 + 0.03 * Math.sin(now * 0.0012);
      if (galCoreSprite) {
        const coreSize = Math.min(w, h) * 0.42 * breathe;
        ctx.globalAlpha = 0.58;
        ctx.drawImage(galCoreSprite, gx - coreSize * 0.5, gy - coreSize * 0.58, coreSize, coreSize * 0.72);
      }

      const cosT = Math.cos(-0.22), sinT = Math.sin(-0.22);
      const stepGal = (typeof innerWidth !== "undefined" && innerWidth <= 768) ? 2 : 1;
      for (let i = 0; i < galaxy.length; i += stepGal) {
        const g = galaxy[i];
        const a = g.angle + now * g.speed * 1.45;
        const rx = g.r * 1.24;
        const ry = g.r * 0.44;
        const lx = Math.cos(a) * rx;
        const ly = Math.sin(a) * ry + g.y * 0.35;
        const x = gx + lx * cosT - ly * sinT;
        const y = gy + lx * sinT + ly * cosT;

        if (g.cloud && galNebSprite) {
          const cs = g.size * 34 * breathe;
          ctx.globalAlpha = 0.16;
          ctx.drawImage(galNebSprite, x - cs * 0.5, y - cs * 0.5, cs, cs);
        } else {
          const edgeFade = Math.max(0.12, 1 - (g.r / 490));
          const tw = 0.65 + 0.35 * Math.sin(now * 0.002 + i * 0.29);
          ctx.globalAlpha = Math.max(0.08, Math.min(0.92, edgeFade * tw));
          ctx.fillStyle = g.col;
          ctx.beginPath();
          ctx.arc(x, y, g.size, 0, Math.PI * 2);
          ctx.fill();
        }
      }
      ctx.restore();
      ctx.globalAlpha = 1;

      // Estrellas fugaces periódicas en el cielo
      const mPhase = (now % 4200) / 4200;
      if (mPhase < 0.18) {
        const mp = mPhase / 0.18;
        const sx = w * 0.12 + mp * w * 0.48;
        const sy = h * 0.1 + mp * h * 0.22;
        const mg = ctx.createLinearGradient(sx, sy, sx - 110, sy - 42);
        mg.addColorStop(0, "rgba(255, 246, 218, 0.95)");
        mg.addColorStop(1, "rgba(255, 246, 218, 0)");
        ctx.strokeStyle = mg; ctx.lineWidth = 2.1;
        ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(sx - 110, sy - 42); ctx.stroke();
      }

      for (const ff of fireflies) {
        ff.x += (ff.vx + Math.sin(now * 0.0012 + ff.p) * 0.16) * s;
        ff.y += (ff.vy + Math.cos(now * 0.0014 + ff.p) * 0.12) * s;
        const fg = ctx.createRadialGradient(ff.x, ff.y, 0.5, ff.x, ff.y, ff.r * 5);
        fg.addColorStop(0, "rgba(255, 232, 145, 0.65)"); fg.addColorStop(1, "rgba(255, 190, 110, 0)");
        ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(ff.x, ff.y, ff.r * 5, 0, Math.PI * 2); ctx.fill();
      }

      rockets = rockets.filter(rk => {
        rk.trail.push([rk.x, rk.y]); if (rk.trail.length > 8) rk.trail.shift();
        rk.x += (rk.tx - rk.x) * 0.03 * s; rk.y += rk.vy * s; rk.vy += 0.09 * s;
        ctx.strokeStyle = "rgba(255, 224, 150, 0.7)"; ctx.lineWidth = 2; ctx.beginPath();
        rk.trail.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke();
        if (rk.vy >= -0.8 || rk.y <= rk.ty) { spawnShapeBurst(rk.x, rk.y, rk.shape); return false; }
        return true;
      });

      sparks = sparks.filter(p => {
        p.trail.push([p.x, p.y]); if (p.trail.length > 5) p.trail.shift();
        p.x += p.vx * s; p.y += p.vy * s; p.vx *= 0.985; p.vy = p.vy * 0.985 + 0.038 * s; p.life -= 0.014 * s;
        ctx.globalAlpha = Math.max(0, p.life); ctx.strokeStyle = p.col; ctx.lineWidth = 1.8; ctx.beginPath();
        p.trail.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke();
        return p.life > 0.03;
      });
      ctx.globalAlpha = 1;

      lanterns = lanterns.filter(l => {
        l.y += l.vy * s;
        l.x += Math.sin(now * 0.0018 + l.p) * 0.55 * s;
        const sway = Math.sin(now * 0.0024 + l.p) * 0.14;
        const scale = Math.max(0.45, Math.min(1.15, 0.72 + (l.y / Math.max(1, h)) * 0.45));

        ctx.save();
        ctx.translate(l.x, l.y);
        ctx.rotate(sway);
        ctx.scale(scale, scale);

        // Resplandor atmosférico cálido
        const glow = ctx.createRadialGradient(0, 0, 4, 0, 0, 56);
        glow.addColorStop(0, "rgba(255, 206, 118, 0.52)");
        glow.addColorStop(0.55, "rgba(255, 118, 72, 0.16)");
        glow.addColorStop(1, "rgba(255, 90, 60, 0)");
        ctx.fillStyle = glow;
        ctx.beginPath(); ctx.arc(0, 0, 56, 0, Math.PI * 2); ctx.fill();

        // Cuerpo de linterna de papel (cónico/abombado)
        const bodyGrad = ctx.createLinearGradient(-16, -24, 16, 20);
        bodyGrad.addColorStop(0.0, "#ff9c6e");
        bodyGrad.addColorStop(0.45, "#ffd07b");
        bodyGrad.addColorStop(0.85, "#ff7b54");
        bodyGrad.addColorStop(1.0, "#b8432b");
        ctx.fillStyle = bodyGrad;
        ctx.beginPath();
        ctx.moveTo(-10, -22);
        ctx.quadraticCurveTo(0, -26, 10, -22);
        ctx.bezierCurveTo(22, -6, 19, 10, 12, 18);
        ctx.lineTo(-12, 18);
        ctx.bezierCurveTo(-19, 10, -22, -6, -10, -22);
        ctx.closePath();
        ctx.fill();

        // Costillas verticales del papel
        ctx.strokeStyle = "rgba(120, 38, 18, 0.32)";
        ctx.lineWidth = 1;
        for (const rx of [-7, 0, 7]) {
          ctx.beginPath();
          ctx.moveTo(rx * 0.65, -22);
          ctx.quadraticCurveTo(rx * 1.45, -2, rx, 18);
          ctx.stroke();
        }

        // Llama interior parpadeante
        const flameFlicker = 0.85 + 0.25 * Math.sin(now * 0.018 + l.p * 3);
        ctx.fillStyle = "rgba(255, 250, 218, 0.95)";
        ctx.beginPath();
        ctx.ellipse(0, 7, 4.5 * flameFlicker, 8.5 * flameFlicker, 0, 0, Math.PI * 2);
        ctx.fill();

        // Aro inferior y superior
        ctx.fillStyle = "#5c2718";
        ctx.fillRect(-12.5, 17, 25, 3.2);
        ctx.fillStyle = "#ffe29e";
        ctx.fillRect(-9.5, -23.5, 19, 2.5);

        ctx.restore();
        return l.y > -70;
      });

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

    // 4. Tarjetas orbitales + modales + API deseos
    const pm = document.getElementById("promise-modal");
    const openPromise = (dateTxt, title, body) => {
      document.getElementById("pm-date").textContent = dateTxt;
      document.getElementById("pm-title").textContent = title;
      document.getElementById("pm-body").textContent = body;
      pm.hidden = false;
    };
    document.getElementById("close-promise").onclick = () => { pm.hidden = true; };

    const fixedCards = [
      { label: "Feliz Año Nuevo 2027", date: "01 ENE 2027", title: "Brindo por nosotros", body: "Que este 2027 nos traiga calma, risas y metas cumplidas." },
      { label: "Te amo", date: "SIEMPRE", title: "Mi bella flor de cerezo", body: "Gracias por estar en cada etapa y hacer que todo tenga sentido." },
      { label: "Mi destino eres tú", date: "PROMESAS 2027", title: "Promesas para 2027", body: "Cuidarnos, escucharnos y volver realidad nuestros deseos." },
    ];
    let orbitItems = [...fixedCards];
    const layer = document.getElementById("orbit-layer");
    const orbitBtns = [];
    function renderOrbit(now) {
      while (orbitBtns.length < orbitItems.length) {
        const b = document.createElement("button"); b.type = "button"; b.className = "orbit-card";
        layer.appendChild(b); orbitBtns.push(b);
      }
      const cx = innerWidth * 0.5, cy = innerHeight * 0.37;
      orbitItems.forEach((item, i) => {
        const b = orbitBtns[i];
        b.textContent = item.label;
        b.onclick = () => openPromise(item.date, item.title, item.body);
        const ang = now * 0.00024 + (i / orbitItems.length) * Math.PI * 2;
        b.style.left = `${cx + Math.cos(ang) * Math.min(innerWidth * 0.34, 330)}px`;
        b.style.top = `${Math.min(innerHeight * 0.54, cy + Math.sin(ang) * Math.min(innerHeight * 0.13, 92))}px`;
        b.style.transform = "translate(-50%, -50%)";
      });
      requestAnimationFrame(renderOrbit);
    }
    requestAnimationFrame(renderOrbit);

    const msgEl = document.getElementById("w-msg"), lenEl = document.getElementById("w-len");
    msgEl.addEventListener("input", () => { lenEl.textContent = `${msgEl.value.length}/280`; });
    const esc = s => String(s).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
    let allWishes = [], activeCat = "Todas";

    function syncOrbit() {
      const wCards = allWishes.filter(w => (w.msg || w.deseo || "").trim()).slice(0, 3).map(w => ({
        label: `${w.to || "2027"}: ${(w.msg || w.deseo || "").slice(0, 18)}`,
        date: w.fecha || "CÁPSULA 2027",
        title: `${w.from || "Alguien"} → ${w.to || "2027"}`,
        body: w.msg || w.deseo || ""
      }));
      orbitItems = [...fixedCards, ...wCards];
    }
    function renderFilters() {
      const row = document.getElementById("cat-filter-row");
      const cats = ["Todas", ...new Set(allWishes.map(w => w.cat || w.categoria || "Libre"))];
      row.innerHTML = cats.map(c => `<button type="button" class="filter-btn ${c === activeCat ? "active" : ""}" data-cat="${esc(c)}">${esc(c)}</button>`).join("");
      row.querySelectorAll("button").forEach(b => { b.onclick = () => { activeCat = b.dataset.cat; renderList(); }; });
    }
    function renderList() {
      const listEl = document.getElementById("w-list");
      const rows = activeCat === "Todas" ? allWishes : allWishes.filter(w => (w.cat || w.categoria || "Libre") === activeCat);
      document.getElementById("w-count").textContent = `${allWishes.length} deseos`;
      if (!rows.length) { listEl.textContent = "Aún no hay deseos aquí."; return; }
      listEl.innerHTML = rows.map(w => {
        const id = w.id || "";
        return `<div class="wish-entry ${w.cumplido ? "done" : ""}">
          <div><strong>${esc(w.from || "Alguien")} → ${esc(w.to || "2027")}:</strong> ${esc(w.msg || "")}</div>
          ${id ? `<div class="wish-actions"><button type="button" class="mini-btn" data-act="done" data-id="${esc(id)}">✓</button><button type="button" class="mini-btn" data-act="del" data-id="${esc(id)}">🗑</button></div>` : ""}
        </div>`;
      }).join("");
      listEl.querySelectorAll(".mini-btn").forEach(btn => {
        btn.onclick = async () => {
          const id = btn.dataset.id;
          await fetch(`/api/deseos/${encodeURIComponent(id)}`, { method: btn.dataset.act === "done" ? "PATCH" : "DELETE" });
          fetchW();
        };
      });
    }
    async function fetchW() {
      try {
        const r = await fetch("/api/deseos"); if (!r.ok) return;
        const data = await r.json();
        allWishes = Array.isArray(data) ? data : (data.deseos || []);
        syncOrbit(); renderFilters(); renderList();
      } catch (_) {}
    }
    document.getElementById("wish-form").onsubmit = async e => {
      e.preventDefault();
      const payload = {
        from: document.getElementById("w-from").value.trim(),
        to: document.getElementById("w-to").value.trim(),
        cat: document.getElementById("w-cat").value.trim() || "Libre",
        msg: msgEl.value.trim(),
      };
      const r = await fetch("/api/deseos", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      if (r.ok) { const data = await r.json(); allWishes = data.deseos || allWishes; syncOrbit(); renderFilters(); renderList(); }
      e.target.reset(); lenEl.textContent = "0/280"; launchLantern(); salvo();
    };
    fetchW();

    document.getElementById("btn-fx").onclick = salvo;
    const bgm = document.getElementById("bgm"), btnAudio = document.getElementById("btn-audio");
    btnAudio.onclick = async () => {
      if (bgm.paused) { try { await bgm.play(); btnAudio.textContent = "Audio: ON"; } catch (_) {} }
      else { bgm.pause(); btnAudio.textContent = "Audio: OFF"; }
    };
    const toastM = document.getElementById("toast-modal");
    document.getElementById("btn-toast").onclick = () => { toastM.hidden = false; };
    document.getElementById("close-toast").onclick = () => { toastM.hidden = true; };
    const vidM = document.getElementById("video-modal"), vid = document.getElementById("vid");
    document.getElementById("btn-video").onclick = () => { bgm.pause(); vidM.hidden = false; vid.play().catch(() => {}); };
    document.getElementById("close-video").onclick = () => { vid.pause(); vidM.hidden = true; };
  </script>
  </div>
</body>
</html>
""".replace("__AUDIO_FILE__", AUDIO_FILE)


@app.get("/")
def index() -> Response:
    return Response(HTML_PAGE, mimetype="text/html; charset=utf-8")


@app.get("/api/deseos")
def get_deseos():
    return jsonify(load_wishes())


@app.post("/api/deseos")
def create_deseo():
    data = request.get_json(silent=True) or {}
    from_txt = str(data.get("from", data.get("de", ""))).strip()[:80]
    to_txt = str(data.get("to", data.get("para", ""))).strip()[:80]
    cat_txt = str(data.get("cat", data.get("categoria", ""))).strip()[:40] or "Libre"
    msg_txt = str(data.get("msg", data.get("deseo", ""))).strip()[:280]
    if not from_txt or not to_txt or not msg_txt:
        return jsonify({"error": "Campos incompletos."}), 400
    wishes = load_wishes()
    new_wish = {
        "id": uuid.uuid4().hex[:8],
        "from": from_txt,
        "to": to_txt,
        "cat": cat_txt,
        "msg": msg_txt,
        "fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "cumplido": False,
    }
    wishes.insert(0, new_wish)
    save_wishes(wishes)
    return jsonify({"deseo": new_wish, "deseos": wishes}), 201


@app.patch("/api/deseos/<wish_id>")
def toggle_deseo(wish_id: str):
    wishes = load_wishes()
    for wish in wishes:
        if wish.get("id") == wish_id:
            wish["cumplido"] = not bool(wish.get("cumplido", False))
            save_wishes(wishes)
            return jsonify({"deseo": wish})
    return jsonify({"error": "Deseo no encontrado."}), 404


@app.delete("/api/deseos/<wish_id>")
def delete_deseo(wish_id: str):
    wishes = load_wishes()
    filtered = [w for w in wishes if w.get("id") != wish_id]
    if len(filtered) == len(wishes):
        return jsonify({"error": "Deseo no encontrado."}), 404
    save_wishes(filtered)
    return jsonify({"ok": True, "deseos": filtered})


@app.get("/static/<path:filename>")
def static_files(filename: str):
    return send_from_directory(STATIC_DIR, filename)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)