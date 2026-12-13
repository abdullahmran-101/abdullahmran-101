#!/usr/bin/env python3
"""Monochrome editorial GitHub README: static SVG with outlined text. Palette: black, white, greys only.
Needs: pip install fonttools"""
import math, random, re, textwrap
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT, ICONS, FD = ROOT / "assets", ROOT / "icons", ROOT / "fonts"
BK, PN, LN, GM, GL, GD, WH = "#0A0A0A", "#151515", "#2C2C2C", "#6B6B6B", "#A8A8A8", "#4A4A4A", "#FFFFFF"
LW = "#CFCFCF"   # light grey: outlines on white
PALETTE = {BK, PN, LN, GM, GL, GD, WH, LW}
USER = "abdullahmran-101"
W = 880


def n(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


class Face:
    def __init__(s, p):
        s.f = TTFont(p); s.gs = s.f.getGlyphSet(); s.cm = s.f.getBestCmap(); s.upm = s.f["head"].unitsPerEm; s.hm = s.f["hmtx"]
    def g(s, ch): return s.cm.get(ord(ch)) or s.cm[ord("?")]
    def width(s, t, size, track=0): return sum(s.hm[s.g(c)][0] for c in t) * size / s.upm + track * size * len(t)
    def path(s, t, size, x, y, track=0):
        pen = SVGPathPen(s.gs, ntos=n); sc, cx = size / s.upm, x
        for ch in t:
            g = s.g(ch)
            if ch != " ": s.gs[g].draw(TransformPen(pen, (sc, 0, 0, -sc, cx, y)))
            cx += s.hm[g][0] * sc + track * size
        return pen.getCommands()


MONO = Face(FD / "IBMPlexMono-Regular.ttf")
SERIF = Face(FD / "InstrumentSerif-Regular.ttf")


class C:
    def __init__(s, w, h, label, bg=BK):
        s.w, s.h, s.label, s.p = w, h, label, []
        if bg: s.rect(0, 0, w, h, bg)
    def rect(s, x, y, w, h, fill, r=0):
        s.p.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{n(r)}"' if r else "") + f' fill="{fill}"/>')
    def frame(s, x, y, w, h, stroke, r=0, sw=1, fill="none"):
        s.p.append(f'<rect x="{n(x+sw/2)}" y="{n(y+sw/2)}" width="{n(w-sw)}" height="{n(h-sw)}"' + (f' rx="{n(r)}"' if r else "") + f' fill="{fill}" stroke="{stroke}" stroke-width="{n(sw)}"/>')
    def circle(s, cx, cy, r, fill="none", stroke=None, sw=1):
        s.p.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke else "") + "/>")
    def line(s, x1, y1, x2, y2, stroke, sw=1):
        s.p.append(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" stroke-width="{n(sw)}"/>')
    def spath(s, d, stroke, sw=1.5, tf=None):
        s.p.append('<path' + (f' transform="{tf}"' if tf else "") + f' d="{d}" fill="none" stroke="{stroke}" stroke-width="{n(sw)}" stroke-linecap="round" stroke-linejoin="round"/>')
    def fpath(s, d, fill, tf=None):
        s.p.append('<path' + (f' transform="{tf}"' if tf else "") + f' d="{d}" fill="{fill}"/>')
    def text(s, x, y, t, size, fill, face=MONO, track=0, anchor="start", stroke=None, sw=1):
        w = face.width(t, size, track)
        if anchor == "end": x -= w
        elif anchor == "middle": x -= w / 2
        d = face.path(t, size, x, y, track)
        if d:
            if stroke: s.p.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{n(sw)}" stroke-linejoin="round"/>')
            else: s.fpath(d, fill)
        return w
    def render(s):
        lab = s.label.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{lab}"><title>{lab}</title>' + "".join(s.p) + "</svg>")


def icon_d(slug): return re.search(r'<path d="([^"]+)"', (ICONS / f"{slug}.svg").read_text()).group(1)
def brand(c, slug, x, y, size, fill=WH): c.fpath(icon_d(slug), fill, f"translate({n(x)} {n(y)}) scale({n(size/24)})")


def monogram(c, cx, cy, r, txt, ink=WH, ring=GM):
    c.circle(cx, cy, r, "none", ring, 1.5)
    size = 30
    while SERIF.width(txt, size) > r * 1.5 and size > 9: size -= 1
    c.text(cx, cy + size * .28, txt, size, ink, SERIF, anchor="middle")


# ------------------------------------------------------------------ hero
def hero():
    H = 664
    c = C(W, H, "Abdullah Imran. AI/ML Engineer, Data Scientist, Computer Vision and Generative AI Developer. Lahore, Pakistan.")
    c.text(40, 44, "ABDULLAH IMRAN  —  PORTFOLIO  © 2026", 11, GL, track=.12)
    c.text(W - 40, 44, "LAHORE, PK  —  REMOTE", 11, GL, track=.12, anchor="end")
    c.rect(40, 62, W - 80, 1, LN)
    # halftone sphere
    cx, cy, R = 702, 262, 150
    step = 11.5
    lx, ly = -.55, -.6
    rows = int(2 * R / (step * .866)) + 2
    for r_ in range(rows):
        y = cy - R + r_ * step * .866
        off = (step / 2) if r_ % 2 else 0
        x = cx - R + off
        while x <= cx + R:
            dx, dy = (x - cx) / R, (y - cy) / R
            d2 = dx * dx + dy * dy
            if d2 < 1:
                z = math.sqrt(1 - d2)
                b = max(0.0, dx * lx + dy * ly + z * .8) / 1.35
                b = min(1, b) ** 1.05
                rad = .6 + 4.9 * b
                if rad > .85: c.circle(x, y, rad, WH if b > .42 else GL)
            x += step
    c.circle(cx, cy, R + 14, "none", GM, 1)
    c.p.append(f'<g transform="rotate(-24 {cx} {cy})"><ellipse cx="{cx}" cy="{cy}" rx="{R+60}" ry="{R*.3}" fill="none" stroke="{WH}" stroke-width="1"/></g>')
    ang = math.radians(-24)
    sx, sy = cx + (R + 34) * math.cos(math.radians(205)), cy + (R * .3) * math.sin(math.radians(205))
    px = cx + (sx - cx) * math.cos(ang) - (sy - cy) * math.sin(ang); py = cy + (sx - cx) * math.sin(ang) + (sy - cy) * math.cos(ang)
    c.circle(px, py, 6, WH)
    # name
    c.text(32, 360, "Abdullah", 150, WH, SERIF, track=-.02)
    c.text(32, 500, "Imran", 150, WH, SERIF, track=-.02)
    c.text(40, 100, "AI/ML ENGINEER", 12, WH, track=.2)
    c.rect(40 + 150, 94, 50, 1, GM)
    # band
    c.rect(0, 566, W, 52, WH)
    items = "AI/ML ENGINEER  /  DATA SCIENTIST  /  COMPUTER VISION  /  GENERATIVE AI"
    c.text(W / 2, 598, items, 13, BK, track=.14, anchor="middle")
    c.rect(0, 618, W, 1, LN)
    c.text(40, 646, "Building intelligent, data-driven systems — from notebook to production.", 10.5, GM)
    return c.render()


def pill(label, slug, w, inv=False):
    c = C(w, 52, label, bg=BK)
    c.frame(1, 1, w - 2, 50, WH, 25, 1, WH if inv else "none")
    ink = BK if inv else WH
    x = 26
    if slug: brand(c, slug, x, 14, 24, ink); x += 38
    else: c.text(x, 33, "in", 16, ink, SERIF); x += 28
    c.text(x, 31, label.upper(), 12, ink, track=.12)
    return c.render()


# ------------------------------------------------------------------ headers
def section(idx, title, caption):
    H = 170
    c = C(W, H, f"{idx} {title}")
    c.text(W - 24, 150, idx, 150, None, SERIF, anchor="end", stroke=GD, sw=1.2)
    c.rect(40, 40, 64, 3, WH)
    c.text(40, 36 - 6, f"SECTION {idx}", 10.5, GL, track=.2)
    c.text(36, 120, title, 68, WH, SERIF, track=-.01)
    c.text(40, 148, caption.upper(), 10.5, GL, track=.16)
    return c.render()


# ------------------------------------------------------------------ category glyphs
def glyph(c, kind, x, y, s):
    c.p.append(f'<g transform="translate({n(x)} {n(y)}) scale({n(s)})">')
    sw = 1.5 / s * 1.0
    col = WH
    if kind == "ml":
        for (px, py) in ((3, 20), (8, 14), (13, 17), (19, 8), (23, 4)): c.circle(px, py, 1.8, col)
        c.spath("M2,21 L24,3", col, 1.5)
    elif kind == "genai":
        c.spath("M13,1 L16,10 L25,13 L16,16 L13,25 L10,16 L1,13 L10,10 Z", col, 1.5)
    elif kind == "rag":
        c.spath("M2,4 H16 M2,11 H13 M2,18 H16", col, 1.5); c.circle(19, 17, 4.5, "none", col, 1.5); c.line(22.5, 20.5, 25, 23, col, 1.5)
    elif kind == "eval":
        for i, h in enumerate((8, 14, 11, 19)): c.rect(2 + i * 6, 24 - h, 4, h, col)
    elif kind == "cv":
        c.spath("M1,13 Q13,1 25,13 Q13,25 1,13 Z", col, 1.5); c.circle(13, 13, 4, col)
    elif kind == "api":
        c.spath("M8,5 L2,13 L8,21 M18,5 L24,13 L18,21 M15,3 L11,23", col, 1.5)
    elif kind == "db":
        c.spath("M3,6 A10,4 0 0 1 23,6 A10,4 0 0 1 3,6 V20 A10,4 0 0 0 23,20 V6 M3,13 A10,4 0 0 0 23,13", col, 1.5)
    elif kind == "ops":
        c.spath("M22,10 A9,9 0 1 0 22,17 M22,3 V10 H15", col, 1.5)
    else:
        c.spath("M9,3 C5,3 8,13 3,13 C8,13 5,23 9,23 M17,3 C21,3 18,13 23,13 C18,13 21,23 17,23", col, 1.5)
    c.p.append("</g>")


MONO_MAP = {"XGBoost": "Xg", "PCA": "PCA", "Random Forest": "RF", "Feature Engineering": "FE", "Predictive Modeling": "PM", "LlamaIndex": "Li", "OpenAI": "Oa",
            "LoRA": "Lo", "PEFT": "Pe", "Fine-Tuning": "Ft", "RAG": "RAG", "Agentic RAG": "Ag", "FAISS": "Fa", "ChromaDB": "Ch", "Pinecone": "Pi", "Weaviate": "We",
            "BM25": "BM", "Reranking": "Rr", "RAGAS": "Rg", "Langfuse": "Lf", "LLM-as-a-Judge": "Lj", "Precision@K": "P@K", "Recall@K": "R@K", "MRR": "MRR", "NDCG": "NDCG",
            "ROC-AUC": "AUC", "RF-DETR": "RF", "MMPose": "MM", "DINOv2": "Dv2", "ByteTrack": "Bt", "WebSockets": "WS", "OAuth2": "OA2", "SQL": "SQL", "Query Optimization": "QO",
            "AWS": "AWS", "Model Deployment": "MD"}

SKILLS = [
    ("01", "Machine Learning", "ml", [("Scikit-learn", "scikitlearn"), ("XGBoost", None), ("Pandas", "pandas"), ("NumPy", "numpy"), ("PCA", None), ("Random Forest", None), ("Feature Engineering", None), ("Predictive Modeling", None)]),
    ("02", "Generative AI & LLM Engineering", "genai", [("LangChain", "langchain"), ("LangGraph", "langgraph"), ("LlamaIndex", None), ("OpenAI", None), ("Gemini", "googlegemini"), ("Claude", "claude"), ("Ollama", "ollama"), ("LoRA", None), ("PEFT", None), ("Fine-Tuning", None)]),
    ("03", "RAG & Agentic Systems", "rag", [("RAG", None), ("Agentic RAG", None), ("FAISS", None), ("ChromaDB", None), ("Pinecone", None), ("Weaviate", None), ("pgvector", "postgresql"), ("BM25", None), ("Reranking", None)]),
    ("04", "Model & LLM Evaluation", "eval", [("RAGAS", None), ("Langfuse", None), ("LLM-as-a-Judge", None), ("Precision@K", None), ("Recall@K", None), ("MRR", None), ("NDCG", None), ("ROC-AUC", None)]),
    ("05", "Deep Learning & Computer Vision", "cv", [("PyTorch", "pytorch"), ("TensorFlow", "tensorflow"), ("Keras", "keras"), ("Hugging Face", "huggingface"), ("OpenCV", "opencv"), ("YOLO", "yolo"), ("RF-DETR", None), ("ONNX", "onnx"), ("MMPose", None), ("DINOv2", None), ("ByteTrack", None)]),
    ("06", "Backend & API Development", "api", [("FastAPI", "fastapi"), ("Django", "django"), ("Flask", "flask"), ("Django REST Framework", "django"), ("SQLAlchemy", "sqlalchemy"), ("Celery", "celery"), ("WebSockets", None), ("JWT", "jsonwebtokens"), ("OAuth2", None), ("Pytest", "pytest")]),
    ("07", "Databases & Data Management", "db", [("PostgreSQL", "postgresql"), ("MySQL", "mysql"), ("SQLite", "sqlite"), ("MongoDB", "mongodb"), ("Redis", "redis"), ("SQL", None), ("Query Optimization", None)]),
    ("08", "MLOps, DevOps & Cloud", "ops", [("MLflow", "mlflow"), ("Docker", "docker"), ("CI/CD", "githubactions"), ("AWS", None), ("Git", "git"), ("GitHub", "github"), ("Render", "render"), ("Model Deployment", None)]),
    ("09", "Programming Languages", "code", [("Python", "python"), ("SQL", None), ("TypeScript", "typescript"), ("JavaScript", "javascript"), ("React", "react")]),
]


def wrap_label(t, size, maxw):
    words, lines, cur = t.split(" "), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if MONO.width(trial, size) <= maxw or not cur: cur = trial
        else: lines.append(cur); cur = w_
    lines.append(cur)
    return lines


def skills(idx, title, kind, items):
    cols, gap, pad = 5, 12, 40
    tw = (W - 2 * pad - (cols - 1) * gap) / cols
    th = 156
    rows = math.ceil(len(items) / cols)
    top = 118
    H = top + rows * (th + gap) + 28
    c = C(W, H, f"{title}: " + ", ".join(i for i, _ in items))
    c.rect(pad, 28, W - 2 * pad, 1, LN)
    c.text(pad, 22, f"{idx} / 09", 10.5, GL, track=.18)
    c.text(W - pad, 22, f"{len(items)} TECHNOLOGIES", 10.5, GL, track=.18, anchor="end")
    glyph(c, kind, pad, 52, 1.9)
    c.text(pad + 72, 88, title, 40, WH, SERIF, track=-.005)
    for i, (name, slug) in enumerate(items):
        x = pad + (i % cols) * (tw + gap)
        y = top + (i // cols) * (th + gap)
        c.frame(x, y, tw, th, LN, 12, 1, PN)
        if slug: brand(c, slug, x + tw / 2 - 32, y + 22, 64)
        else: monogram(c, x + tw / 2, y + 54, 33, MONO_MAP.get(name, name[:2]))
        lines = wrap_label(name, 11.5, tw - 22)
        ly = y + 118 if len(lines) == 1 else y + 114
        for k, ln in enumerate(lines):
            c.text(x + tw / 2, ly + k * 15, ln, 11.5, GL if True else WH, anchor="middle")
    return c.render()


# ------------------------------------------------------------------ about
def about():
    H = 410
    c = C(W, H, "About Abdullah Imran: an AI/ML engineer and data scientist building practical, scalable, intelligent applications.")
    c.rect(40, 0, W - 80, 1, LN)
    c.text(40, 64, "“", 120, GM, SERIF)
    p1 = "I build intelligent, data-driven applications and take them from notebook to a working service — retrieval-augmented generation, agentic workflows, computer vision and the backend systems that serve them."
    y = 100
    for ln in textwrap.wrap(p1, 38):
        c.text(40, y, ln, 27, WH, SERIF); y += 36
    y += 14
    for ln in textwrap.wrap("I care about systems that are measurable: grounded answers, evaluated models and APIs that hold up outside the demo. Based in Lahore, Pakistan, working remotely.", 52):
        c.text(40, y, ln, 12.5, GL); y += 20
    # focus panel
    x0 = 560
    c.rect(x0, 28, W - 40 - x0, H - 56, WH, 14)
    c.text(x0 + 28, 66, "FOCUS AREAS", 10.5, BK, track=.2)
    foc = ["Machine learning & statistical modeling", "Data science & predictive analytics", "Deep learning & computer vision", "Generative AI & LLM engineering",
           "RAG & agentic AI systems", "Backend engineering & REST APIs", "Evaluation, deployment & MLOps"]
    for i, f in enumerate(foc):
        yy = 104 + i * 32
        c.text(x0 + 28, yy, f"{i+1:02d}", 10.5, GD)
        lines = wrap_label(f, 12, W - 40 - x0 - 90)
        c.text(x0 + 62, yy, lines[0], 12, BK)
        if len(lines) > 1: c.text(x0 + 62, yy + 15, lines[1], 12, BK)
    return c.render()


# ------------------------------------------------------------------ projects
REPOS = [
    ("CareerOS AI", "Career intelligence · RAG", "Evidence-driven career readiness: every skill claim on a CV is checked against GitHub, certificates and project docs before it counts.", ["Django", "pgvector", "LangGraph", "Celery", "Redis", "Docker"], "https://github.com/abdullahmran-101/CareerOS-AI"),
    ("HealMatrix AI", "Healthcare · Multimodal", "Crisis-gated multimodal assistant that fuses text, voice, face and posture signals before a language model answers.", ["RAG", "RoBERTa", "LLaMA 3.3", "FAISS", "FastAPI", "Docker"], "https://github.com/abdullahmran-101/Heal-Matrix-AI"),
    ("Cheatify", "Computer vision", "Real-time exam proctoring that scores risk from objects, body pose and gaze.", ["YOLOv12", "MediaPipe", "OpenCV"], "https://github.com/abdullahmran-101/Cheatify-AI-Proctoring-System"),
    ("AgentFlow AI", "Agents · Automation", "Multi-provider ReAct platform that shows its reasoning live, remembers context and fails over between model providers.", ["LangGraph", "SSE", "FastAPI", "SQLite"], "https://github.com/abdullahmran-101/Agentflow-AI"),
    ("Research Forge AI", "RAG · Research", "Self-hosted research-to-report pipeline that searches, retrieves and writes with citation enforcement.", ["SearXNG", "ChromaDB", "Celery"], "https://github.com/abdullahmran-101/Research-Forge-AI"),
]
MORE = [("VITA", "Healthcare · Multimodal", "Transformer fusion · ElevenLabs"), ("IntelliFall AI", "Computer vision · IoT", "Fall detection"),
        ("MalVision AI", "Security · XAI", "Streamlit · explainability"), ("Pocho AI", "RAG", "Django · TF-IDF · Grok"),
        ("QuickByte AI", "LLM application", "Nutrition-focused platform"), ("WhatsAgent AI", "Automation", "n8n · Twilio · Airtable"),
        ("Quantifier AI", "Automation", "Lead scoring: HOT · WARM · COLD"), ("FraudShield AI", "Predictive ML", "scikit-learn")]
NEW = [("Hygiene AI", None), ("Missing-Field Detection", None),
       ("Footfall Counter — YOLO11 + ByteTrack", "https://github.com/abdullahmran-101/Footfall-Counter-YOLO11-ByteTrack-Based-People-Counting")]


def repo_lines(i, w):
    name, dom, desc, tags, url = REPOS[i]
    dl = textwrap.wrap(desc, int((w - 80) // 7.6))
    rows, cur, cw = [], [], 0
    for t in tags:
        tw = MONO.width(t, 11) + 22
        if cw + tw > w - 80 and cur: rows.append(cur); cur, cw = [], 0
        cur.append((t, tw)); cw += tw + 8
    rows.append(cur)
    return dl, rows


def repo_h(idxs, w):
    return max(48 + 28 + 70 + len(repo_lines(i, w)[0]) * 21 + 22 + len(repo_lines(i, w)[1]) * 34 + 34 + 64 for i in idxs)


def repo(i, w, H, inv):
    name, dom, desc, tags, url = REPOS[i]
    dl, rows = repo_lines(i, w)
    bg, ink, sub, line, ghost = (WH, BK, GD, BK, LW) if inv else (BK, WH, GL, LN, GD)
    c = C(w, H, f"{name} ({dom}): {desc} Stack: {', '.join(tags)}.", bg=bg)
    c.frame(0, 0, w, H, LW if inv else LN, 0, 1)
    c.text(w - 20, 118, f"{i+1:02d}", 120, None, SERIF, anchor="end", stroke=ghost, sw=1.2)
    x, y = 40, 54
    c.text(x, y, dom.upper(), 10.5, sub, track=.16)
    y += 62
    size = 48
    while SERIF.width(name, size) > w - 80 and size > 28: size -= 2
    c.text(x - 2, y, name, size, ink, SERIF, track=-.01)
    y += 38
    for ln in dl:
        c.text(x, y, ln, 12.5, sub); y += 21
    y += 14
    for row in rows:
        tx = x
        for t, tw in row:
            c.frame(tx, y - 15, tw, 26, ink if inv else GM, 13, 1)
            c.text(tx + 11, y + 3, t, 11, ink)
            tx += tw + 8
        y += 34
    c.rect(x, H - 64, w - 80, 1, line)
    c.text(x, H - 28, "VIEW REPOSITORY", 11, ink, track=.18)
    c.circle(w - 58, H - 32, 16, "none" if not inv else "none", ink, 1.2)
    c.spath(f"M{w-65},{H-25} L{w-51},{H-39} M{w-60},{H-39} H{w-51} V{H-30}", ink, 1.4)
    return c.render()


def more():
    rowh = 62
    H = 70 + len(MORE) * rowh
    c = C(W, H, "More shipped systems: " + "; ".join(f"{a} ({b}, {s})" for a, b, s in MORE))
    c.text(40, 36, "ALSO SHIPPED", 10.5, GL, track=.2)
    c.text(W - 40, 36, f"{len(MORE)} SYSTEMS", 10.5, GL, track=.2, anchor="end")
    for i, (a, b, s) in enumerate(MORE):
        y = 70 + i * rowh
        c.rect(40, y, W - 80, 1, LN)
        c.text(40, y + 40, f"{i+6:02d}", 11, GM)
        c.text(86, y + 42, a, 30, WH, SERIF)
        c.text(400, y + 30, b.upper(), 10, GL, track=.12)
        c.text(400, y + 47, s, 12, GM)
    return c.render()


def newrow(rows, linked):
    H = len(rows) * 62 + 2
    c = C(W, H, "; ".join(r[1] for r in rows))
    for k, (num, label) in enumerate(rows):
        y = k * 62
        c.rect(40, y, W - 80, 1, LN)
        c.text(40, y + 40, f"{num:02d}", 11, GM)
        c.text(86, y + 42, label, 30, WH, SERIF)
        if linked: c.circle(W - 60, y + 32, 16, "none", WH, 1.2); c.spath(f"M{W-67},{y+39} L{W-53},{y+25} M{W-62},{y+25} H{W-53} V{y+34}", WH, 1.4)
    c.rect(40, H - 1, W - 80, 1, LN) if linked else None
    return c.render()


# ------------------------------------------------------------------ connect + footer
def connect_hero():
    H = 380
    c = C(W, H, "Let's build something intelligent. Open to roles and contracts. Lahore, Pakistan, remote.")
    c.text(36, 120, "Let’s build", 120, WH, SERIF, track=-.02)
    c.text(36, 215, "something", 110, WH, SERIF, track=-.02)
    c.text(36, 310, "intelligent.", 90, GM, SERIF, track=-.01)
    c.text(W - 40, 330, "OPEN TO ROLES AND CONTRACTS", 10.5, GL, track=.18, anchor="end")
    c.text(W - 40, 348, "LAHORE, PK — REMOTE", 10.5, GL, track=.18, anchor="end")
    return c.render()


def connect(i, label, sub, slug, w, inv):
    H = 150
    bg, ink, subc = (WH, BK, GD) if inv else (BK, WH, GL)
    c = C(w, H, f"{label}: {sub}", bg=bg)
    c.frame(0, 0, w, H, LW if inv else LN, 0, 1)
    if slug: brand(c, slug, 30, 26, 44, ink)
    else: c.text(30, 70, "in", 52, ink, SERIF)
    c.circle(w - 46, 48, 16, "none", ink, 1.2); c.spath(f"M{w-53},55 L{w-39},41 M{w-48},41 H{w-39} V50", ink, 1.4)
    c.text(30, 112, label, 34, ink, SERIF)
    s = 10.5
    while MONO.width(sub, s) > w - 60 and s > 8: s -= .5
    c.text(30, 134, sub, s, subc)
    return c.render()


TICK = ["PYTORCH", "LANGGRAPH", "RAG", "FASTAPI", "YOLO", "TENSORFLOW", "DOCKER", "POSTGRESQL", "MLFLOW", "OPENCV", "LANGCHAIN", "HUGGING FACE", "PGVECTOR", "REDIS"]


def footer():
    H = 150
    c = C(W, H, "AI/ML systems, RAG, agents, vision. © 2026 Abdullah Imran.")
    c.rect(0, 20, W, 48, WH)
    c.text(W / 2, 50, "  /  ".join(TICK[:6]), 12.5, BK, track=.14, anchor="middle")
    c.text(40, 112, "© 2026 ABDULLAH IMRAN", 10.5, GL, track=.18)
    c.text(W - 40, 112, "AI/ML SYSTEMS · RAG · AGENTS · VISION", 10.5, GL, track=.18, anchor="end")
    c.rect(40, 128, W - 80, 1, LN)
    return c.render()


def audit(svg, name):
    for m in re.findall(r'(?:fill|stroke)="([^"]+)"', svg):
        assert m == "none" or m.upper() in {p.upper() for p in PALETTE}, f"{name}: {m}"
    for b in ("opacity", "<style", "gradient", "<filter", "<text", "<image", "<animate"):
        assert b not in svg, f"{name}: {b}"



def neofetch():
    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent))
    from portrait import ascii_rows
    art = ascii_rows()
    SZ, LH, ADV = 11, 15, 11 * .6
    L = [("title", "abdullah@imran", ""),
         ("kv", "Role.Primary", "AI/ML Engineer"),
         ("kv", "Role.Also", "Data Scientist"),
         ("kv", "Role.Focus", "Computer Vision & GenAI"),
         ("kv", "Location", "Lahore, Pakistan (remote)"),
         ("kv", "Systems.Built", "16 AI/ML projects"),
         ("gap",), ("sec", "Stack"),
         ("kv", "Languages.Programming", "Python, SQL, TypeScript, JS"),
         ("kv", "ML.Frameworks", "PyTorch, TensorFlow, Scikit-learn"),
         ("kv", "GenAI.Frameworks", "LangChain, LangGraph, LlamaIndex"),
         ("kv", "Retrieval", "RAG, FAISS, ChromaDB, pgvector"),
         ("kv", "Vision", "OpenCV, YOLO, ONNX, ByteTrack"),
         ("kv", "Backend", "FastAPI, Django, Flask"),
         ("kv", "Databases", "PostgreSQL, MongoDB, Redis"),
         ("kv", "MLOps", "Docker, MLflow, AWS, CI/CD"),
         ("kv", "Evaluation", "RAGAS, Langfuse, LLM-as-a-Judge"),
         ("gap",), ("sec", "Projects"),
         ("kv", "Project.01", "CareerOS AI"),
         ("kv", "Project.02", "HealMatrix AI"),
         ("kv", "Project.03", "Cheatify"),
         ("kv", "Project.04", "AgentFlow AI"),
         ("kv", "Project.05", "Research Forge AI"),
         ("gap",), ("sec", "Contact"),
         ("kv", "Email.Primary", "abdullahmran96@gmail.com"),
         ("kv", "Email.Alt", "abdullahmran.001@gmail.com"),
         ("kv", "LinkedIn", "abdullah-imran-211658230"),
         ("kv", "GitHub", "abdullahmran-101")]
    top = 74
    H = top + max(len(art), len(L)) * LH + 40
    c = C(W, H, "Terminal-style profile card for Abdullah Imran: AI/ML Engineer, Data Scientist, Computer Vision and Generative AI Developer in Lahore, Pakistan, with ASCII portrait, tech stack, projects and contact details.")
    c.text(40, 36, "README", 12, WH, track=.1)
    c.rect(32, 46, 84, 2, WH); c.rect(0, 47, W, 1, LN)
    c.frame(24, 62, W - 48, H - 62 - 20, LN, 14, 1, PN)
    ax, y0 = 52, top + 20
    for i, row in enumerate(art):
        if row.strip(): c.text(ax, y0 + i * LH, row, SZ, GL)
    ix, iw = 392, W - 52 - 392
    N = int(iw / ADV)
    y = y0 + 4
    for item in L:
        k = item[0]
        if k == "gap": y += LH; continue
        if k == "title":
            t = item[1] + " "; w = c.text(ix, y, t, SZ, WH); c.rect(ix + w + 2, y - 4, iw - w - 2, 1, GM)
        elif k == "sec":
            t = "- " + item[1] + " "; w = c.text(ix, y, t, SZ, WH); c.rect(ix + w + 2, y - 4, iw - w - 2, 1, GM)
        else:
            key, val = item[1] + ":", item[2]
            wk = c.text(ix, y, key, SZ, WH)
            wv = MONO.width(val, SZ)
            dots = max(2, int((iw - wk - wv - 2 * ADV) / ADV))
            c.text(ix + wk + ADV, y, "." * dots, SZ, GD)
            c.text(ix + iw, y, val, SZ, GL, anchor="end")
        y += LH
    return c.render()


def main():
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.svg"): f.unlink()
    cards = {"hero": neofetch(), "pill-linkedin": pill("LinkedIn", None, 190), "pill-github": pill("GitHub", "github", 180, True), "pill-email": pill("Email", "gmail", 164),
             "sec-about": section("01", "About", "who I am and what I build"), "about": about(),
             "sec-expertise": section("02", "Expertise", "nine areas · one stack"),
             "sec-projects": section("03", "Projects", "systems I have built"),
             "sec-analytics": section("04", "Analytics", "live from GitHub"),
             "sec-connect": section("05", "Contact", "open to roles and contracts"),
             "more": more(), "new-a": newrow([(14, NEW[0][0]), (15, NEW[1][0])], False), "new-b": newrow([(16, NEW[2][0])], True),
             "connect-hero": connect_hero(), "footer": footer()}
    for idx, title, kind, items in SKILLS: cards[f"skills-{idx}"] = skills(idx, title, kind, items)
    for r in range(0, len(REPOS), 2):
        ids = list(range(r, min(r + 2, len(REPOS))))
        w = 440 if len(ids) == 2 else 880
        H = repo_h(ids, w)
        for j, k in enumerate(ids): cards[f"repo-{k+1}"] = repo(k, w, H, (r // 2 + j) % 2 == 0)
    cards["connect-email"] = connect(0, "Email", "abdullahmran96@gmail.com", "gmail", 293, True)
    cards["connect-linkedin"] = connect(1, "LinkedIn", "abdullah-imran-211658230", None, 293, False)
    cards["connect-github"] = connect(2, "GitHub", USER, "github", 294, False)
    for name, svg in cards.items():
        audit(svg, name); (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")

    img = lambda name, alt, w=100: f'<img src="assets/{name}.svg" alt="{alt}" width="{w}%">'
    a = lambda href, inner: f'<a href="{href}">{inner}</a>'
    q = f"username={USER}"
    pal = "bg_color=0A0A0A&title_color=FFFFFF&icon_color=FFFFFF&text_color=A8A8A8&border_color=2C2C2C&hide_border=false"
    L = ['<div align="center">', "", a(f"https://github.com/{USER}", img("hero", "Terminal-style card: Abdullah Imran, AI/ML Engineer, Data Scientist, Computer Vision and Generative AI Developer, Lahore, Pakistan.")), "",
         '<img src="https://readme-typing-svg.demolab.com?font=IBM+Plex+Mono&weight=500&size=20&duration=3200&pause=900&color=FFFFFF&center=true&vCenter=true&width=720&height=44&lines=AI%2FML+Engineering;Data+Science+%26+Predictive+Analytics;Computer+Vision;Generative+AI+%26+RAG+Systems" alt="Animated headline: AI/ML Engineering, Data Science, Computer Vision, Generative AI">', "",
         a("https://www.linkedin.com/in/abdullah-imran-211658230", '<img src="assets/pill-linkedin.svg" alt="LinkedIn" height="52">') + "&nbsp;&nbsp;"
         + a(f"https://github.com/{USER}", '<img src="assets/pill-github.svg" alt="GitHub" height="52">') + "&nbsp;&nbsp;"
         + a("mailto:abdullahmran96@gmail.com", '<img src="assets/pill-email.svg" alt="Email" height="52">'), "",
         img("sec-about", "01 About"), img("about", "About Abdullah Imran"), "", img("sec-expertise", "02 Expertise"), ""]
    for idx, title, kind, items in SKILLS: L += [img(f"skills-{idx}", f"{title}: " + ", ".join(i for i, _ in items)), ""]
    L += [img("sec-projects", "03 Projects"), ""]
    for r in range(0, len(REPOS), 2):
        ids = list(range(r, min(r + 2, len(REPOS))))
        L.append("".join(a(REPOS[k][4], img(f"repo-{k+1}", REPOS[k][0], 50 if len(ids) == 2 else 100)) for k in ids))
    L += ["", img("more", "Also shipped"), img("new-a", f"{NEW[0][0]}; {NEW[1][0]}"), a(NEW[2][1], img("new-b", NEW[2][0])), "",
          img("sec-analytics", "04 Analytics"), "",
          f'<img src="https://github-readme-stats.vercel.app/api?{q}&show_icons=true&{pal}&rank_icon=github" alt="GitHub stats for {USER}" width="49%">'
          f'<img src="https://github-readme-stats.vercel.app/api/top-langs/?{q}&layout=compact&{pal}" alt="Most used languages" width="49%">', "",
          f'<img src="https://streak-stats.demolab.com?user={USER}&background=0A0A0A&ring=FFFFFF&fire=FFFFFF&currStreakLabel=FFFFFF&currStreakNum=FFFFFF&sideLabels=A8A8A8&sideNums=FFFFFF&dates=6B6B6B&stroke=2C2C2C&border=2C2C2C" alt="GitHub streak stats" width="98%">', "",
          f'<img src="https://github-readme-activity-graph.vercel.app/graph?{q}&bg_color=0A0A0A&color=A8A8A8&line=FFFFFF&point=FFFFFF&area=true&area_color=FFFFFF&title_color=FFFFFF&hide_border=true&radius=0" alt="Contribution activity graph" width="98%">', "",
          img("sec-connect", "05 Contact"), img("connect-hero", "Let's build something intelligent."), "",
          a("mailto:abdullahmran96@gmail.com", img("connect-email", "Email: abdullahmran96@gmail.com", 33.3)) + a("https://www.linkedin.com/in/abdullah-imran-211658230", img("connect-linkedin", "LinkedIn: Abdullah Imran", 33.3))
          + a(f"https://github.com/{USER}", img("connect-github", f"GitHub: {USER}", 33.3)), "", img("footer", "AI/ML systems, RAG, agents, vision"), "", "</div>", ""]
    (ROOT / "README.md").write_text("\n".join(L), encoding="utf-8")
    print("cards:", len(cards))


main()
