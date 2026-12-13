#!/usr/bin/env python3
"""Builds the profile README assets (static SVG, outlined text) and README.md.
Palette (strict): black #080808, crimson #DC143C, white #FFFFFF, grey #A0A0A0.  Needs: pip install fonttools"""
import math, re, textwrap
from pathlib import Path
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
OUT, ICONS, FD = ROOT / "assets", ROOT / "icons", ROOT / "fonts"
K, R, W, G = "#080808", "#DC143C", "#FFFFFF", "#A0A0A0"
PALETTE = {K, R, W, G}
USER = "abdullahmran-101"


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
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
        return pen.getCommands(), cx - x


MONO = Face(FD / "IBMPlexMono-Regular.ttf")
SERIF = Face(FD / "InstrumentSerif-Regular.ttf")


class C:
    def __init__(s, w, h, label, bg=True):
        s.w, s.h, s.label, s.p = w, h, label, []
        if bg: s.rect(0, 0, w, h, K)
    def rect(s, x, y, w, h, fill, r=0):
        s.p.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}"' + (f' rx="{n(r)}"' if r else "") + f' fill="{fill}"/>')
    def frame(s, x, y, w, h, stroke=R, r=0, sw=1):
        s.p.append(f'<rect x="{n(x+sw/2)}" y="{n(y+sw/2)}" width="{n(w-sw)}" height="{n(h-sw)}"' + (f' rx="{n(r)}"' if r else "") + f' fill="none" stroke="{stroke}" stroke-width="{n(sw)}"/>')
    def circle(s, cx, cy, r, fill="none", stroke=None, sw=1):
        s.p.append(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke else "") + "/>")
    def line(s, x1, y1, x2, y2, stroke, sw=1):
        s.p.append(f'<line x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}" stroke="{stroke}" stroke-width="{n(sw)}"/>')
    def stroke_path(s, d, stroke, sw=1.5):
        s.p.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{n(sw)}" stroke-linecap="round" stroke-linejoin="round"/>')
    def fill_path(s, d, fill, tf=None):
        s.p.append(f'<path' + (f' transform="{tf}"' if tf else "") + f' d="{d}" fill="{fill}"/>')
    def text(s, x, y, t, size, fill, face=MONO, track=0, anchor="start"):
        w = face.width(t, size, track)
        if anchor == "end": x -= w
        elif anchor == "middle": x -= w / 2
        d, adv = face.path(t, size, x, y, track)
        if d: s.fill_path(d, fill)
        return w
    def render(s):
        lab = s.label.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{lab}">'
                f'<title>{lab}</title>' + "".join(s.p) + "</svg>")


def icon_d(slug):
    m = re.search(r'<path d="([^"]+)"', (ICONS / f"{slug}.svg").read_text())
    return m.group(1)


def brand(c, slug, x, y, size, fill=W):
    c.fill_path(icon_d(slug), fill, f"translate({n(x)} {n(y)}) scale({n(size/24)})")


def neutral(c, x, y, size):
    cx, cy = x + size / 2, y + size / 2
    c.circle(cx, cy, size * .42, "none", R, 1.4)
    c.circle(cx, cy, size * .12, R)
    c.line(cx + size * .42, cy, x + size, cy, R, 1.4)


# --------------------------------------------------------------- banner
def banner():
    Wd, H = 880, 320
    c = C(Wd, H, "Abdullah Imran. AI/ML Engineer, Data Scientist, Computer Vision and Generative AI Developer. Lahore, Pakistan.")
    c.frame(8, 8, Wd - 16, H - 16, R, 0, 1)
    for (x, y, dx, dy) in ((8, 8, 1, 1), (Wd - 8, 8, -1, 1), (8, H - 8, 1, -1), (Wd - 8, H - 8, -1, -1)):
        c.line(x, y, x + dx * 22, y, R, 3); c.line(x, y, x, y + dy * 22, R, 3)
    c.text(44, 62, "AI/ML ENGINEER  ·  DATA SCIENTIST", 12, R, track=0.12)
    c.text(44, 150, "Abdullah", 78, W, SERIF)
    c.text(44, 222, "Imran", 78, W, SERIF)
    c.text(44, 262, "AI/ML Engineer | Data Scientist", 16, W)
    c.text(44, 284, "Computer Vision & Generative AI Developer", 13, G)
    # network
    layers = [(560, 4), (650, 6), (740, 6), (820, 3)]
    ys = lambda cnt: [58 + (H - 116) * (i + .5) / cnt for i in range(cnt)]
    pts = [[(x, y) for y in ys(cnt)] for x, cnt in layers]
    hi = [(0, 1), (1, 2), (2, 4), (3, 1)]
    for a, b in zip(pts, pts[1:]):
        for (x1, y1) in a:
            for (x2, y2) in b:
                c.line(x1, y1, x2, y2, G, 0.4)
    hp = [pts[l][i] for l, i in hi]
    for p, q in zip(hp, hp[1:]):
        c.line(p[0], p[1], q[0], q[1], R, 2)
    for li, layer in enumerate(pts):
        for i, (x, y) in enumerate(layer):
            on = (li, i) in hi
            c.circle(x, y, 7 if on else 5, R if on else K, R, 1.5)
    for x, lab in zip([l[0] for l in layers], ("input", "embed", "reason", "output")):
        c.text(x, H - 30, lab, 10, G, anchor="middle")
    return c.render()


def badge(label, slug, w):
    c = C(w, 44, label)
    c.frame(1, 1, w - 2, 42, R, 6, 1)
    x = 16
    if slug: brand(c, slug, x, 12, 20, W); x += 30
    else: c.text(x, 28, "in", 14, W); x += 28
    c.text(x, 27, label, 13, W)
    return c.render()


def section(idx, title, caption):
    c = C(880, 84, f"{idx} {title}")
    c.text(8, 20, idx, 12, R, track=0.1)
    c.text(8, 68, title, 40, W, SERIF)
    c.text(872, 64, caption, 12, G, anchor="end")
    c.rect(8, 79, 880 - 16, 1, R)
    c.rect(8, 77, 56, 4, R)
    return c.render()


# --------------------------------------------------------------- skills
def cat_icon(c, kind, x, y, s=26):
    sw = 1.6
    if kind == "ml":
        for (px, py) in ((3, 20), (8, 14), (13, 17), (19, 8), (23, 4)): c.circle(x + px, y + py, 1.8, R)
        c.stroke_path(f"M{x+2},{y+21} L{x+24},{y+3}", R, sw)
    elif kind == "genai":
        c.stroke_path(f"M{x+13},{y+1} L{x+16},{y+10} L{x+25},{y+13} L{x+16},{y+16} L{x+13},{y+25} L{x+10},{y+16} L{x+1},{y+13} L{x+10},{y+10} Z", R, sw)
    elif kind == "rag":
        c.stroke_path(f"M{x+2},{y+4} H{x+16} M{x+2},{y+11} H{x+13} M{x+2},{y+18} H{x+16}", R, sw)
        c.circle(x + 19, y + 17, 4.5, "none", R, sw); c.line(x + 22.5, y + 20.5, x + 25, y + 23, R, sw)
    elif kind == "eval":
        for i, h in enumerate((8, 14, 11, 19)): c.rect(x + 2 + i * 6, y + 24 - h, 4, h, R)
    elif kind == "cv":
        c.stroke_path(f"M{x+1},{y+13} Q{x+13},{y+1} {x+25},{y+13} Q{x+13},{y+25} {x+1},{y+13} Z", R, sw); c.circle(x + 13, y + 13, 4, R)
    elif kind == "api":
        c.stroke_path(f"M{x+8},{y+5} L{x+2},{y+13} L{x+8},{y+21} M{x+18},{y+5} L{x+24},{y+13} L{x+18},{y+21} M{x+15},{y+3} L{x+11},{y+23}", R, sw)
    elif kind == "db":
        c.stroke_path(f"M{x+3},{y+6} A10,4 0 0 1 {x+23},{y+6} A10,4 0 0 1 {x+3},{y+6} V{y+20} A10,4 0 0 0 {x+23},{y+20} V{y+6} M{x+3},{y+13} A10,4 0 0 0 {x+23},{y+13}", R, sw)
    elif kind == "ops":
        c.stroke_path(f"M{x+22},{y+10} A9,9 0 1 0 {x+22},{y+17} M{x+22},{y+3} V{y+10} H{x+15}", R, sw)
    else:  # code
        c.text(x, y + 20, "{ }", 18, R)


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


def skills(idx, title, kind, items):
    cols, tw, th, gap, pad = 4, 203, 46, 12, 18
    rows = math.ceil(len(items) / cols)
    H = 20 + 54 + rows * (th + gap) + 8
    c = C(880, H, f"{title}: " + ", ".join(i for i, _ in items))
    c.frame(8, 4, 864, H - 8, R, 8, 1)
    cat_icon(c, kind, 28, 24)
    c.text(66, 42, title, 22, W, SERIF)
    c.text(852, 41, f"{idx} / 09", 11, R, anchor="end", track=0.08)
    c.rect(28, 64, 824, 1, R)
    for i, (name, slug) in enumerate(items):
        x = 28 + (i % cols) * ((824 - (cols - 1) * gap) / cols + gap)
        y = 78 + (i // cols) * (th + gap)
        w = (824 - (cols - 1) * gap) / cols
        c.frame(x, y, w, th, G, 6, 1)
        if slug: brand(c, slug, x + 14, y + 13, 20)
        else: neutral(c, x + 14, y + 13, 20)
        size = 12
        while MONO.width(name, size) > w - 62 and size > 9: size -= .5
        c.text(x + 44, y + 28, name, size, W)
    return c.render()


# --------------------------------------------------------------- about
def about():
    H = 330
    c = C(880, H, "About Abdullah Imran: AI/ML engineer and data scientist building practical, scalable, intelligent applications.")
    c.frame(8, 4, 864, H - 8, R, 8, 1)
    paras = ["I'm an AI/ML engineer and data scientist who builds intelligent, data-driven applications and takes them from notebook to a working service. My work spans retrieval-augmented generation, agentic workflows, computer vision and the backend systems that serve them.",
             "I care about systems that are measurable: grounded answers, evaluated models and APIs that hold up outside the demo. Based in Lahore, Pakistan · working remotely."]
    y = 52
    for k, p in enumerate(paras):
        for ln in textwrap.wrap(p, 52):
            c.text(32, y, ln, 14, W if k == 0 else G); y += 24
        y += 14
    c.rect(520, 28, 1, H - 56, R)
    c.text(548, 50, "FOCUS", 11, R, track=0.14)
    foc = ["Machine learning & statistical modeling", "Data science & predictive analytics", "Deep learning & computer vision", "Generative AI & LLM engineering",
           "RAG & agentic AI systems", "Backend engineering & REST APIs", "Evaluation, deployment & MLOps"]
    for i, f in enumerate(foc):
        yy = 84 + i * 32
        c.rect(548, yy - 8, 8, 8, R)
        c.text(568, yy, f, 12.5, W)
    return c.render()


# --------------------------------------------------------------- projects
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
    dl = textwrap.wrap(desc, int((w - 56) // 7.8))
    rows, cur, cw = [], [], 0
    for t in tags:
        tw = MONO.width(t, 11) + 20
        if cw + tw > w - 56 and cur: rows.append(cur); cur, cw = [], 0
        cur.append((t, tw)); cw += tw + 8
    rows.append(cur)
    return dl, rows


def repo_h(idxs, w):
    return max(34 + 20 + 16 + 40 + len(repo_lines(i, w)[0]) * 22 + 14 + len(repo_lines(i, w)[1]) * 32 + 14 + 40 for i in idxs)


def repo(i, w, H):
    name, dom, desc, tags, url = REPOS[i]
    dl, rows = repo_lines(i, w)
    c = C(w, H, f"{name} ({dom}): {desc} Stack: {', '.join(tags)}.")
    c.frame(8, 4, w - 16, H - 8, R, 8, 1)
    c.rect(8 + 0, 4, 6, H - 8, R) if False else None
    x, y = 28, 40
    c.text(x, y, dom.upper(), 10.5, R, track=0.1)
    c.text(w - 28, y, f"{i+1:02d}", 11, G, anchor="end")
    y += 38
    c.text(x, y, name, 30, W, SERIF)
    y += 28
    for ln in dl:
        c.text(x, y, ln, 13, G); y += 22
    y += 8
    for row in rows:
        tx = x
        for t, tw in row:
            c.frame(tx, y - 14, tw, 24, R, 12, 1)
            c.text(tx + 10, y + 3, t, 11, W)
            tx += tw + 8
        y += 32
    c.rect(x, H - 52, w - 56, 1, R)
    c.text(x, H - 24, "View repository", 12.5, W)
    c.text(w - 28, H - 24, "↗", 15, R, anchor="end")
    return c.render()


def more():
    H = 70 + len(MORE) * 30 + 16
    c = C(880, H, "More shipped systems: " + "; ".join(f"{a} ({b}, {s})" for a, b, s in MORE))
    c.frame(8, 4, 864, H - 8, R, 8, 1)
    c.text(28, 40, "MORE SYSTEMS", 11, R, track=0.14)
    c.text(852, 40, f"{len(MORE)} shipped", 11, G, anchor="end")
    c.rect(28, 54, 824, 1, R)
    for i, (a, b, s) in enumerate(MORE):
        y = 86 + i * 30
        c.rect(28, y - 8, 8, 8, R)
        c.text(50, y, a, 13.5, W); c.text(230, y, b, 12, G); c.text(470, y, s, 12, G)
    return c.render()


def newtile(label, w, linked):
    c = C(w, 64, label)
    c.frame(8, 4, w - 16, 56, R, 8, 1)
    c.rect(8, 4, 6, 56, R)
    size = 13.5
    while MONO.width(label, size) > w - 90 and size > 9: size -= .5
    c.text(30, 38, label, size, W)
    if linked: c.text(w - 26, 39, "↗", 15, R, anchor="end")
    return c.render()


def connect(i, label, sub, slug, w):
    c = C(w, 76, f"{label}: {sub}")
    c.frame(8, 4, w - 16, 68, R, 8, 1)
    if slug: brand(c, slug, 28, 26, 24, W if i else R)
    else: c.text(28, 48, "in", 22, R)
    c.text(66, 36, label, 15, W)
    s = 10.5
    while MONO.width(sub, s) > w - 66 - 50 and s > 8: s -= .5
    c.text(66, 55, sub, s, G)
    c.text(w - 28, 44, "↗", 16, R, anchor="end")
    return c.render()


def footer():
    c = C(880, 56, "ai/ml systems, rag, agents, vision")
    c.rect(8, 10, 864, 1, R)
    c.rect(8, 8, 56, 4, R)
    c.text(440, 40, "AI/ML SYSTEMS  ·  RAG  ·  AGENTS  ·  VISION", 11, G, anchor="middle", track=0.16)
    return c.render()


def audit(svg, name):
    for m in re.findall(r'(?:fill|stroke)="([^"]+)"', svg):
        assert m == "none" or m.upper() in {p.upper() for p in PALETTE}, f"{name}: {m}"
    for b in ("opacity", "<style", "gradient", "<filter", "<text", "<image", "<animate"):
        assert b not in svg, f"{name}: {b}"


def main():
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.svg"): f.unlink()
    cards = {"banner": banner(), "badge-linkedin": badge("LinkedIn", None, 150), "badge-github": badge("GitHub", "github", 140), "badge-email": badge("Email", "gmail", 124),
             "sec-about": section("01", "About", "who I am and what I build"), "about": about(),
             "sec-expertise": section("02", "Technical Expertise", "nine areas · one stack"),
             "sec-projects": section("03", "Projects", "systems I have built"),
             "sec-analytics": section("04", "GitHub Analytics", "live from GitHub"),
             "sec-connect": section("05", "Connect With Me", "open to roles and contracts"),
             "more": more(), "footer": footer()}
    for idx, title, kind, items in SKILLS:
        cards[f"skills-{idx}"] = skills(idx, title, kind, items)
    for r in range(0, len(REPOS), 2):
        ids = list(range(r, min(r + 2, len(REPOS))))
        w = 440 if len(ids) == 2 else 880
        H = repo_h(ids, w)
        for k in ids: cards[f"repo-{k+1}"] = repo(k, w, H)
    for k, (lab, url) in enumerate(NEW):
        cards[f"new-{k+1}"] = newtile(lab, 440 if k < 2 else 880, bool(url))
    cards["connect-email"] = connect(0, "Email", "abdullahmran96@gmail.com", "gmail", 293)
    cards["connect-linkedin"] = connect(1, "LinkedIn", "abdullah-imran-211658230", None, 293)
    cards["connect-github"] = connect(2, "GitHub", USER, "github", 294)
    for name, svg in cards.items():
        audit(svg, name); (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")

    img = lambda name, alt, w=100: f'<img src="assets/{name}.svg" alt="{alt}" width="{w}%">'
    a = lambda href, inner: f'<a href="{href}">{inner}</a>'
    q = f"username={USER}"
    pal = "bg_color=080808&title_color=DC143C&icon_color=DC143C&text_color=FFFFFF&border_color=DC143C&hide_border=false"
    L = ['<div align="center">', "", a(f"https://github.com/{USER}", img("banner", "Abdullah Imran. AI/ML Engineer, Data Scientist, Computer Vision and Generative AI Developer.")), "",
         f'<img src="https://readme-typing-svg.demolab.com?font=IBM+Plex+Mono&weight=500&size=20&duration=3200&pause=900&color=DC143C&center=true&vCenter=true&width=720&height=44&lines=AI%2FML+Engineering;Data+Science+%26+Predictive+Analytics;Computer+Vision;Generative+AI+%26+RAG+Systems" alt="Animated headline: AI/ML Engineering, Data Science, Computer Vision, Generative AI">', "",
         a("https://www.linkedin.com/in/abdullah-imran-211658230", f'<img src="assets/badge-linkedin.svg" alt="LinkedIn" height="44">') + "&nbsp;"
         + a(f"https://github.com/{USER}", f'<img src="assets/badge-github.svg" alt="GitHub" height="44">') + "&nbsp;"
         + a("mailto:abdullahmran96@gmail.com", f'<img src="assets/badge-email.svg" alt="Email" height="44">'), "",
         img("sec-about", "01 About"), "", img("about", "About Abdullah Imran"), "", img("sec-expertise", "02 Technical Expertise"), ""]
    for idx, title, kind, items in SKILLS:
        L += [img(f"skills-{idx}", f"{title}: " + ", ".join(i for i, _ in items)), ""]
    L += [img("sec-projects", "03 Projects"), ""]
    for r in range(0, len(REPOS), 2):
        ids = list(range(r, min(r + 2, len(REPOS))))
        L.append("".join(a(REPOS[k][4], img(f"repo-{k+1}", REPOS[k][0], 50 if len(ids) == 2 else 100)) for k in ids))
    L += ["", img("more", "More shipped systems"), "",
          img("new-1", NEW[0][0], 50) + img("new-2", NEW[1][0], 50), a(NEW[2][1], img("new-3", NEW[2][0], 100)), "",
          img("sec-analytics", "04 GitHub Analytics"), "",
          f'<img src="https://github-readme-stats.vercel.app/api?{q}&show_icons=true&{pal}&rank_icon=github" alt="GitHub stats for {USER}" width="49%">'
          f'<img src="https://github-readme-stats.vercel.app/api/top-langs/?{q}&layout=compact&{pal}" alt="Most used languages" width="49%">', "",
          f'<img src="https://streak-stats.demolab.com?user={USER}&background=080808&ring=DC143C&fire=DC143C&currStreakLabel=DC143C&currStreakNum=FFFFFF&sideLabels=FFFFFF&sideNums=FFFFFF&dates=A0A0A0&stroke=DC143C&border=DC143C" alt="GitHub streak stats" width="98%">', "",
          f'<img src="https://github-readme-activity-graph.vercel.app/graph?{q}&bg_color=080808&color=FFFFFF&line=DC143C&point=FFFFFF&area=true&area_color=DC143C&title_color=DC143C&hide_border=true&radius=0" alt="Contribution activity graph" width="98%">', "",
          img("sec-connect", "05 Connect With Me"), "",
          a("mailto:abdullahmran96@gmail.com", img("connect-email", "Email: abdullahmran96@gmail.com", 33.3)) + a("https://www.linkedin.com/in/abdullah-imran-211658230", img("connect-linkedin", "LinkedIn: Abdullah Imran", 33.3))
          + a(f"https://github.com/{USER}", img("connect-github", f"GitHub: {USER}", 33.3)), "", img("footer", "AI/ML systems, RAG, agents, vision"), "", "</div>", ""]
    (ROOT / "README.md").write_text("\n".join(L), encoding="utf-8")
    print("cards:", len(cards))


main()
