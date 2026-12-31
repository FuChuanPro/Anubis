"""「全视之眼 · THE ALL-SEEING EYE」 — Egyptian Mythology Obsidian-Gold Dashboard UI for Anubis v3.0.

Key Upgrades:
- Collaborative-Projects-Only Monitoring: silently filters out unrelated solo chats so attention stays
  100% locked on dual-engine Gemini × Codex research projects and the Master Control Hub.
- Egyptian Mythology Aesthetic: Deep Temple Obsidian & Royal Lapis Night canvas, burnished Pharaonic Gold
  (#D4AF37 / #F2CE6C) cartouche borders and specular hairlines, Nile Turquoise (#2DD4BF) iris telemetry,
  and the sculpted Eye of Horus (Wedjat) emblem.
- Native Anubis v3.0 11-Stage Workflow Support: adaptive 6×2 golden stepper highlighting PaperSpine-Plus
  stages (04b_visuals, 05b_dissolution, 07_delivery), live 5-engine health bar, one-click Defensive
  Dissolution check, and v3.0 default project creation.
"""

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>全视之眼 · THE ALL-SEEING EYE</title>
<link rel="icon" href="/assets/all_seeing_eye_logo.ico" sizes="any" />
<link rel="icon" type="image/svg+xml" href="/assets/all_seeing_eye_logo.svg" />
<link rel="icon" type="image/png" sizes="32x32" href="/assets/all_seeing_eye_32.png" />
<link rel="icon" type="image/png" sizes="48x48" href="/assets/all_seeing_eye_48.png" />
<style>
  :root {
    /* Egyptian Temple Obsidian × Royal Lapis × Burnished Sacred Gold */
    --bg-canvas: #07090F;
    --bg-rail: #0B0E18;
    --well-bg: rgba(13, 17, 30, 0.88);
    --card-bg: #111625;
    --card-elev: #171E32;
    --card-hover: #1D2640;

    /* Sacred Gold & Lapis Hairlines */
    --gold-bright: #FFF0B8;
    --gold: #E8C35A;
    --gold-deep: #B58524;
    --lapis: #1E3A78;
    --nile: #2DD4BF;
    --nile-bright: #67E8F9;

    --line: rgba(212, 175, 55, 0.14);
    --line-hi: rgba(232, 195, 90, 0.34);
    --line-subtle: rgba(255, 255, 255, 0.06);
    --spec-top: inset 0 1px 0 rgba(255, 236, 179, 0.14);
    --shadow-card: 0 12px 32px rgba(0, 0, 0, 0.56);

    /* Crisp High-Contrast Ink */
    --ink-1: #F8F4E8;
    --ink-2: #C2C7D6;
    --ink-3: #8089A0;

    /* Semantic Mythology Telemetry Signals */
    --input: #34F5C5;     /* Horus Emerald-Cyan: Waiting for user input */
    --live: #F2CE6C;      /* Sun-Gold: Active / Responding / Handoff */
    --unread: #F59E0B;    /* Desert Amber: Unread / Attention */
    --ok: #2DD4BF;        /* Nile Turquoise: Completed / Verified PASS */
    --err: #F87171;       /* Carnelian Crimson: Error / Alert */
    --gold-grad: linear-gradient(90deg, #B58524 0%, #F2CE6C 45%, #2DD4BF 100%);

    --r-well: 14px;
    --r-card: 10px;
    --r-pill: 8px;
    --sb-w: 248px;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0; padding: 0; height: 100%;
    background: var(--bg-canvas);
    color: var(--ink-1);
    font-family: "Inter", "PingFang SC", "Microsoft YaHei UI", -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 13px;
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }

  /* Subtle Egyptian Temple Ambient Sky + Solar Halo + Geometric Lattice */
  .ambient-bg {
    position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background:
      radial-gradient(640px 420px at 14% 0%, rgba(212, 175, 55, 0.085), transparent 64%),
      radial-gradient(760px 480px at 84% 4%, rgba(45, 212, 191, 0.065), transparent 64%),
      radial-gradient(900px 540px at 52% 100%, rgba(30, 58, 120, 0.14), transparent 70%);
  }
  .ambient-bg::after {
    content: ""; position: absolute; inset: 0; opacity: 0.04;
    background-image:
      linear-gradient(rgba(232, 195, 90, 0.35) 1px, transparent 1px),
      linear-gradient(90deg, rgba(232, 195, 90, 0.35) 1px, transparent 1px);
    background-size: 48px 48px;
    mask-image: radial-gradient(ellipse 80% 60% at 50% 0%, #000 10%, transparent 80%);
  }

  /* === App Shell === */
  .app-shell {
    position: relative; z-index: 1;
    display: grid; grid-template-columns: var(--sb-w) minmax(0, 1fr);
    height: 100vh; width: 100vw;
    transition: grid-template-columns 0.22s cubic-bezier(0.2, 0.8, 0.2, 1);
  }
  .app-shell.collapsed { --sb-w: 68px; }

  /* === Left Temple Sidebar === */
  .sidebar {
    background: linear-gradient(180deg, #0D111E 0%, #090C15 100%);
    border-right: 1px solid var(--line);
    display: flex; flex-direction: column;
    height: 100vh; padding: 14px 10px 14px;
    overflow-y: auto; overflow-x: hidden;
    user-select: none;
  }
  .sb-head {
    display: flex; align-items: center; justify-content: space-between;
    gap: 8px; padding: 2px 6px 14px;
    border-bottom: 1px solid rgba(212, 175, 55, 0.14);
    margin-bottom: 12px;
  }
  .brand { display: flex; align-items: center; gap: 10px; min-width: 0; }
  .brand-mark {
    width: 34px; height: 34px; flex-shrink: 0;
    border-radius: 50%;
    filter: drop-shadow(0 0 10px rgba(232, 195, 90, 0.34));
  }
  .brand-word { min-width: 0; }
  .brand-title {
    font-family: "Cinzel", "Noto Serif SC", "Songti SC", Georgia, serif;
    font-size: 14px; font-weight: 700; letter-spacing: 0.08em;
    background: linear-gradient(180deg, #FFF3C4 0%, #E8C35A 60%, #C6932E 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    white-space: nowrap;
  }
  .brand-sub {
    font-family: "JetBrains Mono", Consolas, monospace;
    font-size: 10px; letter-spacing: 0.10em; color: var(--nile);
    white-space: nowrap; opacity: 0.88;
  }

  .collapse-btn {
    width: 28px; height: 28px; flex-shrink: 0;
    border-radius: 7px; border: 1px solid var(--line);
    background: rgba(232, 195, 90, 0.04); color: var(--ink-3);
    display: inline-flex; align-items: center; justify-content: center;
    cursor: pointer; transition: all 0.15s ease;
  }
  .collapse-btn:hover { background: rgba(232, 195, 90, 0.12); color: var(--gold-bright); border-color: var(--line-hi); }

  /* Sidebar Sections & Tree */
  .sb-section { margin-bottom: 14px; }
  .sb-section-btn {
    width: 100%; display: flex; align-items: center; justify-content: space-between;
    padding: 5px 8px; border: none; background: transparent;
    color: var(--gold); font-size: 11px; font-weight: 600; letter-spacing: 0.08em;
    text-transform: uppercase; cursor: pointer; border-radius: 6px;
    font-family: inherit; opacity: 0.82;
  }
  .sb-section-btn:hover { color: var(--gold-bright); background: rgba(232, 195, 90, 0.06); opacity: 1; }
  .sb-section-btn svg { transition: transform 0.18s ease; opacity: 0.7; }
  .sb-section.closed .sb-section-btn svg { transform: rotate(-90deg); }
  .sb-section.closed .sb-tree { display: none; }

  .sb-tree { position: relative; padding-left: 16px; margin-left: 9px; margin-top: 3px; }
  .sb-tree::before {
    content: ""; position: absolute; left: 0; top: 4px; bottom: 16px;
    width: 1px; background: rgba(212, 175, 55, 0.22);
  }
  .sb-tree .sb-item { position: relative; }
  .sb-tree .sb-item::before {
    content: ""; position: absolute; left: -16px; top: 50%;
    width: 11px; height: 1px; background: rgba(212, 175, 55, 0.22);
  }

  .sb-item {
    width: 100%; display: flex; align-items: center; gap: 10px;
    padding: 7px 10px; margin: 2px 0;
    border-radius: 8px; border: 1px solid transparent;
    background: transparent; color: var(--ink-2);
    font-size: 13px; font-weight: 500; font-family: inherit;
    cursor: pointer; text-align: left; transition: all 0.15s ease;
  }
  .sb-item:hover {
    background: rgba(232, 195, 90, 0.06);
    border-color: rgba(232, 195, 90, 0.14);
    color: var(--gold-bright);
  }
  .sb-item.active {
    background: linear-gradient(90deg, rgba(232, 195, 90, 0.15) 0%, rgba(45, 212, 191, 0.07) 100%);
    border-color: rgba(232, 195, 90, 0.36);
    color: var(--gold-bright); font-weight: 600;
    box-shadow: inset 0 1px 0 rgba(255, 240, 184, 0.15);
  }
  .sb-ico {
    width: 16px; height: 16px; flex-shrink: 0;
    display: inline-flex; align-items: center; justify-content: center; opacity: 0.88;
  }
  .sb-item.active .sb-ico { color: var(--gold); opacity: 1; }
  .sb-label { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .sb-right { display: inline-flex; align-items: center; gap: 6px; flex-shrink: 0; }
  .sb-badge {
    font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px;
    padding: 1px 7px; border-radius: 999px;
    background: rgba(255, 255, 255, 0.05); color: var(--ink-3);
    font-variant-numeric: tabular-nums;
  }
  .sb-badge.input { background: rgba(52, 245, 197, 0.14); color: var(--input); border: 1px solid rgba(52, 245, 197, 0.38); }
  .sb-badge.live { background: rgba(242, 206, 108, 0.14); color: var(--gold-bright); border: 1px solid rgba(232, 195, 90, 0.42); }
  .sb-badge.amber { background: rgba(245, 158, 11, 0.14); color: var(--unread); border: 1px solid rgba(245, 158, 11, 0.38); }

  .sb-collab-pill {
    margin: 4px 6px 12px; padding: 7px 10px; border-radius: 8px;
    background: linear-gradient(135deg, rgba(212, 175, 55, 0.10), rgba(45, 212, 191, 0.06));
    border: 1px solid rgba(212, 175, 55, 0.26);
    font-size: 11px; color: var(--gold-bright);
    display: flex; align-items: center; justify-content: space-between; gap: 6px;
  }

  .sb-foot {
    margin-top: auto; padding-top: 12px; border-top: 1px solid var(--line);
    display: flex; flex-direction: column; gap: 8px;
  }
  .sync-row {
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 6px; font-size: 11px; color: var(--ink-3);
  }

  /* Collapsed Sidebar */
  .app-shell.collapsed .brand-word,
  .app-shell.collapsed .sb-label,
  .app-shell.collapsed .sb-right,
  .app-shell.collapsed .sb-section-btn,
  .app-shell.collapsed .sb-collab-pill,
  .app-shell.collapsed .sync-row,
  .app-shell.collapsed .sb-foot-btn-txt { display: none; }
  .app-shell.collapsed .sb-head { justify-content: center; padding: 0 0 12px; gap: 0; }
  .app-shell.collapsed .brand { display: none; }
  .app-shell.collapsed .sb-tree { padding-left: 0; margin-left: 0; }
  .app-shell.collapsed .sb-tree::before,
  .app-shell.collapsed .sb-tree .sb-item::before { display: none; }
  .app-shell.collapsed .sb-item { justify-content: center; padding: 8px; }
  .app-shell.collapsed .collapse-btn svg { transform: rotate(180deg); }

  /* === Right Main Workspace === */
  .workspace {
    display: flex; flex-direction: column; min-width: 0; height: 100vh; overflow: hidden;
  }
  .topbar {
    height: 54px; flex-shrink: 0;
    padding: 0 28px;
    border-bottom: 1px solid var(--line);
    background: rgba(11, 14, 24, 0.84);
    -webkit-backdrop-filter: blur(20px); backdrop-filter: blur(20px);
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
  }
  .breadcrumb { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--ink-3); }
  .crumb-root {
    font-family: "Cinzel", "Noto Serif SC", Georgia, serif;
    color: var(--gold); font-weight: 600; letter-spacing: 0.04em;
  }
  .crumb-sep { color: var(--gold-deep); opacity: 0.65; }
  .crumb-cur { color: var(--ink-1); font-weight: 600; }
  .topbar-actions { display: flex; align-items: center; gap: 8px; }

  .canvas-scroll { flex: 1; overflow-y: auto; padding: 22px 28px 48px; }
  .canvas-inner { max-width: 1340px; margin: 0 auto; display: flex; flex-direction: column; gap: 18px; }

  .view-pane { animation: viewMorph 0.18s cubic-bezier(0.2, 0.8, 0.2, 1); display: flex; flex-direction: column; gap: 18px; }
  @keyframes viewMorph {
    from { opacity: 0; filter: blur(3px); transform: translateY(4px); }
    to { opacity: 1; filter: blur(0); transform: translateY(0); }
  }
  .hidden { display: none !important; }

  .page-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
  .page-title {
    margin: 0;
    font-family: "Cinzel", "Noto Serif SC", "Songti SC", Georgia, serif;
    font-size: 20px; font-weight: 700; letter-spacing: 0.04em;
    color: var(--gold-bright);
  }
  .page-sub { margin: 4px 0 0; font-size: 12px; color: var(--ink-3); }

  /* Egyptian Cartouche Ornament Divider */
  .temple-rule {
    display: flex; align-items: center; gap: 10px; color: var(--gold-deep);
    font-size: 10px; letter-spacing: 0.24em; user-select: none; opacity: 0.72;
  }
  .temple-rule::before, .temple-rule::after {
    content: ""; flex: 1; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(212, 175, 55, 0.36), transparent);
  }

  /* === Tactile Sacred-Gold Buttons === */
  .btn {
    background: var(--card-elev); color: var(--ink-2);
    border: 1px solid var(--line); border-radius: var(--r-pill);
    box-shadow: var(--spec-top);
    padding: 5px 11px; font-size: 12px; font-weight: 500; cursor: pointer;
    font-family: inherit; transition: all 0.15s ease;
    display: inline-flex; align-items: center; justify-content: center; gap: 6px; white-space: nowrap;
  }
  .btn:hover { background: var(--card-hover); border-color: var(--line-hi); color: var(--gold-bright); }
  .btn.gold {
    background: linear-gradient(135deg, #F2CE6C 0%, #C89328 100%);
    color: #090C15; border-color: #FFF0B8; font-weight: 700;
    box-shadow: 0 3px 14px rgba(212, 175, 55, 0.28);
  }
  .btn.gold:hover { filter: brightness(1.08); color: #05070E; box-shadow: 0 5px 20px rgba(232, 195, 90, 0.42); }
  .btn.nile {
    background: rgba(45, 212, 191, 0.14); color: var(--nile-bright);
    border-color: rgba(45, 212, 191, 0.42); font-weight: 600;
  }
  .btn.nile:hover { background: rgba(45, 212, 191, 0.24); border-color: var(--nile-bright); color: #FFFFFF; }
  .btn.ghost { background: transparent; border-color: transparent; box-shadow: none; padding: 4px 8px; }
  .btn.ghost:hover { background: rgba(232, 195, 90, 0.08); color: var(--gold-bright); }
  .btn.xs { padding: 4px 9px; font-size: 12px; border-radius: 6px; }
  .btn:disabled { opacity: 0.48; cursor: not-allowed; }

  /* === Nested Sacred Wells === */
  .well {
    background: var(--well-bg);
    border: 1px solid var(--line);
    border-radius: var(--r-well);
    padding: 6px;
    display: flex; flex-direction: column; gap: 6px;
  }
  .well-header {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 8px 12px 4px; flex-wrap: wrap;
  }
  .well-title-wrap { display: flex; align-items: center; gap: 8px; }
  .well-title { font-size: 13px; font-weight: 600; color: var(--gold-bright); letter-spacing: 0.02em; }
  .well-meta { font-size: 12px; color: var(--ink-3); font-variant-numeric: tabular-nums; }

  .inner-card {
    background: var(--card-bg);
    border: 1px solid var(--line);
    border-radius: var(--r-card);
    box-shadow: var(--spec-top), var(--shadow-card);
    overflow: hidden;
  }
  .inner-card-sacred { position: relative; }
  .inner-card-sacred::before {
    content: ""; display: block; height: 2px; width: 100%; background: var(--gold-grad); opacity: 0.94;
  }

  /* Semantic Status Dots & Pills */
  .dot { width: 7px; height: 7px; border-radius: 50%; display: inline-block; flex-shrink: 0; }
  .dot-input { background: var(--input); box-shadow: 0 0 10px var(--input); animation: breathe 1.15s ease-in-out infinite; }
  .dot-live { background: var(--live); box-shadow: 0 0 10px var(--gold); animation: breathe 1.6s ease-in-out infinite; }
  .dot-amber { background: var(--unread); box-shadow: 0 0 8px rgba(245, 158, 11, 0.72); }
  .dot-ok { background: var(--ok); box-shadow: 0 0 6px rgba(45, 212, 191, 0.55); }
  .dot-off { background: #3D455C; }
  @keyframes breathe { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.4; transform: scale(0.76); } }

  .soft-pill {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 2px 9px; border-radius: 999px; font-size: 11px; font-weight: 600;
    border: 1px solid var(--line); background: rgba(255, 255, 255, 0.04); color: var(--ink-2);
  }
  .soft-pill.input { color: var(--input); border-color: rgba(52, 245, 197, 0.44); background: rgba(52, 245, 197, 0.11); }
  .soft-pill.live { color: var(--gold-bright); border-color: rgba(232, 195, 90, 0.48); background: rgba(212, 175, 55, 0.14); }
  .soft-pill.ok { color: var(--nile-bright); border-color: rgba(45, 212, 191, 0.42); background: rgba(45, 212, 191, 0.12); }
  .soft-pill.amber { color: var(--unread); border-color: rgba(245, 158, 11, 0.44); background: rgba(245, 158, 11, 0.11); }
  .soft-pill.v3 { color: #090C15; border-color: #FFF0B8; background: linear-gradient(90deg, #F2CE6C, #D4A537); font-weight: 700; }

  /* === Band 1: 3-Column Sacred Telemetry Bento === */
  .bento-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; }
  .tele-card {
    padding: 16px 18px; display: flex; flex-direction: column; justify-content: space-between; gap: 12px;
    height: 100%;
  }
  .tele-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
  .tele-brand { display: flex; align-items: center; gap: 10px; }
  .tele-name { font-size: 13px; font-weight: 600; color: var(--gold-bright); }

  .kpi-row { display: flex; align-items: baseline; justify-content: space-between; gap: 10px; }
  .kpi-num {
    font-size: 38px; font-weight: 300; letter-spacing: -0.04em; line-height: 1;
    color: #FFFFFF; font-variant-numeric: tabular-nums;
  }
  .kpi-unit { font-size: 15px; color: var(--gold); margin-left: 2px; }
  .kpi-meta { text-align: right; font-size: 12px; color: var(--ink-3); line-height: 1.4; }
  .kpi-meta strong { color: var(--ink-2); font-weight: 500; display: block; }

  /* 3x24 Sacred Dot-Matrix Quota Micro-Chart */
  .dot-matrix {
    display: grid; grid-template-columns: repeat(24, minmax(0, 1fr)); gap: 4px;
    padding: 6px 0 4px; align-items: end;
  }
  .dm-col { display: flex; flex-direction: column-reverse; gap: 4px; align-items: center; }
  .dm-dot {
    width: 4px; height: 4px; border-radius: 50%;
    background: rgba(255, 255, 255, 0.08);
    transition: background 0.35s ease, box-shadow 0.35s ease;
  }
  .dm-dot.on-nile { background: #2DD4BF; box-shadow: 0 0 6px rgba(45, 212, 191, 0.55); }
  .dm-dot.on-nile-hi { background: #67E8F9; box-shadow: 0 0 8px rgba(103, 232, 249, 0.72); }
  .dm-dot.on-gold { background: #D4A537; box-shadow: 0 0 6px rgba(212, 165, 55, 0.50); }
  .dm-dot.on-gold-hi { background: #FFF0B8; box-shadow: 0 0 8px rgba(255, 240, 184, 0.70); }
  .dm-dot.on-warn { background: #F59E0B; box-shadow: 0 0 6px rgba(245, 158, 11, 0.55); }
  .dm-dot.on-low { background: #F87171; box-shadow: 0 0 7px rgba(248, 113, 113, 0.65); }

  .tele-foot {
    display: flex; align-items: center; justify-content: space-between; gap: 8px;
    padding-top: 10px; border-top: 1px solid var(--line-subtle);
  }
  .stat-strip { display: flex; align-items: center; gap: 14px; }
  .st-pair { display: inline-flex; align-items: baseline; gap: 5px; font-size: 12px; color: var(--ink-3); }
  .st-v { font-family: "JetBrains Mono", Consolas, monospace; font-size: 13px; font-weight: 600; color: var(--ink-1); font-variant-numeric: tabular-nums; }
  .st-v.input { color: var(--input); }
  .st-v.live { color: var(--gold-bright); }
  .st-v.amber { color: var(--unread); }

  /* === Band 2: PaperSpine-Plus Sacred Engine Ribbon === */
  .engine-ribbon {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
    padding: 11px 16px;
    background: linear-gradient(90deg, rgba(17, 22, 37, 0.95), rgba(22, 34, 62, 0.90), rgba(17, 22, 37, 0.95));
    border: 1px solid rgba(232, 195, 90, 0.28);
    border-radius: var(--r-card);
  }
  .engine-chips { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; }
  .eng-chip {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 3px 10px; border-radius: 6px; font-size: 12px;
    background: rgba(7, 9, 15, 0.65); border: 1px solid var(--line); color: var(--ink-2);
  }
  .eng-chip.ready { border-color: rgba(45, 212, 191, 0.36); color: var(--ink-1); }
  .eng-chip.missing { border-color: rgba(248, 113, 113, 0.44); color: var(--err); }

  /* === Collaborative Project Cards === */
  .p0-item {
    padding: 16px 18px; border-bottom: 1px solid var(--line);
    transition: background 0.15s ease;
  }
  .p0-item:last-child { border-bottom: none; }
  .p0-row-top { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
  .code-pill {
    font-family: "JetBrains Mono", Consolas, monospace; font-size: 12px; font-weight: 700;
    padding: 2px 8px; border-radius: 6px;
    background: rgba(212, 175, 55, 0.15); border: 1px solid rgba(232, 195, 90, 0.48);
    color: var(--gold-bright);
  }
  .p0-name { font-size: 14px; font-weight: 600; color: #FFFFFF; }
  .p0-folder { font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; color: var(--ink-3); margin-top: 4px; }

  .handoff-rail {
    margin-top: 12px; padding: 11px 14px; border-radius: 8px;
    background: rgba(7, 9, 15, 0.72); border: 1px solid var(--line);
    display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
  }

  /* Adaptive 11-Stage / 8-Stage Sacred Cartouche Stepper */
  .progress-shell {
    margin-top: 12px; padding: 12px 14px; border-radius: 8px;
    background: rgba(7, 9, 15, 0.72); border: 1px solid var(--line);
  }
  .progress-head {
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; margin-bottom: 8px;
  }
  .progress-summary { font-size: 12px; color: var(--ink-2); }
  .progress-nums {
    display: flex; align-items: center; gap: 12px;
    font-family: "JetBrains Mono", Consolas, monospace; font-size: 12px; color: var(--ink-2);
    font-variant-numeric: tabular-nums;
  }
  .progress-pct { font-size: 13px; font-weight: 700; color: var(--gold-bright); }
  .progress-bar-track {
    height: 5px; width: 100%; border-radius: 999px;
    background: rgba(255, 255, 255, 0.08); overflow: hidden;
  }
  .progress-bar-fill {
    height: 100%; border-radius: 999px;
    transition: width 0.55s cubic-bezier(0.2, 0.8, 0.2, 1);
    background: linear-gradient(90deg, #B58524, #F2CE6C, #2DD4BF);
  }
  .progress-bar-fill.maint { background: linear-gradient(90deg, #0D9488, #2DD4BF, #F2CE6C); }

  .stage-track {
    display: grid; grid-template-columns: repeat(var(--cols, 6), minmax(0, 1fr));
    gap: 1px; background: rgba(212, 175, 55, 0.16); border: 1px solid rgba(212, 175, 55, 0.18);
    border-radius: 8px; overflow: hidden; margin-top: 10px;
  }
  .stage-node { background: #0D111D; padding: 8px 10px; position: relative; }
  .stage-node::before { content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px; background: rgba(255, 255, 255, 0.05); }
  .stage-node.done { background: rgba(45, 212, 191, 0.075); }
  .stage-node.done::before { background: var(--ok); }
  .stage-node.active { background: rgba(232, 195, 90, 0.13); }
  .stage-node.active::before { background: var(--gold-bright); box-shadow: 0 0 8px var(--gold); }
  .stage-node.pending { opacity: 0.64; }
  .stage-node.maint { background: rgba(45, 212, 191, 0.10); }
  .stage-node.maint::before { background: linear-gradient(90deg, #2DD4BF, #F2CE6C); }
  .stage-node.v3-node { box-shadow: inset 0 -1px 0 rgba(232, 195, 90, 0.22); }
  .stage-node-name {
    font-size: 12px; font-weight: 500; color: var(--ink-1);
    white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
    display: flex; align-items: center; justify-content: space-between; gap: 4px;
  }
  .stage-v3-tag {
    font-family: "JetBrains Mono", Consolas, monospace; font-size: 9px; font-weight: 700;
    padding: 0 4px; border-radius: 4px; color: #090C15; background: var(--gold);
    flex-shrink: 0;
  }
  .stage-node-meta {
    font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; color: var(--ink-3);
    margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }
  .stage-node.done .stage-node-meta { color: var(--nile); }
  .stage-node.active .stage-node-meta { color: var(--gold-bright); }
  .stage-node.maint .stage-node-meta { color: var(--ok); }

  /* Anubis v3.0 / v2.0 Artifact & Review Strips */
  .v2-strip {
    margin-top: 10px; padding: 11px 14px; border-radius: 8px;
    background: rgba(7, 9, 15, 0.72); border: 1px solid var(--line);
    display: flex; flex-direction: column; gap: 8px;
  }
  .v2-strip.v3-gold {
    border-color: rgba(232, 195, 90, 0.34);
    background: linear-gradient(135deg, rgba(22, 30, 52, 0.85), rgba(11, 16, 30, 0.90));
  }
  .v2-strip-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap; }
  .v2-label { font-size: 12px; font-weight: 600; color: var(--gold-bright); }
  .v2-chips { display: flex; flex-wrap: wrap; gap: 7px; }
  .v2-chip {
    display: inline-flex; align-items: center; gap: 6px;
    padding: 4px 10px; border-radius: 6px; font-size: 12px;
    background: rgba(255, 255, 255, 0.035); border: 1px solid var(--line); color: var(--ink-2);
  }
  .v2-chip.active { border-color: rgba(232, 195, 90, 0.56); background: rgba(212, 175, 55, 0.14); color: var(--gold-bright); }
  .v2-chip.ok { border-color: rgba(45, 212, 191, 0.45); background: rgba(45, 212, 191, 0.12); color: var(--nile-bright); }
  .v2-chip.warn { border-color: rgba(245, 158, 11, 0.52); background: rgba(245, 158, 11, 0.12); color: var(--unread); }
  .v2-chip.alert { border-color: rgba(248, 113, 113, 0.58); background: rgba(239, 68, 68, 0.14); color: var(--err); }

  .v2-parallel-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
  .v2-track-box {
    padding: 9px 12px; border-radius: 8px;
    background: var(--card-bg); border: 1px solid var(--line);
    display: flex; flex-direction: column; gap: 4px;
  }
  .v2-track-box.live { border-color: rgba(232, 195, 90, 0.52); background: rgba(212, 175, 55, 0.09); }
  .v2-track-box.done { border-color: rgba(45, 212, 191, 0.44); background: rgba(45, 212, 191, 0.07); }
  .v2-score-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
  .v2-score-box {
    padding: 8px 12px; border-radius: 8px; background: var(--card-bg); border: 1px solid var(--line);
    display: flex; align-items: baseline; justify-content: space-between; gap: 8px;
  }

  /* Blueprint Grid for Engines View */
  .blueprint-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
  .bp-card {
    padding: 13px 15px; border-radius: 10px;
    background: var(--card-bg); border: 1px solid var(--line);
    display: flex; flex-direction: column; gap: 6px;
  }
  .bp-card.v3-star {
    border-color: rgba(232, 195, 90, 0.48);
    background: linear-gradient(150deg, rgba(212, 175, 55, 0.11), rgba(17, 22, 37, 0.96));
  }
  .bp-idx { font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; color: var(--gold); font-weight: 700; }
  .bp-title { font-size: 13px; font-weight: 600; color: #FFFFFF; }
  .bp-desc { font-size: 12px; color: var(--ink-3); line-height: 1.48; }

  .empty-box {
    padding: 20px 22px; font-size: 12px; color: var(--ink-3);
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  }
  .sec-divider {
    padding: 8px 18px; background: rgba(7, 9, 15, 0.62);
    border-top: 1px solid var(--line); border-bottom: 1px solid var(--line);
    font-size: 12px; font-weight: 600; color: var(--gold);
  }
  .mono { font-family: "JetBrains Mono", Consolas, monospace; font-size: 12px; font-variant-numeric: tabular-nums; }

  /* Toggle */
  .toggle { position: relative; display: inline-block; width: 38px; height: 20px; flex-shrink: 0; }
  .toggle input { opacity: 0; width: 0; height: 0; }
  .toggle-track {
    position: absolute; inset: 0; border-radius: 20px; cursor: pointer;
    background: rgba(255, 255, 255, 0.10); border: 1px solid var(--line-hi); transition: 0.18s;
  }
  .toggle-track::before {
    content: ""; position: absolute; left: 2px; top: 2px; width: 14px; height: 14px;
    border-radius: 50%; background: var(--ink-2); transition: transform 0.18s, background 0.18s;
  }
  .toggle input:checked + .toggle-track { background: rgba(212, 175, 55, 0.36); border-color: var(--gold); }
  .toggle input:checked + .toggle-track::before { transform: translateX(18px); background: var(--gold-bright); }

  /* Modals */
  .modal-bg {
    position: fixed; inset: 0; z-index: 80;
    background: rgba(4, 6, 12, 0.78);
    -webkit-backdrop-filter: blur(12px); backdrop-filter: blur(12px);
    display: flex; align-items: center; justify-content: center; padding: 20px;
  }
  .modal {
    width: 100%; max-width: 500px;
    background: var(--card-bg); border: 1px solid var(--line-hi);
    border-radius: var(--r-well); padding: 22px 24px;
    box-shadow: var(--spec-top), 0 24px 64px rgba(0, 0, 0, 0.72);
  }
  .modal h3 {
    margin: 0 0 6px; font-family: "Cinzel", "Noto Serif SC", Georgia, serif;
    font-size: 16px; font-weight: 700; color: var(--gold-bright);
  }
  .modal p { margin: 0 0 16px; font-size: 12px; color: var(--ink-2); line-height: 1.55; }
  .field { margin-bottom: 12px; }
  .field label { display: block; font-size: 12px; color: var(--gold); margin-bottom: 5px; font-weight: 500; }
  .input, .select {
    width: 100%; padding: 8px 11px; border-radius: var(--r-pill);
    background: var(--bg-rail); border: 1px solid var(--line-hi);
    color: var(--ink-1); font-size: 13px; font-family: inherit; outline: none;
  }
  .input:focus, .select:focus { border-color: var(--gold-bright); box-shadow: 0 0 0 2px rgba(232, 195, 90, 0.16); }
  .modal-foot { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }

  /* Toast */
  .toast {
    position: fixed; right: 24px; bottom: 24px; z-index: 99;
    padding: 10px 16px; border-radius: var(--r-card);
    background: var(--card-elev); border: 1px solid var(--line-hi);
    box-shadow: var(--spec-top), 0 12px 32px rgba(0, 0, 0, 0.65);
    color: var(--gold-bright); font-size: 13px; opacity: 0; transform: translateY(8px);
    pointer-events: none; transition: all 0.2s ease;
  }
  .toast.show { opacity: 1; transform: translateY(0); }

  /* Stream rows (used for matched collab pairs & notification log) */
  .stream-row {
    padding: 12px 16px; border-bottom: 1px solid var(--line-subtle);
    display: grid; grid-template-columns: 14px minmax(0, 1fr) auto;
    gap: 12px; align-items: start;
  }
  .stream-row:last-child { border-bottom: none; }
  .row-gutter { padding-top: 5px; display: flex; justify-content: center; }
  .row-title { font-size: 13px; font-weight: 600; color: var(--ink-1); }
  .row-sub { font-size: 12px; color: var(--ink-3); margin-top: 3px; }
  .row-right { display: flex; flex-direction: column; align-items: flex-end; gap: 4px; flex-shrink: 0; }
  .row-time { font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; color: var(--ink-3); }

  /* Manual / Guide Concise Layout */
  .manual-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
  .manual-card {
    padding: 15px 16px; border-radius: 10px;
    background: var(--card-bg); border: 1px solid var(--line);
    display: flex; flex-direction: column; gap: 7px;
  }
  .manual-card.featured {
    border-color: rgba(232, 195, 90, 0.42);
    background: linear-gradient(145deg, rgba(212, 175, 55, 0.10), rgba(17, 22, 37, 0.96));
  }
  .manual-kicker { font-family: "JetBrains Mono", Consolas, monospace; font-size: 11px; color: var(--gold); font-weight: 700; }
  .manual-h { font-size: 14px; font-weight: 600; color: var(--gold-bright); }
  .manual-p { font-size: 12px; color: var(--ink-2); line-height: 1.55; margin: 0; }
  .manual-table { width: 100%; border-collapse: collapse; font-size: 12px; }
  .manual-table th {
    text-align: left; padding: 9px 12px; color: var(--gold-bright); font-weight: 600;
    border-bottom: 1px solid rgba(232, 195, 90, 0.34); background: rgba(7, 9, 15, 0.55);
  }
  .manual-table td {
    padding: 8px 12px; color: var(--ink-2); border-bottom: 1px solid var(--line-subtle); vertical-align: top;
  }
  .manual-table tr:last-child td { border-bottom: none; }
  .cmd-row {
    display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap;
    padding: 9px 12px; border-radius: 8px;
    background: rgba(7, 9, 15, 0.72); border: 1px solid var(--line);
  }
  .cmd-code { font-family: "JetBrains Mono", Consolas, monospace; font-size: 12px; color: var(--nile-bright); }

  @media (max-width: 1140px) {
    .bento-3, .v2-parallel-grid, .v2-score-grid, .blueprint-grid, .manual-grid { grid-template-columns: 1fr; }
    .stage-track { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }
  }
  @media (max-width: 820px) {
    .app-shell { grid-template-columns: 68px minmax(0, 1fr); }
  }
</style>
</head>
<body>
<div class="ambient-bg"></div>

<div id="appShell" class="app-shell">
  <!-- LEFT EGYPTIAN TEMPLE SIDEBAR -->
  <aside class="sidebar">
    <div class="sb-head">
      <div class="brand">
        <img class="brand-mark" src="/assets/all_seeing_eye_logo.svg" alt="全视之眼" />
        <div class="brand-word">
          <div class="brand-title">全视之眼</div>
          <div class="brand-sub">ANUBIS v3 · WEDJAT</div>
        </div>
      </div>
      <button class="collapse-btn" onclick="toggleSidebar()" title="展开 / 折叠侧栏">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="15 18 9 12 15 6"/></svg>
      </button>
    </div>

    <div class="sb-collab-pill">
      <span>◈ 仅监控双端合作项目</span>
      <span id="sbSoloFiltered" class="mono" style="color:var(--nile)">已静默单端</span>
    </div>

    <!-- Section 1: 圣殿视野 (Collaborative Views Only) -->
    <div class="sb-section" id="secViews">
      <button class="sb-section-btn" onclick="toggleSection('secViews')">
        <span>圣殿视野</span>
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
      </button>
      <div class="sb-tree">
        <button class="sb-item active" data-view="overview" onclick="setView('overview')" title="神殿总览">
          <span class="sb-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg></span>
          <span class="sb-label">神殿总览</span>
          <span class="sb-right"><span id="sbAllWait" class="sb-badge input hidden">0</span></span>
        </button>
        <button class="sb-item" data-view="collab" onclick="setView('collab')" title="合作项目">
          <span class="sb-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg></span>
          <span class="sb-label">合作项目</span>
          <span class="sb-right"><span id="sbCollabBadge" class="sb-badge live">0</span></span>
        </button>
        <button class="sb-item" data-view="engines" onclick="setView('engines')" title="Anubis v3.0 流程与引擎">
          <span class="sb-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M12 3v18"/><path d="M3 12h18"/></svg></span>
          <span class="sb-label">流程与引擎</span>
          <span class="sb-right"><span id="sbEngineBadge" class="sb-badge">5/5</span></span>
        </button>
        <button class="sb-item" data-view="dnd" onclick="setView('dnd')" title="专注免打扰结界">
          <span class="sb-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg></span>
          <span class="sb-label">专注结界</span>
          <span class="sb-right"><span id="sbDndDot" class="dot dot-ok"></span></span>
        </button>
        <button class="sb-item" data-view="manual" onclick="setView('manual')" title="使用说明书与功能速查">
          <span class="sb-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg></span>
          <span class="sb-label">使用说明书</span>
          <span class="sb-right"><span class="sb-badge">速查</span></span>
        </button>
      </div>
    </div>

    <!-- Section 2: 总控神谕 (Master Control Jumps) -->
    <div class="sb-section" id="secCtrl">
      <button class="sb-section-btn" onclick="toggleSection('secCtrl')">
        <span>双端总控</span>
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="6 9 12 15 18 9"/></svg>
      </button>
      <div class="sb-tree">
        <button class="sb-item" id="sbJumpGemMaster" onclick="jumpMaster('antigravity')" title="打开 Gemini 总控">
          <span class="sb-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#2DD4BF" stroke-width="1.8"><polygon points="12 2 15 9 22 12 15 15 12 22 9 15 2 12 9 9 12 2"/></svg></span>
          <span class="sb-label">Gemini 总控</span>
          <span class="sb-right"><span class="sb-badge">↗</span></span>
        </button>
        <button class="sb-item" id="sbJumpGptMaster" onclick="jumpMaster('codex')" title="打开 GPT 总控">
          <span class="sb-ico"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="#F2CE6C" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M8 12h8M12 8v8"/></svg></span>
          <span class="sb-label">GPT 总控</span>
          <span class="sb-right"><span class="sb-badge">↗</span></span>
        </button>
      </div>
    </div>

    <div class="sb-foot">
      <div class="sync-row">
        <span style="display:inline-flex;align-items:center;gap:6px;"><span class="dot dot-ok"></span>全视之眼 · 合作专监</span>
        <span id="clockText" class="mono">--:--:--</span>
      </div>
      <button class="btn gold" style="width:100%" onclick="openCreateModal()">
        <span>✦</span><span class="sb-foot-btn-txt">新建 Anubis v3.0 项目</span>
      </button>
    </div>
  </aside>

  <!-- RIGHT WORKSPACE -->
  <div class="workspace">
    <header class="topbar">
      <div class="breadcrumb">
        <span class="crumb-root">全视之眼 · THE ALL-SEEING EYE</span>
        <span class="crumb-sep">◈</span>
        <span id="crumbCurrent" class="crumb-cur">神殿总览</span>
      </div>
      <div class="topbar-actions">
        <button class="btn nile" onclick="setView('manual')">📖 说明书</button>
        <button class="btn" onclick="openMasterHandoffModal()">⚡ 向 GPT 总控派发</button>
        <button class="btn" onclick="launchBoth()">启动双端</button>
        <button class="btn" onclick="refreshAll(true)">刷新额度</button>
        <button class="btn gold" onclick="openCreateModal()">+ 新建 v3.0 项目</button>
      </div>
    </header>

    <main class="canvas-scroll">
      <div class="canvas-inner">

        <!-- ==================== VIEW 1: 神殿总览 (COLLAB-ONLY OVERVIEW) ==================== -->
        <section id="view-overview" class="view-pane">
          <div class="page-head">
            <div>
              <h1 class="page-title">全视之眼 · 合作项目神殿总览</h1>
              <p class="page-sub">仅监看 Gemini × Codex 双端合作项目与 PaperSpine-Plus 11 阶段流转（非合作单端对话已静默屏蔽）</p>
            </div>
            <div style="display:flex;gap:8px;align-items:center;">
              <span id="ovFilterPill" class="soft-pill ok">◈ 合作专监模式</span>
              <span id="ovLivePill" class="soft-pill live">已同步</span>
            </div>
          </div>

          <!-- Band 1: 3-Column Nested Telemetry Bento -->
          <div class="bento-3">
            <!-- Telemetry 1: Antigravity / Gemini (Collab Scope) -->
            <div class="well">
              <div class="inner-card inner-card-sacred tele-card">
                <div class="tele-top">
                  <div class="tele-brand">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none"><path d="M12 2L14.8 9.2L22 12L14.8 14.8L12 22L9.2 14.8L2 12L9.2 9.2L12 2Z" fill="#2DD4BF"/></svg>
                    <span class="tele-name">Antigravity · Gemini 合作端</span>
                  </div>
                  <span id="agyRunPill" class="soft-pill">检测中</span>
                </div>
                <div class="kpi-row">
                  <div id="agyQuotaNum" class="kpi-num">--<span class="kpi-unit">%</span></div>
                  <div class="kpi-meta">
                    <strong id="agyQuotaPlan">Gemini Pro / Flash</strong>
                    <span id="agyQuotaReset">等待同步</span>
                  </div>
                </div>
                <div id="agyDotMatrix" class="dot-matrix"></div>
                <div class="tele-foot">
                  <div class="stat-strip">
                    <span class="st-pair">待输入 <span id="agyWaitCnt" class="st-v">0</span></span>
                    <span class="st-pair">运行 <span id="agyRunCnt" class="st-v">0</span></span>
                    <span class="st-pair">待看 <span id="agyUnreadCnt" class="st-v">0</span></span>
                  </div>
                  <div style="display:flex;gap:6px;">
                    <button class="btn xs" onclick="launchOne('antigravity')">启动</button>
                    <button class="btn xs" onclick="openCalModal()">校准</button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Telemetry 2: ChatGPT / Codex (Collab Scope) -->
            <div class="well">
              <div class="inner-card inner-card-sacred tele-card">
                <div class="tele-top">
                  <div class="tele-brand">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#F2CE6C" stroke-width="1.8"><circle cx="12" cy="12" r="9"/><path d="M12 7v10M7 12h10"/></svg>
                    <span class="tele-name">ChatGPT · Codex 合作端</span>
                  </div>
                  <span id="cxRunPill" class="soft-pill">检测中</span>
                </div>
                <div class="kpi-row">
                  <div id="cxQuotaNum" class="kpi-num">--<span class="kpi-unit">%</span></div>
                  <div class="kpi-meta">
                    <strong id="cxQuotaPlan">Codex 5h · 周额度</strong>
                    <span id="cxQuotaReset">等待同步</span>
                  </div>
                </div>
                <div id="cxDotMatrix" class="dot-matrix"></div>
                <div class="tele-foot">
                  <div class="stat-strip">
                    <span class="st-pair">待输入 <span id="cxWaitCnt" class="st-v">0</span></span>
                    <span class="st-pair">运行 <span id="cxRunCnt" class="st-v">0</span></span>
                    <span class="st-pair">待看 <span id="cxUnreadCnt" class="st-v">0</span></span>
                  </div>
                  <div style="display:flex;gap:6px;">
                    <button class="btn xs" onclick="launchOne('codex')">启动</button>
                    <button class="btn xs" onclick="refreshAll(true)">刷新</button>
                  </div>
                </div>
              </div>
            </div>

            <!-- Telemetry 3: Focus / Game DND Shield -->
            <div class="well">
              <div class="inner-card tele-card">
                <div class="tele-top">
                  <div class="tele-brand">
                    <span id="dndDotMain" class="dot dot-ok"></span>
                    <span class="tele-name">专注免打扰结界</span>
                  </div>
                  <label class="toggle" title="启用/暂停合作项目桌面通知">
                    <input type="checkbox" id="notifToggle" checked onchange="toggleNotifications(this.checked)" />
                    <span class="toggle-track"></span>
                  </label>
                </div>
                <div style="display:flex;flex-direction:column;gap:4px;">
                  <div id="dndStatusTitle" style="font-size:16px;font-weight:600;color:var(--gold-bright);">检测桌面状态中...</div>
                  <div id="dndStatusReason" style="font-size:12px;color:var(--ink-3);">全屏游戏时自动静默，仅在合作项目到达交接或待答复时提醒</div>
                </div>
                <div style="display:flex;gap:14px;padding:6px 0 2px;font-size:12px;color:var(--ink-3);">
                  <span>前台：<strong id="dndFgProc" class="mono" style="color:var(--ink-2)">--</strong></span>
                  <span>积压：<strong id="dndPendingCnt" class="mono" style="color:var(--gold)">0</strong></span>
                </div>
                <div class="tele-foot">
                  <span id="dndSoundState" style="font-size:12px;color:var(--ink-3);">合作专监提示音</span>
                  <div style="display:flex;gap:6px;">
                    <button class="btn xs" onclick="sendTestNotify()">测试弹窗</button>
                    <button class="btn xs" onclick="setView('dnd')">详情</button>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- Band 2: Anubis v3.0 PaperSpine-Plus Engine Ribbon -->
          <div class="engine-ribbon">
            <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
              <span class="soft-pill v3">ANUBIS v3.0</span>
              <span style="font-size:12px;font-weight:600;color:var(--gold-bright);">PaperSpine-Plus 支撑引擎</span>
              <div id="ovEngineChips" class="engine-chips"></div>
            </div>
            <button class="btn xs" onclick="setView('engines')">查看 11 阶段蓝图 →</button>
          </div>

          <div class="temple-rule">◈ 荷鲁斯之眼 · 合作项目实时监控 ◈</div>

          <!-- Band 3: Active Collaborative Projects Hero Well -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="dot dot-live"></span>
                <span class="well-title">进行中的双端合作项目</span>
                <span id="ovP0Meta" class="well-meta">0 个进行中</span>
              </div>
              <div style="display:flex;gap:8px;align-items:center;">
                <button class="btn xs" onclick="setView('collab')">总控中枢与维护中项目 →</button>
              </div>
            </div>
            <div id="ovActiveProjectsCard" class="inner-card inner-card-sacred"></div>
          </div>

          <!-- Optional: Auto-matched / Pinned Collaborative Pairs (Only shown when present) -->
          <div id="ovPairsWrap" class="well hidden">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="dot dot-ok"></span>
                <span class="well-title">同名目录 / 置顶双端协作对</span>
                <span id="ovPairsMeta" class="well-meta">0 组</span>
              </div>
            </div>
            <div id="ovPairsCard" class="inner-card"></div>
          </div>
        </section>

        <!-- ==================== VIEW 2: 合作项目与总控中枢 ==================== -->
        <section id="view-collab" class="view-pane hidden">
          <div class="page-head">
            <div>
              <h1 class="page-title">合作项目与双端总控中枢</h1>
              <p class="page-sub">Anubis v3.0 11 阶段 & GC-ARIS v2.0 正式合作项目 · 含防御消解校验与一键交接</p>
            </div>
            <div style="display:flex;gap:8px;">
              <button class="btn" onclick="openMasterHandoffModal()">⚡ 向 GPT 总控派发</button>
              <button class="btn gold" onclick="openCreateModal()">+ 新建 v3.0 项目</button>
            </div>
          </div>

          <!-- Master Control Hub -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="dot dot-live"></span>
                <span class="well-title">Anubis 双端总控中枢 (Master Control)</span>
                <span class="well-meta">最高优先级常驻协调通道</span>
              </div>
            </div>
            <div id="masterHubCard" class="inner-card inner-card-sacred"></div>
          </div>

          <!-- Formal Collaborative Projects (Active + Maintenance) -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="well-title">正式合作项目列表</span>
                <span id="collabMeta" class="well-meta">0 个项目</span>
              </div>
            </div>
            <div id="collabAllProjectsCard" class="inner-card"></div>
          </div>

          <!-- Matched / Pinned Collaborative Pairs -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="well-title">同名共享目录 / 手动置顶协作对</span>
                <span id="collabPairsMeta" class="well-meta">0 组</span>
              </div>
            </div>
            <div id="collabPairsCard" class="inner-card"></div>
          </div>
        </section>

        <!-- ==================== VIEW 3: ANUBIS v3.0 流程与引擎 ==================== -->
        <section id="view-engines" class="view-pane hidden">
          <div class="page-head">
            <div>
              <h1 class="page-title">Anubis v3.0 · 11 阶段双引擎流程与支撑矩阵</h1>
              <p class="page-sub">保留 Gemini × Codex 原生并行合作骨架，深度集成 PaperSpine-Plus（Followwriting + D1-D6 去防御化 + 经典科研图表 + 技术路线图）</p>
            </div>
            <button class="btn gold" onclick="openCreateModal()">✦ 启动新 11 阶段论文项目</button>
          </div>

          <!-- 5 Embedded PaperSpine-Plus Engines Health -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="dot dot-ok"></span>
                <span class="well-title">PaperSpine-Plus 内嵌引擎就绪状态</span>
                <span id="engHealthMeta" class="well-meta">检测中...</span>
              </div>
            </div>
            <div id="engHealthCard" class="inner-card inner-card-sacred" style="padding:14px;"></div>
          </div>

          <!-- 11-Stage Architecture Blueprint -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="dot dot-live"></span>
                <span class="well-title">Anubis v3.0 十一阶段协同蓝图（★ 为新增 PaperSpine-Plus 强化环节）</span>
              </div>
            </div>
            <div class="inner-card" style="padding:14px;">
              <div class="blueprint-grid">
                <div class="bp-card"><div class="bp-idx">STAGE 01 · GEMINI</div><div class="bp-title">01 方案设计 (Proposal)</div><div class="bp-desc">确立研究命题、假设与边界，输出方案书与目标蓝图。</div></div>
                <div class="bp-card"><div class="bp-idx">STAGE 01b · GEMINI</div><div class="bp-title">01b 期刊锚定 (Journal Anchor)</div><div class="bp-desc">确定目标期刊/会议及 Followwriting 标杆范文结构规范卡。</div></div>
                <div class="bp-card"><div class="bp-idx">STAGE 02 · DUAL PARALLEL</div><div class="bp-title">02 双源并行数据 (Dual Data)</div><div class="bp-desc">Gemini 与 Codex 并行采集、交叉互评（Peer Review）与合并归档。</div></div>
                <div class="bp-card"><div class="bp-idx">STAGE 03 · GEMINI</div><div class="bp-title">03 范文引导初稿 (Followwriting)</div><div class="bp-desc">按期刊标杆骨架撰写章节初稿，锁定论点与证据对应关系。</div></div>
                <div class="bp-card"><div class="bp-idx">STAGE 04 · CODEX</div><div class="bp-title">04 实验执行与验算 (Experiments)</div><div class="bp-desc">Codex 自动化脚本执行实验、统计检验、消融与完整日志落盘。</div></div>
                <div class="bp-card v3-star"><div class="bp-idx">★ STAGE 04b · GEMINI · v3 NEW</div><div class="bp-title">04b 经典图表与路线图精绘</div><div class="bp-desc">复刻 2015–2022 顶刊经典审美（杜绝 AI 信息图），同步输出三线表与技术路线图（PNG/PDF/PPTX）。</div></div>
                <div class="bp-card"><div class="bp-idx">STAGE 05 · GEMINI</div><div class="bp-title">05 结论与全篇整合 (Conclusion)</div><div class="bp-desc">整合真实实验数据与经典图表，形成证据闭环与结构化讨论。</div></div>
                <div class="bp-card v3-star"><div class="bp-idx">★ STAGE 05b · GEMINI · v3 NEW</div><div class="bp-title">05b 防御性消解与语调校准</div><div class="bp-desc">执行双语 D1–D6 去防御化改写，内置硬不变量校验：0 篡改数字、0 虚构引用、超链接与格式无损。</div></div>
                <div class="bp-card"><div class="bp-idx">STAGE 06a · CODEX</div><div class="bp-title">06a 严谨性对抗初审 (First Review)</div><div class="bp-desc">Codex 独立只读审计：逐条核查 Evidence-to-Claim、统计口径与防御残留。</div></div>
                <div class="bp-card"><div class="bp-idx">STAGE 06b · DUAL PARALLEL</div><div class="bp-title">06b 双编辑并行二审与共识</div><div class="bp-desc">Gemini 与 Codex 扮演双编辑独立评审，合并冲突并输出共识优先级矩阵。</div></div>
                <div class="bp-card v3-star"><div class="bp-idx">★ STAGE 07 · GEMINI · v3 NEW</div><div class="bp-title">07 多格式出版交付 (Delivery)</div><div class="bp-desc">一键打包最终投稿级 DOCX / PDF / LaTeX、全套高 DPI 图表及修改对照清单。</div></div>
                <div class="bp-card"><div class="bp-idx">POST · DUAL</div><div class="bp-title">后续维护与返修迭代</div><div class="bp-desc">全流程完成后转入维护态，支持按任意阶段一键加跑新轮次（Repeat Round）。</div></div>
              </div>
            </div>
          </div>
        </section>

        <!-- ==================== VIEW 4: 专注免打扰结界 ==================== -->
        <section id="view-dnd" class="view-pane hidden">
          <div class="page-head">
            <div>
              <h1 class="page-title">专注免打扰结界</h1>
              <p class="page-sub">全视之眼仅推送双端合作项目事件 · 前台全屏游戏自动静默，退出后自动汇总补发</p>
            </div>
            <button class="btn gold" onclick="sendTestNotify()">发送合作通知测试</button>
          </div>

          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="well-title">前台游戏侦测遥测</span>
              </div>
            </div>
            <div id="dndDetailCard" class="inner-card" style="padding:18px;display:flex;flex-direction:column;gap:10px;"></div>
          </div>

          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="well-title">最近合作项目通知记录</span>
                <span id="dndHistMeta" class="well-meta">0 条</span>
              </div>
            </div>
            <div id="dndHistoryCard" class="inner-card"></div>
          </div>
        </section>

        <!-- ==================== VIEW 5: 使用说明书 (IN-APP CONCISE MANUAL) ==================== -->
        <section id="view-manual" class="view-pane hidden">
          <div class="page-head">
            <div>
              <h1 class="page-title">全视之眼 · 简明使用说明书</h1>
              <p class="page-sub">3 分钟看懂 Anubis v3.0 双引擎协作系统、监控信号、核心按钮与常用指令</p>
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap;">
              <button class="btn" onclick="openLocalReadme()">打开完整 README 文档 ↗</button>
              <button class="btn gold" onclick="setView('overview')">返回神殿总览</button>
            </div>
          </div>

          <!-- Section 1: 3-Card Core Positioning -->
          <div class="manual-grid">
            <div class="manual-card featured">
              <div class="manual-kicker">01 · PURE COLLABORATION</div>
              <div class="manual-h">只看双端合作，零单端干扰</div>
              <p class="manual-p">全视之眼自动过滤无关的个人单端闲聊，只聚焦 <strong>Gemini（Antigravity）× GPT（Codex）</strong> 的正式合作论文项目与双端总控，所有额度、进度与桌面弹窗都只为合作项目服务。</p>
            </div>
            <div class="manual-card featured">
              <div class="manual-kicker">02 · ANUBIS v3.0 WORKFLOW</div>
              <div class="manual-h">11 阶段科研出版全链路</div>
              <p class="manual-p">在原双端并行骨架上深度嵌入 <strong>PaperSpine-Plus</strong>：新增 <code>04b 经典图表与路线图</code>、<code>05b 防御性消解</code>（零篡改数字校验）和 <code>07 多格式出版交付</code> 三大核心强化环节。</p>
            </div>
            <div class="manual-card featured">
              <div class="manual-kicker">03 · FOCUS DND SHIELD</div>
              <div class="manual-h">全屏游戏自动免打扰</div>
              <p class="manual-p">内置 Windows 前台全屏游戏识别结界：游玩时自动静默积压提醒，退出游戏后自动汇总补发；平时仅在合作项目<strong>等待输入</strong>或<strong>到达交接节点</strong>时轻量提示。</p>
            </div>
          </div>

          <!-- Section 2: Status Lights & Key Buttons -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="dot dot-live"></span>
                <span class="well-title">一、看懂指示灯与常用按钮</span>
              </div>
            </div>
            <div class="inner-card" style="padding:14px;display:flex;flex-direction:column;gap:12px;">
              <div style="display:flex;flex-wrap:wrap;gap:10px;">
                <span class="soft-pill input"><span class="dot dot-input"></span>荧光青呼吸：等待你输入/确认（最高优先）</span>
                <span class="soft-pill live"><span class="dot dot-live"></span>圣金呼吸：AI 正在推理或双端交接中</span>
                <span class="soft-pill amber"><span class="dot dot-amber"></span>琥珀提示：阶段已完成，等你查看产物</span>
                <span class="soft-pill ok"><span class="dot dot-ok"></span>尼罗青常亮：已完成 / 硬不变量 PASS 通过</span>
              </div>
              <div class="manual-grid">
                <div class="manual-card">
                  <div class="manual-h">⚡ 推送至 Codex / 向 GPT 总控派发</div>
                  <p class="manual-p">将当前阶段上下文与契约一键交给本地 Codex 沙箱执行（数据采集、实验跑数或只读对抗评审），结果自动写回共享目录。</p>
                </div>
                <div class="manual-card">
                  <div class="manual-h">✦ 防御消解校验（05b 专属）</div>
                  <p class="manual-p">自动扫描并比对手稿中的 D1–D6 过度防御句式，硬核校验<strong>零篡改数字、零虚构引用、超链接完整</strong>，输出 <code>dissolution_report.md</code>。</p>
                </div>
                <div class="manual-card">
                  <div class="manual-h">↻ 加跑一轮 / 跳转双端</div>
                  <p class="manual-p">任意阶段可增量加跑新一轮（旧轮次自动归档不覆盖）；点击卡片上的 <code>Gemini ↗</code> / <code>GPT ↗</code> / <code>共享目录</code> 一键直达。</p>
                </div>
              </div>
            </div>
          </div>

          <!-- Section 3: 11-Stage Table + Conversation Numbering -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="dot dot-ok"></span>
                <span class="well-title">二、Anubis v3.0 十一阶段分工速查（★ 为新增环节）</span>
              </div>
            </div>
            <div class="inner-card">
              <table class="manual-table">
                <thead>
                  <tr><th style="width:130px;">阶段编号</th><th style="width:110px;">主导引擎</th><th>核心产出与质量门禁</th></tr>
                </thead>
                <tbody>
                  <tr><td class="mono">01 / 01b</td><td>Gemini</td><td>方案设计 + 目标期刊与 Followwriting 标杆范文结构锚定卡（MD + XLSX）。</td></tr>
                  <tr><td class="mono">02_data</td><td>Gemini ∥ Codex</td><td><strong>双端同题并行</strong>数据采集、交叉互评（Peer Review）与合并归档，支持多轮加跑。</td></tr>
                  <tr><td class="mono">03_draft</td><td>Gemini</td><td>按标杆骨架撰写初稿并埋设 <code>EXP_ANCHOR</code> 实验数据锚点。</td></tr>
                  <tr><td class="mono">04_experiments</td><td>Codex</td><td>沙箱执行实验代码、统计验算与消融测试，落盘 <code>metrics.json</code> 与完整日志。</td></tr>
                  <tr><td class="mono" style="color:var(--gold-bright);">★ 04b_visuals</td><td>Gemini (v3)</td><td>2015–2022 顶刊经典审美图表、国标/Booktabs 三线表与可编辑技术路线图（杜绝 AI 信息图感）。</td></tr>
                  <tr><td class="mono">05_conclusion</td><td>Gemini</td><td>回填真实实验数值与图表，形成证据台账（<code>claims_ledger.jsonl</code>）与完整手稿。</td></tr>
                  <tr><td class="mono" style="color:var(--gold-bright);">★ 05b_dissolution</td><td>Gemini + 门控</td><td>双语 D1–D6 去防御化与期刊语调校准，强制通过零篡改数值硬不变量检测。</td></tr>
                  <tr><td class="mono">06a / 06b</td><td>Codex → 双端</td><td>06a Codex 独立只读严谨性初审 → 06b 双编辑并行二审与录用共识优先级矩阵。</td></tr>
                  <tr><td class="mono" style="color:var(--gold-bright);">★ 07_delivery</td><td>Gemini (v3)</td><td>打包投稿级 DOCX / LaTeX / PDF、高 DPI 图表集与修改对照清单，之后转入后续维护态。</td></tr>
                </tbody>
              </table>
            </div>
          </div>

          <!-- Section 4: Conversation Numbering & Quick CLI Commands -->
          <div class="well">
            <div class="well-header">
              <div class="well-title-wrap">
                <span class="well-title">三、双端对话编号约定 & 一键复制常用命令</span>
              </div>
            </div>
            <div class="inner-card" style="padding:14px;display:flex;flex-direction:column;gap:10px;">
              <div style="display:flex;flex-wrap:wrap;gap:8px;">
                <span class="v2-chip active">00-xx：系统总控与架构基建</span>
                <span class="v2-chip ok">S01–S04：科研技能工坊（图表 / 路线图 / 降AI / PPT）</span>
                <span class="v2-chip">P001 / P002…：双端正式合作论文（Gemini 与 GPT 同编号一一对应）</span>
              </div>
              <div class="cmd-row">
                <div><div class="cmd-code">python anubis.py doctor</div><div style="font-size:11px;color:var(--ink-3);">检查 Codex 登录态与 PaperSpine-Plus 五大引擎是否全部就绪</div></div>
                <button class="btn xs" onclick="copyText('python anubis.py doctor')">复制命令</button>
              </div>
              <div class="cmd-row">
                <div><div class="cmd-code">python anubis.py init my-paper --title "论文标题" --mode gate</div><div style="font-size:11px;color:var(--ink-3);">新建 Anubis v3.0 十一阶段双端合作项目</div></div>
                <button class="btn xs" onclick="copyText('python anubis.py init my-paper --title &quot;论文标题&quot; --mode gate')">复制命令</button>
              </div>
              <div class="cmd-row">
                <div><div class="cmd-code">python anubis.py dissolve my-paper --venue general</div><div style="font-size:11px;color:var(--ink-3);">执行 05b 防御性消解扫描 / 对比硬不变量校验</div></div>
                <button class="btn xs" onclick="copyText('python anubis.py dissolve my-paper --venue general')">复制命令</button>
              </div>
              <div class="cmd-row">
                <div><div class="cmd-code">python anubis.py audit my-paper</div><div style="font-size:11px;color:var(--ink-3);">执行静态程序化审计（锚点、指标、视觉清单与零篡改校验）</div></div>
                <button class="btn xs" onclick="copyText('python anubis.py audit my-paper')">复制命令</button>
              </div>
            </div>
          </div>
        </section>

      </div>
    </main>
  </div>
</div>

<!-- MODAL 1: 新建合作项目 (Default: Anubis v3.0 11-Stage) -->
<div id="createModal" class="modal-bg hidden" onclick="if(event.target===this) closeCreateModal()">
  <div class="modal">
    <h3>✦ 新建双端合作项目</h3>
    <p>自动创建共享项目目录、11 阶段 Anubis v3.0 流水线状态与 PaperSpine-Plus 产物目录，立即纳入全视之眼监控。</p>
    <div class="field">
      <label>论文 / 项目标题</label>
      <input id="pTitle" class="input" placeholder="例如：海洋多源遥感融合与可信智能决策研究" />
    </div>
    <div class="field">
      <label>目录标识（Slug，留空自动生成）</label>
      <input id="pSlug" class="input" placeholder="例如：marine-fusion-2027" />
    </div>
    <div class="field">
      <label>流程架构版本</label>
      <select id="pVersion" class="select">
        <option value="3.0" selected>Anubis v3.0 · 11 阶段完全体（推荐：含经典图表 + 防御消解 + 出版交付）</option>
        <option value="2.0">GC-ARIS v2.0 · 8 阶段标准版（兼容旧版双端流程）</option>
      </select>
    </div>
    <div class="field">
      <label>协作模式</label>
      <select id="pMode" class="select">
        <option value="gate">门控模式（gate · 关键节点确认）</option>
        <option value="auto">闭环自动推进（auto）</option>
      </select>
    </div>
    <div class="field">
      <label>研究主题与约束</label>
      <input id="pTopic" class="input" placeholder="一句话说明目标期刊、研究问题或约束..." />
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeCreateModal()">取消</button>
      <button class="btn gold" onclick="submitCreateProject()">创建并纳入监控</button>
    </div>
  </div>
</div>

<!-- MODAL 2: 加跑一轮 (Supports Anubis v3.0 11 Stages) -->
<div id="repeatRoundModal" class="modal-bg hidden" onclick="if(event.target===this) closeRepeatRoundModal()">
  <div class="modal">
    <h3>↻ 指定阶段加跑新一轮</h3>
    <p id="repeatRoundDesc">选择要增量迭代的阶段（旧轮次完整归档保留）。</p>
    <input type="hidden" id="rrSlug" />
    <div class="field">
      <label>目标阶段</label>
      <select id="rrStage" class="select">
        <option value="02_data">02 双源并行数据收集（加跑新一轮 round_N）</option>
        <option value="01_proposal">01 方案设计（Proposal）</option>
        <option value="01b_journal_anchor">01b 目标期刊与标杆锚定</option>
        <option value="03_draft">03 范文引导初稿（Followwriting）</option>
        <option value="04_experiments">04 实验执行与验算（Codex）</option>
        <option value="04b_visuals">★ 04b 经典图表与技术路线图精绘（v3.0）</option>
        <option value="05_conclusion">05 结论整合（Conclusion）</option>
        <option value="05b_dissolution">★ 05b 防御性消解与语调校准（v3.0）</option>
        <option value="06a_first_review">06a 严谨性对抗初审（Codex）</option>
        <option value="06b_second_review">06b 双编辑并行二审与共识</option>
        <option value="07_delivery">★ 07 多格式出版交付打包（v3.0）</option>
      </select>
    </div>
    <div class="field">
      <label>本轮迭代说明 / 目标补充（可选）</label>
      <input id="rrExtra" class="input" placeholder="例如：补充交叉验证实验 / 按 JACC 风格重绘 Fig.3 与消解 D2-D4 防御句" />
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeRepeatRoundModal()">取消</button>
      <button class="btn gold" onclick="submitRepeatRound()">确认加跑并派发</button>
    </div>
  </div>
</div>

<!-- MODAL 3: 向 GPT 总控派发指令 -->
<div id="masterHandoffModal" class="modal-bg hidden" onclick="if(event.target===this) closeMasterHandoffModal()">
  <div class="modal">
    <h3>⚡ 向 Anubis GPT 总控派发指令</h3>
    <p>通过本地 Codex 持久化总控会话下发任务，结果实时回传至双端合作上下文。</p>
    <div class="field">
      <label>派发指令内容</label>
      <textarea id="mhInstruction" class="input" rows="4" style="resize:vertical;" placeholder="例如：对当前 v3.0 合作项目执行 06a 严谨性对抗初审并核查 05b 防御消解不变量报告..."></textarea>
    </div>
    <div class="field">
      <label>执行沙箱权限</label>
      <select id="mhSandbox" class="select">
        <option value="workspace-write">工作区可写（workspace-write · 推荐）</option>
        <option value="read-only">仅只读审计（read-only）</option>
      </select>
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeMasterHandoffModal()">取消</button>
      <button class="btn gold" onclick="submitMasterHandoff()">立即派发</button>
    </div>
  </div>
</div>

<!-- MODAL 4: 校准 Antigravity 额度 -->
<div id="calModal" class="modal-bg hidden" onclick="if(event.target===this) closeCalModal()">
  <div class="modal">
    <h3>校准 Antigravity / Gemini 额度</h3>
    <p>同步你在 Antigravity 客户端看到的剩余额度百分比与重置时间。</p>
    <div class="field">
      <label>当前剩余额度百分比（0–100）</label>
      <input id="calPct" class="input" type="number" min="0" max="100" step="1" placeholder="例如：85" />
    </div>
    <div class="field">
      <label>重置时间（可选）</label>
      <input id="calReset" class="input" placeholder="例如：明天 14:30 或 3h 20m" />
    </div>
    <div class="field">
      <label>套餐 / 模型组（可选）</label>
      <input id="calPlan" class="input" placeholder="例如：Google AI Ultra · Gemini Pro" />
    </div>
    <div class="modal-foot">
      <button class="btn" onclick="closeCalModal()">取消</button>
      <button class="btn gold" onclick="submitCalibrate()">保存校准</button>
    </div>
  </div>
</div>

<div id="toast" class="toast"></div>

<script>
const STATE = {
  data: null,
  view: 'overview',
  collapsed: false,
  masterAgyId: null,
  masterCodexId: null,
};

const VIEW_TITLES = {
  overview: '神殿总览',
  collab: '合作项目',
  engines: '流程与引擎',
  dnd: '专注结界',
  manual: '使用说明书',
};

const V3_SPECIAL_STAGES = new Set(['04b_visuals', '05b_dissolution', '07_delivery']);

function esc(s) {
  return String(s ?? '').replace(/[&<>"']/g, m => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[m]));
}

function showToast(msg) {
  const el = document.getElementById('toast');
  el.textContent = msg;
  el.classList.add('show');
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove('show'), 2800);
}

async function apiPost(url, body) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body || {}),
  });
  return r.json();
}

function toggleSidebar() {
  STATE.collapsed = !STATE.collapsed;
  document.getElementById('appShell').classList.toggle('collapsed', STATE.collapsed);
}

function toggleSection(id) {
  document.getElementById(id).classList.toggle('closed');
}

function setView(v) {
  if (!VIEW_TITLES[v]) v = 'overview';
  STATE.view = v;
  document.querySelectorAll('.view-pane').forEach(p => p.classList.add('hidden'));
  const target = document.getElementById('view-' + v);
  if (target) target.classList.remove('hidden');
  document.querySelectorAll('.sb-item[data-view]').forEach(b => {
    b.classList.toggle('active', b.dataset.view === v);
  });
  document.getElementById('crumbCurrent').textContent = VIEW_TITLES[v];
}

function renderDotMatrix(elId, pct, palette) {
  const host = document.getElementById(elId);
  if (!host) return;
  const cols = 24;
  const rows = 3;
  const val = (typeof pct === 'number' && !isNaN(pct)) ? Math.max(0, Math.min(100, pct)) : 0;
  const litCols = Math.round((val / 100) * cols);
  let html = '';
  for (let c = 0; c < cols; c++) {
    html += '<div class="dm-col">';
    const isLit = c < litCols;
    let cls = '';
    if (isLit) {
      if (val <= 15) cls = 'on-low';
      else if (val <= 35) cls = 'on-warn';
      else if (palette === 'nile') cls = (c >= litCols - 3) ? 'on-nile-hi' : 'on-nile';
      else cls = (c >= litCols - 3) ? 'on-gold-hi' : 'on-gold';
    }
    for (let r = 0; r < rows; r++) {
      html += `<span class="dm-dot ${cls}"></span>`;
    }
    html += '</div>';
  }
  host.innerHTML = html;
}

function setCountEl(id, val, colorCls) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = String(val || 0);
  el.className = 'st-v' + ((val || 0) > 0 && colorCls ? (' ' + colorCls) : '');
}

function renderTelemetry(d) {
  const rt = d.runtime || {};
  const q = d.quotas || {};
  const h = d.harnesses || {};
  const agyH = h.antigravity || {};
  const cxH = h.codex || {};

  // Antigravity
  const agyUp = !!(rt.antigravity && rt.antigravity.running);
  const agyPill = document.getElementById('agyRunPill');
  agyPill.textContent = agyUp ? '运行中' : '未启动';
  agyPill.className = 'soft-pill ' + (agyUp ? 'ok' : '');

  const aq = q.antigravity || {};
  const aPct = typeof aq.remaining_percent === 'number' ? Math.round(aq.remaining_percent) : null;
  document.getElementById('agyQuotaNum').innerHTML = aPct !== null
    ? `${aPct}<span class="kpi-unit">%</span>`
    : `--<span class="kpi-unit">%</span>`;
  document.getElementById('agyQuotaPlan').textContent = aq.plan || aq.model_group || 'Gemini Pro / Flash';
  document.getElementById('agyQuotaReset').textContent = aq.resets_at_local || aq.status_text || '待校准';
  renderDotMatrix('agyDotMatrix', aPct, 'nile');
  setCountEl('agyWaitCnt', agyH.waiting_count, 'input');
  setCountEl('agyRunCnt', agyH.active_count, 'live');
  setCountEl('agyUnreadCnt', agyH.unviewed_completed_count, 'amber');

  // Codex / ChatGPT
  const cxUp = !!(rt.codex && rt.codex.running);
  const cxPill = document.getElementById('cxRunPill');
  cxPill.textContent = cxUp ? '运行中' : '未启动';
  cxPill.className = 'soft-pill ' + (cxUp ? 'ok' : '');

  const cq = q.codex || {};
  const cPct = typeof cq.remaining_percent === 'number' ? Math.round(cq.remaining_percent) : null;
  document.getElementById('cxQuotaNum').innerHTML = cPct !== null
    ? `${cPct}<span class="kpi-unit">%</span>`
    : `--<span class="kpi-unit">%</span>`;
  document.getElementById('cxQuotaPlan').textContent = cq.plan || 'Codex 5h · 周额度';
  document.getElementById('cxQuotaReset').textContent = cq.resets_at_local || cq.status_text || '同步中';
  renderDotMatrix('cxDotMatrix', cPct, 'gold');
  setCountEl('cxWaitCnt', cxH.waiting_count, 'input');
  setCountEl('cxRunCnt', cxH.active_count, 'live');
  setCountEl('cxUnreadCnt', cxH.unviewed_completed_count, 'amber');

  // DND / Focus Shield
  const notif = d.notifications || {};
  const gs = notif.game_state || {};
  const toggle = document.getElementById('notifToggle');
  if (toggle) toggle.checked = notif.enabled !== false;
  const gaming = !!gs.is_gaming;
  document.getElementById('dndDotMain').className = 'dot ' + (gaming ? 'dot-amber' : 'dot-ok');
  document.getElementById('sbDndDot').className = 'dot ' + (gaming ? 'dot-amber' : 'dot-ok');
  document.getElementById('dndStatusTitle').textContent = gaming ? '免打扰结界已触发（游戏中）' : '神殿通明 · 可接收合作提醒';
  document.getElementById('dndStatusReason').textContent = gs.reason || '正常监控双端合作项目状态变化';
  document.getElementById('dndFgProc').textContent = gs.foreground_process || '桌面';
  document.getElementById('dndPendingCnt').textContent = String(notif.pending_count || 0);
  document.getElementById('dndSoundState').textContent = notif.enabled === false ? '通知已暂停' : (notif.sound ? '提示音已开启' : '静音弹窗');

  // Solo-filtered badge
  const filtered = Number(d.solo_filtered_count || 0);
  document.getElementById('sbSoloFiltered').textContent = filtered > 0 ? `已屏蔽 ${filtered} 单端` : '纯净合作态';
  document.getElementById('ovFilterPill').textContent = filtered > 0
    ? `◈ 合作专监（已屏蔽 ${filtered} 个单端对话）`
    : '◈ 合作专监模式';

  // Sidebar total waiting badge (collab only)
  const totalWait = (agyH.waiting_count || 0) + (cxH.waiting_count || 0);
  const wBadge = document.getElementById('sbAllWait');
  wBadge.textContent = String(totalWait);
  wBadge.classList.toggle('hidden', totalWait <= 0);
}

function renderPaperSpineEngines(d) {
  const ps = d.paperspine_plus || {};
  const eng = ps.engines || {};
  const labels = {
    paperspine_followwriting: 'Followwriting 范文引导',
    defensive_dissolution: 'D1–D6 去防御消解',
    academic_figure_table_v2: '2015–2022 经典图表',
    tech_roadmap_studio: '技术路线图引擎',
    delivery_guards: '多格式出版守卫',
  };
  const entries = Object.keys(labels).map(k => {
    const m = eng[k] || {};
    return {
      key: k,
      label: labels[k],
      ready: !!m.ready,
      path: m.path || m.script || m.engines_dir || m.scripts_dir || '',
    };
  });
  const readyCnt = entries.filter(x => x.ready).length;

  document.getElementById('sbEngineBadge').textContent = `${readyCnt}/${entries.length}`;
  document.getElementById('ovEngineChips').innerHTML = entries.map(e => `
    <span class="eng-chip ${e.ready ? 'ready' : 'missing'}" title="${esc(e.path)}">
      <span class="dot ${e.ready ? 'dot-ok' : 'dot-off'}"></span>${esc(e.label)}
    </span>
  `).join('');

  document.getElementById('engHealthMeta').textContent = ps.all_ready
    ? `全部 ${readyCnt}/${entries.length} 个核心模块已就绪`
    : `${readyCnt}/${entries.length} 个模块就绪`;

  document.getElementById('engHealthCard').innerHTML = `
    <div class="blueprint-grid">
      ${entries.map(e => `
        <div class="bp-card ${e.ready ? 'v3-star' : ''}">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <span class="bp-idx">${esc(e.key.toUpperCase())}</span>
            <span class="soft-pill ${e.ready ? 'ok' : ''}">${e.ready ? '已就绪' : '缺失'}</span>
          </div>
          <div class="bp-title">${esc(e.label)}</div>
          <div class="bp-desc mono" style="word-break:break-all;font-size:11px;">${esc(e.path || '未检测到路径')}</div>
        </div>
      `).join('')}
    </div>
  `;
}

function renderProgressBar(prog) {
  if (!prog) return '';
  const steps = prog.steps || [];
  const total = prog.total_steps || steps.length || 11;
  const pct = prog.percent || 0;
  const maint = !!prog.maintenance_active;
  // Adaptive grid columns: 6 columns for 8+ steps (gives a sleek 2x6 cartouche grid for 11+1 steps!)
  const cols = total + 1 > 7 ? 6 : (total + 1);
  const ownerMap = { gemini: 'Gemini', codex: 'Codex', dual: '双端' };
  return `
    <div class="progress-shell">
      <div class="progress-head">
        <div class="progress-summary">${esc(prog.summary_text || '')}</div>
        <div class="progress-nums">
          <span>完成 ${prog.completed_steps || 0}/${total}</span>
          <span class="progress-pct">${pct}%</span>
        </div>
      </div>
      <div class="progress-bar-track">
        <div class="progress-bar-fill ${maint ? 'maint' : ''}" style="width:${pct}%"></div>
      </div>
      <div class="stage-track" style="--cols:${cols}">
        ${steps.map(s => {
          const isV3New = V3_SPECIAL_STAGES.has(s.key);
          const stCls = s.status === 'done' ? 'done' : (s.status === 'active' || s.status === 'in_progress' || s.status === 'needs_revision' ? 'active' : 'pending');
          return `
            <div class="stage-node ${stCls} ${isV3New ? 'v3-node' : ''}" title="${esc(s.name)} (${esc(ownerMap[s.owner] || s.owner)} · ${esc(s.status_label)})">
              <div class="stage-node-name">
                <span style="overflow:hidden;text-overflow:ellipsis;">${s.index}. ${esc(s.name)}</span>
                ${isV3New ? '<span class="stage-v3-tag">v3</span>' : ''}
              </div>
              <div class="stage-node-meta">${esc(ownerMap[s.owner] || s.owner)} · ${esc(s.status_label || s.status)}</div>
            </div>
          `;
        }).join('')}
        <div class="stage-node ${maint ? 'maint' : 'pending'}">
          <div class="stage-node-name">∞ 后续维护</div>
          <div class="stage-node-meta">${maint ? '维护迭代中' : '完工后进入'}</div>
        </div>
      </div>
    </div>
  `;
}

function renderV3AndV2Panels(p, slug) {
  const v2 = p.v2 || {};
  const v3 = p.v3 || v2.v3 || {};
  const isV3 = !!v3.is_v3 || String((p.project || {}).schema_version || '') === '3.0';
  const blocks = [];

  // 1. Anubis v3.0 PaperSpine-Plus Telemetry Strip
  if (isV3) {
    const visCnt = Number(v3.visuals_count || 0);
    const visOk = !!v3.visual_manifest_exists;
    const dis = v3.dissolution || null;
    const deliv = v3.delivery_files || [];
    let disChip = '<span class="v2-chip">05b 防御消解：待校验</span>';
    if (dis) {
      const delta = (dis.hits_before != null && dis.hits_after != null) ? ` (${dis.hits_before}→${dis.hits_after})` : '';
      disChip = `<span class="v2-chip ${dis.passed ? 'ok' : 'alert'}">05b 防御消解：${dis.passed ? 'PASS 不变量通过' : '待复查'}${esc(delta)}</span>`;
    }
    blocks.push(`
      <div class="v2-strip v3-gold">
        <div class="v2-strip-head">
          <span class="v2-label">✦ Anubis v3.0 · PaperSpine-Plus 出版质量遥测</span>
          <div style="display:flex;gap:6px;flex-wrap:wrap;">
            <button class="btn xs nile" onclick="runDissolution('${esc(slug)}')">✦ 防御消解校验</button>
          </div>
        </div>
        <div class="v2-chips">
          <span class="v2-chip ${visOk || visCnt > 0 ? 'ok' : ''}">04b 经典图表与路线图：${visCnt} 份产出${visOk ? ' · 清单就绪' : ''}</span>
          ${disChip}
          <span class="v2-chip ${deliv.length > 0 ? 'active' : ''}">07 出版交付包：${deliv.length > 0 ? deliv.slice(0, 3).map(esc).join(' / ') : '待打包'}</span>
        </div>
      </div>
    `);
  }

  // 2. Journal Anchor Strip
  const jTargets = v2.journal_targets || [];
  if (jTargets.length > 0 || v2.active_journal) {
    const jFiles = v2.journal_card_files || {};
    blocks.push(`
      <div class="v2-strip">
        <div class="v2-strip-head">
          <span class="v2-label">目标期刊与 Followwriting 标杆锚定</span>
          <div style="display:flex;gap:6px;">
            ${jFiles.md ? `<button class="btn xs" onclick="openFilePath('${esc(jFiles.md)}')">规范卡 MD</button>` : ''}
            ${jFiles.xlsx ? `<button class="btn xs" onclick="openFilePath('${esc(jFiles.xlsx)}')">规范卡 XLSX</button>` : ''}
          </div>
        </div>
        <div class="v2-chips">
          ${jTargets.length ? jTargets.map(j => `<span class="v2-chip ${j.name === v2.active_journal ? 'active' : ''}">${esc(j.name)}${j.tier ? ' · ' + esc(j.tier) : ''}</span>`).join('')
            : `<span class="v2-chip active">${esc(v2.active_journal)}</span>`}
        </div>
      </div>
    `);
  }

  // 3. Dual Parallel Tracks (02_data + 06b_second_review)
  const tracks = v2.parallel_tracks || {};
  const dTr = tracks['02_data'];
  const rTr = tracks['06b_second_review'];
  if (dTr || rTr) {
    const stZh = s => ({ done: '已完成', completed: '已完成', in_progress: '进行中', pending: '待开始', blocked: '阻塞' }[s] || s || '待开始');
    const stCls = s => (s === 'done' || s === 'completed') ? 'done' : (s === 'in_progress' ? 'live' : '');
    blocks.push(`
      <div class="v2-strip">
        <div class="v2-strip-head">
          <span class="v2-label">双端并行执行轨道（数据收集 Round ${v2.data_round || 1} & 并行二审）</span>
          ${v2.has_simulation_or_manual_blueprint ? '<span class="v2-chip warn">含仿真/人工采集方案</span>' : ''}
        </div>
        <div class="v2-parallel-grid">
          <div class="v2-track-box ${stCls(dTr && dTr.gemini_status)}">
            <span class="mono" style="color:var(--nile)">02 Gemini 数据轨</span>
            <strong>${esc(stZh(dTr && dTr.gemini_status))}</strong>
          </div>
          <div class="v2-track-box ${stCls(dTr && dTr.codex_status)}">
            <span class="mono" style="color:var(--gold)">02 Codex 数据轨</span>
            <strong>${esc(stZh(dTr && dTr.codex_status))}</strong>
          </div>
          <div class="v2-track-box ${stCls(rTr && rTr.consensus_status)}">
            <span class="mono" style="color:var(--gold-bright)">06b 双编辑二审共识</span>
            <strong>${esc(stZh(rTr && rTr.consensus_status))}</strong>
          </div>
        </div>
      </div>
    `);
  }

  // 4. Reports & Review Scores
  const rMap = v2.reports_by_stage || {};
  const stageLabels = {
    '01_proposal': '01方案',
    '01b_journal_anchor': '01b期刊',
    '02_data': `02数据R${v2.data_round || 1}`,
    '03_draft': '03初稿',
    '04_experiments': '04实验',
    '04b_visuals': '04b图表',
    '05_conclusion': '05结论',
    '05b_dissolution': '05b消解',
    '06a_first_review': '06a初审',
    '06b_second_review': '06b二审',
    '07_delivery': '07交付',
  };
  const rBtns = [];
  for (const [sid, lbl] of Object.entries(stageLabels)) {
    const pair = rMap[sid];
    if (pair && (pair.md || pair.xlsx)) {
      if (pair.md) rBtns.push(`<button class="btn xs" onclick="openFilePath('${esc(pair.md)}')">${esc(lbl)} MD</button>`);
      if (pair.xlsx) rBtns.push(`<button class="btn xs" onclick="openFilePath('${esc(pair.xlsx)}')">${esc(lbl)} XLSX</button>`);
    }
  }
  const rs = v2.review_summary || {};
  const hasScore = rs.first_review_rigor_score != null || rs.second_review_editorial_score != null || rs.innovation_edge_score != null;
  if (rBtns.length || hasScore || rs.anti_defensiveness_warning) {
    blocks.push(`
      <div class="v2-strip">
        <div class="v2-strip-head">
          <span class="v2-label">阶段报告与双审评分</span>
          ${rs.anti_defensiveness_warning ? '<span class="v2-chip alert">⚠ 触发过度防御预警 — 建议运行 05b 消解</span>' : ''}
        </div>
        ${hasScore ? `
          <div class="v2-score-grid">
            <div class="v2-score-box"><span style="color:var(--ink-3)">06a 严谨性</span><strong class="mono" style="color:var(--gold-bright)">${rs.first_review_rigor_score ?? '--'} / 10</strong></div>
            <div class="v2-score-box"><span style="color:var(--ink-3)">06b 录用潜力</span><strong class="mono" style="color:var(--nile-bright)">${rs.second_review_editorial_score ?? '--'} / 10</strong></div>
            <div class="v2-score-box"><span style="color:var(--ink-3)">创新锋芒</span><strong class="mono" style="color:var(--gold)">${rs.innovation_edge_score ?? '--'} / 10</strong></div>
          </div>
        ` : ''}
        ${rBtns.length ? `<div class="v2-chips">${rBtns.join('')}</div>` : ''}
      </div>
    `);
  }

  return blocks.join('');
}

function renderProjectCard(p) {
  const pr = p.project || {};
  const ho = p.handoff || {};
  const prog = p.progress || {};
  const slug = pr.slug || '';
  const schemaVer = String(pr.schema_version || '2.0');
  const isV3 = schemaVer === '3.0' || !!(p.v3 && p.v3.is_v3);
  const mode = pr.mode || 'gate';
  const maint = !!prog.maintenance_active;
  const hoSt = ho.handoff_status || 'idle';
  const hoLive = hoSt === 'handing_off';
  const hoReady = ['ready_for_codex', 'awaiting_gemini', 'ready_for_handoff'].includes(hoSt);

  const agyId = pr.antigravity_conversation_id || '';
  const cxSessions = pr.codex_sessions || {};
  const cxId = Object.values(cxSessions).find(v => typeof v === 'string' && v.length > 6) || '';

  return `
    <div class="p0-item">
      <div class="p0-row-top">
        <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;min-width:0;">
          <span class="code-pill">${esc(pr.project_code || '001')}</span>
          <span class="soft-pill ${isV3 ? 'v3' : ''}">${isV3 ? 'Anubis v3.0 · 11阶' : 'v' + esc(schemaVer)}</span>
          <span class="p0-name">${esc(pr.paper_title || pr.title || slug)}</span>
          ${p.unviewed_completed ? '<span class="soft-pill amber">有新进展</span>' : ''}
        </div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;">
          ${agyId ? `<button class="btn xs nile" onclick="jumpConv('antigravity','${esc(agyId)}')">Gemini ↗</button>` : ''}
          ${cxId ? `<button class="btn xs" onclick="jumpConv('codex','${esc(cxId)}')">GPT ↗</button>` : ''}
          <button class="btn xs" onclick="toggleMode('${esc(slug)}','${mode === 'auto' ? 'gate' : 'auto'}')">${mode === 'auto' ? '模式：自动' : '模式：门控'}</button>
          <button class="btn xs" onclick="openRepeatRoundModal('${esc(slug)}','${esc(pr.paper_title || slug)}')">↻ 加跑一轮</button>
          <button class="btn xs" onclick="toggleLifecycle('${esc(slug)}','${maint ? 'in_progress' : 'maintenance'}')">${maint ? '恢复推进' : '转入维护'}</button>
          <button class="btn xs" onclick="openFolderPath('${esc(pr.shared_folder || '')}')">共享目录</button>
        </div>
      </div>
      <div class="p0-folder">${esc(pr.shared_folder || '')}</div>

      <div class="handoff-rail">
        <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
          <span class="dot ${hoLive ? 'dot-live' : (hoReady ? 'dot-input' : 'dot-ok')}"></span>
          <span style="font-weight:600;color:var(--gold-bright);">${esc(ho.handoff_arrow || 'Gemini ↔ Codex')}</span>
          <span style="color:var(--ink-2);font-size:12px;">${esc(ho.handoff_label || '等待下一交接节点')}</span>
        </div>
        <div style="display:flex;gap:6px;">
          ${ho.can_trigger_codex ? `<button class="btn xs gold" onclick="triggerHandoff('${esc(slug)}','${esc(ho.recommended_codex_stage || '')}')">⚡ 推送至 Codex 执行</button>` : ''}
          ${p.unviewed_completed ? `<button class="btn xs" onclick="markProjectViewed('${esc(slug)}')">标记已看</button>` : ''}
        </div>
      </div>

      ${renderProgressBar(prog)}
      ${renderV3AndV2Panels(p, slug)}
    </div>
  `;
}

function renderPairsHtml(pairs) {
  if (!pairs || !pairs.length) {
    return '<div class="empty-box"><span>当前暂无额外同名目录或置顶协作对。新建正式 Anubis v3.0 合作项目后将直接展示在上方主卡片区。</span></div>';
  }
  return pairs.map(pair => {
    const isSame = pair.kind === 'same_name_pair';
    const dotCls = (pair.antigravity_state === 'waiting_for_user' || pair.codex_state === 'waiting_for_user' || pair.state === 'waiting_for_user')
      ? 'dot-input'
      : ((pair.antigravity_state === 'responding' || pair.codex_state === 'responding' || pair.state === 'responding') ? 'dot-live' : 'dot-ok');
    return `
      <div class="stream-row">
        <div class="row-gutter"><span class="dot ${dotCls}"></span></div>
        <div style="min-width:0;">
          <div class="row-title">${esc(pair.name || '协作会话对')} <span class="soft-pill" style="margin-left:6px;">${isSame ? '同名双端配对' : esc(pair.harness || '置顶协作')}</span></div>
          <div class="row-sub">${isSame
            ? `Gemini: ${esc(pair.antigravity_label || '')} · ${esc(pair.antigravity_activity || '')} ｜ GPT: ${esc(pair.codex_label || '')} · ${esc(pair.codex_activity || '')}`
            : `${esc(pair.state_label || '')} · ${esc(pair.current_activity || '')}`}</div>
        </div>
        <div class="row-right">
          <span class="row-time">${esc((pair.updated_at || '').slice(11, 19))}</span>
          ${pair.shared_folder ? `<button class="btn xs" onclick="openFolderPath('${esc(pair.shared_folder)}')">目录</button>` : ''}
        </div>
      </div>
    `;
  }).join('');
}

function renderMasterHub(mc) {
  const host = document.getElementById('masterHubCard');
  if (!mc) {
    host.innerHTML = '<div class="empty-box"><span>总控中枢尚未初始化。</span></div>';
    return;
  }
  const gem = mc.gemini || {};
  const gpt = mc.gpt || {};
  STATE.masterAgyId = gem.conversation_id || null;
  STATE.masterCodexId = gpt.session_id || null;

  host.innerHTML = `
    <div class="p0-item">
      <div class="p0-row-top">
        <div style="display:flex;align-items:center;gap:10px;">
          <span class="code-pill">CTRL</span>
          <span class="p0-name">Anubis 双端总控中枢（Gemini 战略规划 ↔ GPT 实验与审计）</span>
        </div>
        <div style="display:flex;gap:6px;">
          <button class="btn xs nile" onclick="jumpMaster('antigravity')">打开 Gemini 总控 ↗</button>
          <button class="btn xs" onclick="jumpMaster('codex')">打开 GPT 总控 ↗</button>
          <button class="btn xs gold" onclick="openMasterHandoffModal()">⚡ 派发指令</button>
        </div>
      </div>
      <div class="v2-parallel-grid" style="margin-top:12px;grid-template-columns:repeat(2,minmax(0,1fr));">
        <div class="v2-track-box ${gem.state === 'responding' ? 'live' : 'done'}">
          <span class="mono" style="color:var(--nile)">Gemini 总控 · ${esc(gem.state_label || '就绪')}</span>
          <div style="font-size:12px;color:var(--ink-2);margin-top:2px;">${esc(gem.current_activity || '待命')}</div>
        </div>
        <div class="v2-track-box ${gpt.state === 'responding' ? 'live' : 'done'}">
          <span class="mono" style="color:var(--gold)">GPT / Codex 总控 · ${esc(gpt.state_label || '就绪')}</span>
          <div style="font-size:12px;color:var(--ink-2);margin-top:2px;">${esc(gpt.current_activity || '待命')}</div>
        </div>
      </div>
    </div>
  `;
}

function renderProjects(d) {
  const projects = d.projects || [];
  const pairs = d.collab_sessions || [];
  const activeProjs = projects.filter(p => !(p.progress && p.progress.maintenance_active));
  const maintProjs = projects.filter(p => !!(p.progress && p.progress.maintenance_active));

  document.getElementById('sbCollabBadge').textContent = String(projects.length);
  document.getElementById('ovP0Meta').textContent = `${activeProjs.length} 个进行中 · ${maintProjs.length} 个后续维护`;
  document.getElementById('collabMeta').textContent = `${projects.length} 个正式合作项目`;

  const ovCard = document.getElementById('ovActiveProjectsCard');
  if (activeProjs.length) {
    ovCard.innerHTML = activeProjs.map(renderProjectCard).join('');
  } else if (maintProjs.length) {
    ovCard.innerHTML = `
      <div class="empty-box">
        <span>当前所有合作项目均已完工并处于后续维护阶段（共 ${maintProjs.length} 个）。</span>
        <div style="display:flex;gap:8px;">
          <button class="btn xs" onclick="setView('collab')">查看维护中项目</button>
          <button class="btn xs gold" onclick="openCreateModal()">+ 新建 v3.0 合作项目</button>
        </div>
      </div>
    `;
  } else {
    ovCard.innerHTML = `
      <div class="empty-box">
        <span>全视之眼已就绪，当前尚无进行中的双端合作项目。点击右侧按钮立即创建首个 Anubis v3.0（11 阶段）合作项目。</span>
        <button class="btn xs gold" onclick="openCreateModal()">✦ 新建 Anubis v3.0 项目</button>
      </div>
    `;
  }

  // Pairs on overview (only visible if any exist)
  const pairsWrap = document.getElementById('ovPairsWrap');
  pairsWrap.classList.toggle('hidden', pairs.length === 0);
  document.getElementById('ovPairsMeta').textContent = `${pairs.length} 组`;
  document.getElementById('ovPairsCard').innerHTML = renderPairsHtml(pairs);

  // Full list in Collab view
  let fullHtml = '';
  if (activeProjs.length) {
    fullHtml += `<div class="sec-divider">进行中（${activeProjs.length}）</div>` + activeProjs.map(renderProjectCard).join('');
  }
  if (maintProjs.length) {
    fullHtml += `<div class="sec-divider">后续维护阶段（${maintProjs.length}）</div>` + maintProjs.map(renderProjectCard).join('');
  }
  if (!fullHtml) {
    fullHtml = '<div class="empty-box"><span>暂无正式合作项目。</span><button class="btn xs gold" onclick="openCreateModal()">+ 新建 v3.0 项目</button></div>';
  }
  document.getElementById('collabAllProjectsCard').innerHTML = fullHtml;
  document.getElementById('collabPairsMeta').textContent = `${pairs.length} 组`;
  document.getElementById('collabPairsCard').innerHTML = renderPairsHtml(pairs);

  renderMasterHub(d.master_control);
}

function renderDndView(d) {
  const notif = d.notifications || {};
  const gs = notif.game_state || {};
  const hist = (notif.history || []).slice().reverse();

  document.getElementById('dndDetailCard').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
      <div>
        <div style="font-size:15px;font-weight:600;color:var(--gold-bright);">${esc(gs.reason || '桌面正常')}</div>
        <div class="mono" style="color:var(--ink-3);margin-top:4px;">QUNS: ${esc(gs.quns_name || '--')} · 前台进程: ${esc(gs.foreground_process || '桌面')} · 全屏: ${gs.foreground_fullscreen ? '是' : '否'}</div>
      </div>
      <span class="soft-pill ${gs.is_gaming ? 'amber' : 'ok'}">${gs.is_gaming ? '游戏免打扰中' : '允许通知'}</span>
    </div>
  `;

  document.getElementById('dndHistMeta').textContent = `${hist.length} 条`;
  const hCard = document.getElementById('dndHistoryCard');
  if (!hist.length) {
    hCard.innerHTML = '<div class="empty-box"><span>暂无合作项目通知记录。</span></div>';
    return;
  }
  hCard.innerHTML = hist.map(item => `
    <div class="stream-row">
      <div class="row-gutter"><span class="dot ${item.suppressed ? 'dot-amber' : 'dot-ok'}"></span></div>
      <div>
        <div class="row-title">${esc(item.title || '')} <span class="soft-pill" style="margin-left:6px;">${item.suppressed ? '游戏静默' : '已推送'}</span></div>
        <div class="row-sub">${esc(item.message || '')}</div>
      </div>
      <div class="row-right"><span class="row-time">${esc((item.time || '').slice(11, 19))}</span></div>
    </div>
  `).join('');
}

async function refreshAll(forceQuota = false) {
  try {
    const url = forceQuota ? '/api/overview?refresh_quota=1' : '/api/overview';
    const r = await fetch(url, { cache: 'no-store' });
    const d = await r.json();
    if (!d || d.ok === false) return;
    STATE.data = d;
    renderTelemetry(d);
    renderPaperSpineEngines(d);
    renderProjects(d);
    renderDndView(d);
    const now = new Date();
    const hh = String(now.getHours()).padStart(2, '0');
    const mm = String(now.getMinutes()).padStart(2, '0');
    const ss = String(now.getSeconds()).padStart(2, '0');
    document.getElementById('clockText').textContent = `${hh}:${mm}:${ss}`;
    document.getElementById('ovLivePill').textContent = `已同步 ${hh}:${mm}:${ss}`;
    if (forceQuota) showToast('已刷新双端额度与合作项目状态');
  } catch (e) {
    document.getElementById('ovLivePill').textContent = '连接重试中...';
  }
}

/* === Actions === */
async function jumpConv(harness, id) {
  if (!id) return showToast('未绑定会话 ID');
  await apiPost('/api/jump-conversation', { harness, id });
  showToast('正在跳转至对应合作会话...');
}
function jumpMaster(harness) {
  const id = harness === 'antigravity' ? STATE.masterAgyId : STATE.masterCodexId;
  if (!id) return showToast('尚未绑定该端总控会话');
  jumpConv(harness, id);
}
async function openFolderPath(path) {
  if (!path) return;
  const r = await apiPost('/api/open-folder', { path });
  if (!r.ok) showToast(r.error || '打开目录失败');
}
async function openFilePath(path) {
  if (!path) return;
  const r = await apiPost('/api/open-file', { path });
  if (!r.ok) showToast(r.error || '打开文件失败');
}
async function openLocalReadme() {
  try {
    const r = await fetch('/api/manual', { cache: 'no-store' });
    const d = await r.json();
    if (d && d.readme_path) {
      await openFilePath(d.readme_path);
      showToast('已用系统默认程序打开完整 README.md');
    } else {
      showToast('未找到本地 README.md');
    }
  } catch (e) {
    showToast('打开说明书文档失败');
  }
}
async function copyText(txt) {
  try {
    await navigator.clipboard.writeText(txt);
    showToast('已复制命令到剪贴板');
  } catch (e) {
    showToast('复制失败，请手动选中复制');
  }
}
async function launchBoth() {
  await apiPost('/api/harnesses/launch', { target: 'both' });
  showToast('已发送双端启动指令');
  setTimeout(() => refreshAll(false), 1200);
}
async function launchOne(target) {
  await apiPost('/api/harnesses/launch', { target });
  showToast(`已启动 ${target}`);
}
async function toggleNotifications(enabled) {
  await apiPost('/api/notify/toggle', { enabled });
  showToast(enabled ? '已开启合作项目桌面提醒' : '已暂停桌面提醒');
  refreshAll(false);
}
async function sendTestNotify() {
  const r = await apiPost('/api/notify/test', {});
  showToast(r.ok ? '已发送全视之眼测试通知' : (r.reason || '当前处于免打扰状态'));
  refreshAll(false);
}
async function toggleMode(slug, mode) {
  const r = await apiPost('/api/projects/set-mode', { slug, mode });
  showToast(r.ok ? `已切换为 ${mode === 'auto' ? '自动推进' : '门控确认'} 模式` : (r.error || '切换失败'));
  refreshAll(false);
}
async function toggleLifecycle(slug, phase) {
  const r = await apiPost('/api/projects/set-lifecycle', { slug, lifecycle_phase: phase });
  showToast(r.ok ? (phase === 'maintenance' ? '已转入后续维护阶段' : '已恢复推进') : (r.error || '操作失败'));
  refreshAll(false);
}
async function triggerHandoff(slug, stageKey) {
  const r = await apiPost('/api/handoff/trigger', { slug, stage_key: stageKey });
  showToast(r.ok ? '已触发向 Codex 的实时交接' : (r.error || '交接触发失败'));
  refreshAll(false);
}
async function markProjectViewed(slug) {
  await apiPost('/api/mark-viewed', { kind: 'project', ids: [slug] });
  refreshAll(false);
}
async function runDissolution(slug) {
  showToast('正在执行 05b 防御性消解与硬不变量校验...');
  const r = await apiPost('/api/projects/dissolve', { slug });
  if (r.ok) {
    showToast(`防御消解校验完成：${r.passed ? 'PASS 通过' : '发现待修订项'}`);
  } else {
    showToast(r.error || '未找到可校验文稿（请先在 03/05 阶段生成手稿）');
  }
  refreshAll(false);
}

/* === Modals === */
function openCreateModal() { document.getElementById('createModal').classList.remove('hidden'); }
function closeCreateModal() { document.getElementById('createModal').classList.add('hidden'); }
async function submitCreateProject() {
  const title = document.getElementById('pTitle').value.trim();
  if (!title) return showToast('请输入项目标题');
  const slug = document.getElementById('pSlug').value.trim() || title;
  const pipeline_version = document.getElementById('pVersion').value;
  const mode = document.getElementById('pMode').value;
  const topic = document.getElementById('pTopic').value.trim() || title;
  const r = await apiPost('/api/projects/create', { title, slug, pipeline_version, mode, topic });
  if (r.ok) {
    closeCreateModal();
    document.getElementById('pTitle').value = '';
    document.getElementById('pSlug').value = '';
    document.getElementById('pTopic').value = '';
    showToast(`已创建 Anubis v${pipeline_version} 合作项目并纳入全视之眼监控`);
    refreshAll(false);
  } else {
    showToast(r.error || '创建失败');
  }
}

function openRepeatRoundModal(slug, title) {
  document.getElementById('rrSlug').value = slug;
  document.getElementById('repeatRoundDesc').textContent = `为项目「${title}」指定阶段加跑新一轮，历史轮次将自动归档保留。`;
  document.getElementById('repeatRoundModal').classList.remove('hidden');
}
function closeRepeatRoundModal() { document.getElementById('repeatRoundModal').classList.add('hidden'); }
async function submitRepeatRound() {
  const slug = document.getElementById('rrSlug').value;
  const stage_id = document.getElementById('rrStage').value;
  const extra = document.getElementById('rrExtra').value.trim();
  const r = await apiPost('/api/projects/repeat-round', { slug, stage_id, extra });
  if (r.ok) {
    closeRepeatRoundModal();
    document.getElementById('rrExtra').value = '';
    showToast(`已为 ${stage_id} 启动新一轮`);
    refreshAll(false);
  } else {
    showToast(r.error || '加跑失败');
  }
}

function openMasterHandoffModal() { document.getElementById('masterHandoffModal').classList.remove('hidden'); }
function closeMasterHandoffModal() { document.getElementById('masterHandoffModal').classList.add('hidden'); }
async function submitMasterHandoff() {
  const instruction = document.getElementById('mhInstruction').value.trim();
  if (!instruction) return showToast('请输入指令内容');
  const sandbox = document.getElementById('mhSandbox').value;
  const r = await apiPost('/api/master-control/handoff', { instruction, sandbox });
  if (r.ok) {
    closeMasterHandoffModal();
    document.getElementById('mhInstruction').value = '';
    showToast('已向 GPT 总控派发指令');
    refreshAll(false);
  } else {
    showToast(r.error || '派发失败');
  }
}

function openCalModal() { document.getElementById('calModal').classList.remove('hidden'); }
function closeCalModal() { document.getElementById('calModal').classList.add('hidden'); }
async function submitCalibrate() {
  const pct = Number(document.getElementById('calPct').value);
  if (isNaN(pct) || pct < 0 || pct > 100) return showToast('请输入 0–100 之间的百分比');
  const resets_at_local = document.getElementById('calReset').value.trim();
  const plan = document.getElementById('calPlan').value.trim();
  const r = await apiPost('/api/calibrate-antigravity', { remaining_percent: pct, resets_at_local, plan });
  if (r.ok) {
    closeCalModal();
    showToast('已保存 Antigravity 额度校准');
    refreshAll(true);
  } else {
    showToast(r.error || '保存失败');
  }
}

refreshAll(false);
setInterval(() => refreshAll(false), 3000);
</script>
</body>
</html>
"""
