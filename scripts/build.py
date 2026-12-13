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
BK, PN, LN = "#0D1117", "#161B22", "#30363D"
KEY, VAL, TXT, DOT, GRN, RED, WH = "#F0883E", "#79C0FF", "#C9D1D9", "#6E7681", "#3FB950", "#F85149", "#FFFFFF"
BG2 = "#0D1117"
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
DISP = Face(FD / "Anton-Regular.ttf")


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
    def mark(s): return len(s.p)
    def reveal(s, start, t):
        s.p.insert(start, f'<g opacity="0"><animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur="0.05s" fill="freeze"/>')
        s.p.append("</g>")
    def blink(s, x, y, w, h, fill, begin=0):
        s.p.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"><animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.5;.5;.99;1" dur="1.1s" begin="{begin}s" repeatCount="indefinite"/></rect>')
    def render(s):
        lab = s.label.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{lab}"><title>{lab}</title>' + "".join(s.p) + "</svg>")


def icon_d(slug): return re.search(r'<path d="([^"]+)"', (ICONS / f"{slug}.svg").read_text()).group(1)
def brand(c, slug, x, y, size, fill=WH): c.fpath(icon_d(slug), fill, f"translate({n(x)} {n(y)}) scale({n(size/24)})")


def monogram(c, cx, cy, r, txt, ink=WH, ring=DOT):
    c.circle(cx, cy, r, "none", ring, 1.5)
    size = 30
    while SERIF.width(txt, size) > r * 1.5 and size > 9: size -= 1
    c.text(cx, cy + size * .28, txt, size, ink, SERIF, anchor="middle")



import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from portrait import ascii_rows

SZ, LH = 13, 20
ADV = SZ * .6

BRAND = {"scikitlearn": "F7931E", "pandas": "E70488", "numpy": "4DABCF", "langchain": "2BA89A", "langgraph": "5AC8B8", "googlegemini": "8E75B2", "claude": "D97757",
         "ollama": "E6EDF3", "pytorch": "EE4C2C", "tensorflow": "FF6F00", "keras": "E0313A", "huggingface": "FFD21E", "opencv": "7B61FF", "onnx": "3D8BFF", "yolo": "00D5E0",
         "fastapi": "009688", "django": "44B78B", "flask": "E6EDF3", "sqlalchemy": "D71F00", "celery": "5CB85C", "jsonwebtokens": "D63AFF", "pytest": "0A9EDC",
         "postgresql": "4169E1", "mysql": "5B9BD5", "sqlite": "44A8E0", "mongodb": "47A248", "redis": "FF4438", "mlflow": "0194E2", "docker": "2496ED",
         "githubactions": "2088FF", "git": "F05032", "github": "E6EDF3", "render": "46E3B7", "python": "FFD43B", "typescript": "3178C6", "javascript": "F7DF1E",
         "react": "61DAFB", "gmail": "EA4335"}
MONO_COL = {"OpenAI": "10A37F", "AWS": "FF9900", "XGBoost": "2E9BFF", "LlamaIndex": "C084FC", "ChromaDB": "FFB000", "Pinecone": "5B8CFF", "Weaviate": "61C554",
            "Langfuse": "F43F5E", "RAGAS": "22D3EE", "LoRA": "F472B6", "PEFT": "FB7185", "Fine-Tuning": "FBBF24", "RAG": "34D399", "Agentic RAG": "A78BFA",
            "FAISS": "60A5FA", "BM25": "F59E0B", "Reranking": "2DD4BF", "PCA": "F0883E", "Random Forest": "3FB950", "Feature Engineering": "79C0FF", "Predictive Modeling": "D2A8FF",
            "LLM-as-a-Judge": "FF7B72", "Precision@K": "56D364", "Recall@K": "FFA657", "MRR": "79C0FF", "NDCG": "D2A8FF", "ROC-AUC": "F778BA", "RF-DETR": "39D353",
            "MMPose": "FFA657", "DINOv2": "A5D6FF", "ByteTrack": "FF7B72", "WebSockets": "56D4DD", "OAuth2": "FFA657", "SQL": "79C0FF", "Query Optimization": "7EE787",
            "Model Deployment": "FFA657", "CI/CD": "2088FF"}
def col(h): return "#" + h.upper()


def audit(svg, name):
    for m in re.findall(r'(?:fill|stroke)="([^"]+)"', svg):
        assert m in ("none", "freeze") or re.fullmatch(r"#[0-9A-Fa-f]{6}", m), f"{name}: {m}"
    for b in ("<style", "gradient", "<filter", "<text", "<image", "<script", "fill-opacity", "stroke-opacity"):
        assert b not in svg, f"{name}: {b}"


class Term:
    """Terminal panel: rows of title / section / key-value / text."""
    def __init__(s, label, rows, x0=44, iw=None, art=None, tab=False, bottom=34, reveal=False):
        s.label, s.rows, s.x0, s.art, s.tab, s.reveal = label, rows, x0, art, tab, reveal
        s.iw = iw or (W - 2 * x0)
        s.top = 84 if tab else 40
        s.bottom = bottom
    def height_rows(s):
        h = 0
        for r in s.rows:
            if r[0] == "gap": h += LH * .8
            elif r[0] == "txt": h += LH * len(r[1])
            elif r[0] == "kv2": h += LH * (1 + len(r[3]))
            else: h += LH
        return h
    def render(s):
        art = s.art or []
        AL = 13
        H = s.top + max(s.height_rows(), len(art) * AL) + s.bottom
        c = C(W, H, s.label, bg=BG2)
        if s.tab:
            c.text(40, 36, "README", 13, WH, track=.08); c.rect(32, 47, 86, 2, KEY); c.rect(0, 48, W, 1, LN)
            c.frame(24, 62, W - 48, H - 62 - 16, LN, 14, 1, PN)
        else:
            c.frame(24, 14, W - 48, H - 28, LN, 14, 1, PN)
        ix, iw = s.x0, s.iw
        if art:
            for i, row in enumerate(art):
                m = c.mark()
                if row.strip(): c.text(44, s.top + 14 + i * AL, row, 11, TXT)
                if s.reveal: c.reveal(m, i * .07)
        y = s.top + 14
        ri = 0
        for r in s.rows:
            k = r[0]
            if k == "gap": y += LH * .8; continue
            m = c.mark(); ri += 1
            if k in ("title", "sec"):
                t = ("- " if k == "sec" else "") + r[1] + " "
                w = c.text(ix, y, t, SZ, KEY if k == "title" else WH)
                right = r[2] if len(r) > 2 else ""
                if right:
                    rw = c.text(ix + iw, y, right, SZ - 1, DOT, anchor="end"); c.rect(ix + w + 2, y - 4, iw - w - rw - 12, 1, DOT)
                else: c.rect(ix + w + 2, y - 4, iw - w - 2, 1, DOT)
            elif k in ("kv", "kv2"):
                key, val = r[1] + ":", r[2]
                kc = r[4] if k == "kv" and len(r) > 4 else KEY
                wk = c.text(ix, y, key, SZ, KEY)
                wv = MONO.width(val, SZ)
                dots = max(2, int((iw - wk - wv - 2 * ADV) / ADV))
                c.text(ix + wk + ADV, y, "." * dots, SZ, DOT)
                c.text(ix + iw, y, val, SZ, VAL, anchor="end")
                if k == "kv2":
                    for ln in r[3]:
                        y += LH; c.text(ix + 2 * ADV, y, ln, SZ - 1, DOT)
            elif k == "txt":
                for ln in r[1]:
                    c.text(ix, y, ln, SZ, r[2] if len(r) > 2 else TXT); y += LH
                y -= LH
            elif k == "prompt":
                c.text(ix, y, "$", SZ, GRN); c.blink(ix + ADV * 2, y - 11, ADV, 15, TXT)
            elif k == "link":
                wk = c.text(ix, y, r[1] + ":", SZ, KEY)
                val = r[2]; wv = MONO.width(val, SZ)
                dots = max(2, int((iw - wk - wv - 4 * ADV) / ADV))
                c.text(ix + wk + ADV, y, "." * dots, SZ, DOT)
                c.text(ix + iw - 20, y, val, SZ, VAL, anchor="end")
                ax_ = ix + iw - 14
                c.p.append(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;6 0;0 0" dur="1.2s" repeatCount="indefinite"/><path d="M{ax_},{y-9} L{ax_+6},{y-4} L{ax_},{y+1} M{ax_-8},{y-4} H{ax_+6}" fill="none" stroke="{KEY}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>')
            if s.reveal: c.reveal(m, .5 + ri * .13)
            y += LH
        return c.render()


def kvrow(k, v): return ("kv", k, v)


def profile():
    art = ascii_rows()
    rows = [("title", "abdullah@imran"), kvrow("Role", "AI/ML Engineer"), kvrow("Also", "Data Scientist"), kvrow("Focus", "Computer Vision & GenAI"),
            kvrow("Location", "Lahore, Pakistan"), kvrow("Mode", "Remote"), kvrow("Systems", "16 AI/ML projects"), ("gap",),
            ("sec", "Focus Areas"), kvrow("Core", "Machine Learning"), kvrow("Vision", "Deep Learning & CV"), kvrow("GenAI", "LLMs, RAG & Agents"),
            kvrow("Backend", "FastAPI, Django, REST"), kvrow("Ship", "Docker, MLflow, CI/CD"), kvrow("Measure", "RAGAS, Langfuse"), ("gap",),
            ("sec", "Contact"), kvrow("Email", "abdullahmran96@gmail.com"), kvrow("Email.Alt", "abdullahmran.001@gmail.com"),
            kvrow("LinkedIn", "abdullah-imran-211658230"), kvrow("GitHub", USER), ("gap",), ("prompt",)]
    ix = 44 + 50 * 6.6 + 34
    return Term("Terminal-style card for Abdullah Imran, AI/ML Engineer, Data Scientist, Computer Vision and Generative AI Developer in Lahore, Pakistan, with ASCII portrait, focus areas and contact details.",
                rows, x0=int(ix), iw=int(W - 44 - ix), art=art, tab=True, reveal=True).render()


def about():
    p = ("I build intelligent, data-driven applications and take them from notebook to a working service: retrieval-augmented generation, agentic workflows, "
         "computer vision and the backend systems that serve them. I care about systems that are measurable: grounded answers, evaluated models and APIs that hold up outside the demo.")
    lines = textwrap.wrap(p, int((W - 88) / ADV))
    rows = [("sec", "About", "who I am"), ("gap",), ("txt", lines, TXT)]
    return Term("About Abdullah Imran: an AI/ML engineer and data scientist building practical, scalable, intelligent applications.", rows).render()


MONO_MAP = {"XGBoost": "Xg", "PCA": "PCA", "Random Forest": "RF", "Feature Engineering": "FE", "Predictive Modeling": "PM", "LlamaIndex": "Li", "OpenAI": "Oa",
            "LoRA": "Lo", "PEFT": "Pe", "Fine-Tuning": "Ft", "RAG": "RAG", "Agentic RAG": "Ag", "FAISS": "Fa", "ChromaDB": "Ch", "Pinecone": "Pi", "Weaviate": "We",
            "BM25": "BM", "Reranking": "Rr", "RAGAS": "Rg", "Langfuse": "Lf", "LLM-as-a-Judge": "Lj", "Precision@K": "P@K", "Recall@K": "R@K", "MRR": "MRR", "NDCG": "NDCG",
            "ROC-AUC": "AUC", "RF-DETR": "RF", "MMPose": "MM", "DINOv2": "Dv2", "ByteTrack": "Bt", "WebSockets": "WS", "OAuth2": "OA2", "SQL": "SQL", "Query Optimization": "QO",
            "AWS": "AWS", "Model Deployment": "MD"}

SKILLS = [
    ("01", "Machine Learning", [("Scikit-learn", "scikitlearn"), ("XGBoost", None), ("Pandas", "pandas"), ("NumPy", "numpy"), ("PCA", None), ("Random Forest", None), ("Feature Engineering", None), ("Predictive Modeling", None)]),
    ("02", "Generative AI & LLM Engineering", [("LangChain", "langchain"), ("LangGraph", "langgraph"), ("LlamaIndex", None), ("OpenAI", None), ("Gemini", "googlegemini"), ("Claude", "claude"), ("Ollama", "ollama"), ("LoRA", None), ("PEFT", None), ("Fine-Tuning", None)]),
    ("03", "RAG & Agentic Systems", [("RAG", None), ("Agentic RAG", None), ("FAISS", None), ("ChromaDB", None), ("Pinecone", None), ("Weaviate", None), ("pgvector", "postgresql"), ("BM25", None), ("Reranking", None)]),
    ("04", "Model & LLM Evaluation", [("RAGAS", None), ("Langfuse", None), ("LLM-as-a-Judge", None), ("Precision@K", None), ("Recall@K", None), ("MRR", None), ("NDCG", None), ("ROC-AUC", None)]),
    ("05", "Deep Learning & Computer Vision", [("PyTorch", "pytorch"), ("TensorFlow", "tensorflow"), ("Keras", "keras"), ("Hugging Face", "huggingface"), ("OpenCV", "opencv"), ("YOLO", "yolo"), ("RF-DETR", None), ("ONNX", "onnx"), ("MMPose", None), ("DINOv2", None), ("ByteTrack", None)]),
    ("06", "Backend & API Development", [("FastAPI", "fastapi"), ("Django", "django"), ("Flask", "flask"), ("Django REST Framework", "django"), ("SQLAlchemy", "sqlalchemy"), ("Celery", "celery"), ("WebSockets", None), ("JWT", "jsonwebtokens"), ("OAuth2", None), ("Pytest", "pytest")]),
    ("07", "Databases & Data Management", [("PostgreSQL", "postgresql"), ("MySQL", "mysql"), ("SQLite", "sqlite"), ("MongoDB", "mongodb"), ("Redis", "redis"), ("SQL", None), ("Query Optimization", None)]),
    ("08", "MLOps, DevOps & Cloud", [("MLflow", "mlflow"), ("Docker", "docker"), ("CI/CD", "githubactions"), ("AWS", None), ("Git", "git"), ("GitHub", "github"), ("Render", "render"), ("Model Deployment", None)]),
    ("09", "Programming Languages", [("Python", "python"), ("SQL", None), ("TypeScript", "typescript"), ("JavaScript", "javascript"), ("React", "react")]),
]


def wrap_label(t, size, maxw):
    words, lines, cur = t.split(" "), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if MONO.width(trial, size) <= maxw or not cur: cur = trial
        else: lines.append(cur); cur = w_
    lines.append(cur)
    return lines


def skills(idx, title, items):
    cols, gap, pad = 5, 12, 44
    tw = (W - 2 * pad - (cols - 1) * gap) / cols
    th = 150
    rows = math.ceil(len(items) / cols)
    top = 64
    H = top + rows * (th + gap) - gap + 40
    c = C(W, H, f"{title}: " + ", ".join(i for i, _ in items), bg=BG2)
    c.frame(24, 14, W - 48, H - 28, LN, 14, 1, PN)
    t = f"- {title} "
    w = c.text(pad, 48, t, SZ + 1, WH)
    right = f"{len(items)} technologies"
    rw = c.text(W - pad, 48, right, SZ - 1, DOT, anchor="end")
    c.rect(pad + w + 2, 44, W - 2 * pad - w - rw - 14, 1, DOT)
    for i, (name, slug) in enumerate(items):
        x = pad + (i % cols) * (tw + gap)
        y = top + 8 + (i // cols) * (th + gap)
        c.frame(x, y, tw, th, LN, 12, 1, BG2)
        if slug: brand(c, slug, x + tw / 2 - 34, y + 20, 68, col(BRAND[slug]))
        else:
            cc = col(MONO_COL.get(name, "79C0FF"))
            monogram(c, x + tw / 2, y + 54, 35, MONO_MAP.get(name, name[:2]), cc, cc)
        lines = wrap_label(name, 12.5, tw - 16)
        ly = y + 122 if len(lines) == 1 else y + 116
        for k, ln in enumerate(lines):
            c.text(x + tw / 2, ly + k * 16, ln, 12.5, VAL, anchor="middle")
    return c.render()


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
FOOT = ("Footfall Counter — YOLO11 + ByteTrack", "https://github.com/abdullahmran-101/Footfall-Counter-YOLO11-ByteTrack-Based-People-Counting")
CHARS = int((W - 88) / ADV)


def repo(i):
    name, dom, desc, tags, url = REPOS[i]
    rows = [("sec", f"{i+1:02d} {name}", dom), ("gap",), kvrow("About", ""), ("txt", textwrap.wrap(desc, CHARS - 2), TXT),
            kvrow("Stack", ""), ("txt", textwrap.wrap(", ".join(tags), CHARS - 2), VAL), ("link", "Repo", "view repository")]
    # simplify: replace the empty about/stack kv rows with plain key lines
    rows[2] = ("txt", ["About:"], KEY); rows[4] = ("txt", ["Stack:"], KEY)
    return Term(f"{name} ({dom}): {desc} Stack: {', '.join(tags)}.", rows).render()


def more():
    rows = [("sec", "More Systems", f"{len(MORE)} shipped"), ("gap",)]
    for i, (a, b, d) in enumerate(MORE): rows.append(("kv2", f"{i+6:02d} {a}", b, [d]))
    rows += [("gap",), ("sec", "Also Built", "2 listed"), ("gap",)]
    rows += [("txt", ["14 Hygiene AI"], KEY), ("txt", ["15 Missing-Field Detection"], KEY)]
    return Term("More systems: " + "; ".join(f"{a} ({b}; {d})" for a, b, d in MORE) + "; Hygiene AI; Missing-Field Detection.", rows).render()


def foot():
    rows = [("sec", "16 " + FOOT[0], "repository"), ("gap",), ("link", "Repo", "open repository")]
    return Term(FOOT[0], rows).render()


def contact():
    rows = [("sec", "Contact", "open to roles & contracts"), ("gap",), kvrow("Email", "abdullahmran96@gmail.com"), kvrow("Email.Alt", "abdullahmran.001@gmail.com"),
            kvrow("LinkedIn", "abdullah-imran-211658230"), kvrow("GitHub", USER), kvrow("Location", "Lahore, Pakistan (remote)")]
    return Term("Contact: abdullahmran96@gmail.com, LinkedIn abdullah-imran-211658230, GitHub abdullahmran-101. Lahore, Pakistan, remote.", rows).render()


def pill(label, slug, w, bg, fg=WH):
    c = C(w, 52, label, bg=BG2)
    c.frame(1, 1, w - 2, 50, bg, 25, 1, bg)
    x = 26
    if slug: brand(c, slug, x, 14, 24, fg); x += 36
    else: c.text(x, 33, "in", 17, fg, SERIF); x += 28
    c.text(x, 31, label.upper(), 12.5, fg, track=.1)
    return c.render()


def banner(text, label):
    c = C(W, 64, label, bg=BG2)
    c.text(44, 40, "//", 15, KEY, MONO)
    w = 28 + c.text(72, 41, text.upper(), 24, WH, DISP, track=.04) + 12
    c.rect(44 + w + 2, 33, W - 88 - w - 2, 1, DOT)
    c.circle(44 + w + 2, 33.5, 3, KEY)
    c.p[-1] = c.p[-1].replace("/>", f'><animate attributeName="cx" values="{44+w+2};{W-44}" dur="3.2s" repeatCount="indefinite"/></circle>')
    return c.render()



def hdr(c, title, right, y=50, pad=44):
    """Display-font card heading with a rule and right-aligned note."""
    c.text(pad, y, "//", 15, KEY, MONO)
    w = c.text(pad + 28, y + 1, title.upper(), 24, WH, DISP, track=.04) + 28
    rw = c.text(W - pad, y - 2, right, SZ - 1, DOT, anchor="end")
    c.rect(pad + w + 12, y - 5, W - 2 * pad - w - rw - 28, 1, DOT)
    return c.p


def lum(hx):
    r, g, b = (int(hx[i:i + 2], 16) for i in (0, 2, 4))
    return (.299 * r + .587 * g + .114 * b) / 255


def badge(c, cx, y, name, slug, size=48):
    """App-icon style: solid rounded square in the brand colour with a contrasting glyph."""
    hx = BRAND[slug] if slug else MONO_COL.get(name, "79C0FF")
    ink = BK if lum(hx) > .62 else WH
    c.rect(cx - size / 2, y, size, size, col(hx), 12)
    if slug: brand(c, slug, cx - 14, y + size / 2 - 14, 28, ink)
    else:
        t = MONO_MAP.get(name, name[:2]); sz = 22
        while SERIF.width(t, sz) > size - 12 and sz > 9: sz -= 1
        c.text(cx, y + size / 2 + sz * .3, t, sz, ink, SERIF, anchor="middle")


def stack_card():
    BANDS = [SKILLS[0:3], SKILLS[3:6], SKILLS[6:9]]
    bh, top, pad = 112, 66, 44
    total = sum(len(x[2]) for x in SKILLS)
    H = top + len(BANDS) * bh + 24
    names = "; ".join(f"{t}: " + ", ".join(i for i, _ in it) for _, t, it in SKILLS)
    c = C(W, H, "Technical expertise, scrolling: " + names, bg=BG2)
    c.frame(24, 14, W - 48, H - 28, LN, 14, 1, PN)
    hdr(c, "Technical Expertise", f"9 areas · {total} technologies")
    clip_id = "clip"
    c.p.append(f'<defs><clipPath id="{clip_id}"><rect x="{pad}" y="{top}" width="{W-2*pad}" height="{len(BANDS)*bh}"/></clipPath></defs><g clip-path="url(#{clip_id})">')
    for bi, band in enumerate(BANDS):
        y0 = top + bi * bh
        c.rect(pad, y0 + bh - 1, W - 2 * pad, 1, LN)
        sub = C(10, 10, "x")
        x = 0
        for idx, title, items in band:
            lab = f"{idx} {title}".upper()
            lw = MONO.width(lab, 11, .08)
            sub.rect(x, y0 + 22, 1, 70, DOT)
            sub.text(x + 14, y0 + 20, lab, 11, KEY, track=.08)
            x += max(lw + 28, 60)
            for name, slug in items:
                iw_ = max(84, MONO.width(name, 11.5) + 22)
                cx = x + iw_ / 2
                badge(sub, cx, y0 + 32, name, slug)
                sub.text(cx, y0 + 100, name, 11.5, VAL, anchor="middle")
                x += iw_
            x += 26
        L = x
        grp = "".join(sub.p)
        d = L / 55
        vals = f"{pad} 0;{pad - L} 0" if bi % 2 == 0 else f"{pad - L} 0;{pad} 0"
        c.p.append(f'<defs><g id="b{bi}">{grp}</g></defs><g><animateTransform attributeName="transform" type="translate" values="{vals}" dur="{d:.1f}s" repeatCount="indefinite"/><use href="#b{bi}"/><use href="#b{bi}" x="{L:.1f}"/></g>')
    c.p.append("</g>")
    return c.render()


ALL_PROJECTS = [("CareerOS AI", REPOS[0][4]), ("HealMatrix AI", REPOS[1][4]), ("Cheatify", REPOS[2][4]), ("AgentFlow AI", REPOS[3][4]), ("Research Forge AI", REPOS[4][4]),
                ("VITA", None), ("IntelliFall AI", None), ("MalVision AI", None), ("Pocho AI", None), ("QuickByte AI", None), ("WhatsAgent AI", None),
                ("Quantifier AI", None), ("FraudShield AI", None), ("Hygiene AI", None), ("Missing-Field Detection", None), ("Footfall Counter — YOLO11 + ByteTrack", FOOT[1])]


def projects_card():
    pad, colw = 44, (W - 88) / 2
    rowh = 34
    nrows = math.ceil(len(ALL_PROJECTS) / 2)
    H = 110 + nrows * rowh + 30
    c = C(W, H, "Projects: " + "; ".join(n_ for n_, _ in ALL_PROJECTS), bg=BG2)
    c.frame(24, 14, W - 48, H - 28, LN, 14, 1, PN)
    c.text(pad, 52, "$", SZ + 1, GRN); c.text(pad + 22, 52, "ls ~/projects", SZ + 1, WH)
    c.blink(pad + 22 + MONO.width("ls ~/projects", SZ + 1) + 6, 40, ADV + 1, 16, TXT)
    c.text(W - pad, 52, f"{len(ALL_PROJECTS)} projects · orange = repo linked below", SZ - 1, DOT, anchor="end")
    c.rect(pad, 68, W - 2 * pad, 1, LN)
    for i, (name, url) in enumerate(ALL_PROJECTS):
        col_, row_ = i % 2, i // 2
        x = pad + col_ * colw
        y = 110 + row_ * rowh
        m = c.mark()
        c.text(x, y, f"{i+1:02d}", SZ + 1, DOT)
        nm = name
        sz = 19
        while DISP.width(nm, sz, .02) > colw - 60 and sz > 12: sz -= 1
        c.text(x + 34, y + 1, nm, sz, KEY if url else WH, DISP, track=.02)
        if url: c.text(x + colw - 24, y, "↗", SZ, VAL, MONO, anchor="end") if False else None
        c.reveal(m, .3 + i * .12)
    return c.render()


PIPE = [("Ingest", "pandas", None, "Pandas · PostgreSQL"), ("Train", "pytorch", None, "PyTorch · LoRA · PEFT"), ("Retrieve", None, "Fa", "FAISS · pgvector · BM25"),
        ("Evaluate", None, "Rg", "RAGAS · Langfuse"), ("Ship", "fastapi", None, "FastAPI · Docker · MLflow")]


def pipeline_card():
    H = 270
    c = C(W, H, "How I build: Ingest with Pandas and PostgreSQL, Train with PyTorch, LoRA and PEFT, Retrieve with FAISS, pgvector and BM25, Evaluate with RAGAS and Langfuse, Ship with FastAPI, Docker and MLflow.", bg=BG2)
    c.frame(24, 14, W - 48, H - 28, LN, 14, 1, PN)
    hdr(c, "How I Build", "notebook -> production")
    n_ = len(PIPE); gap = (W - 240) / (n_ - 1); y = 120
    for i in range(n_ - 1):
        x1, x2 = 120 + i * gap + 46, 120 + (i + 1) * gap - 46
        c.line(x1, y, x2, y, LN, 2)
        for k in range(2):
            c.p.append(f'<circle cx="{x1:.1f}" cy="{y}" r="3.5" fill="{KEY}"><animate attributeName="cx" values="{x1:.1f};{x2:.1f}" dur="2.4s" begin="{i*.5 + k*1.2:.1f}s" repeatCount="indefinite"/></circle>')
    for i, (title, slug, mono, stack) in enumerate(PIPE):
        cx = 120 + i * gap
        hx = BRAND[slug] if slug else {"Fa": "60A5FA", "Rg": "22D3EE"}[mono]
        c.p.append(f'<circle cx="{cx:.1f}" cy="{y}" r="32" fill="none" stroke="{col(hx)}" stroke-width="2"><animate attributeName="r" values="32;42;32" dur="2.4s" begin="{i*.5:.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.9;0;0.9" dur="2.4s" begin="{i*.5:.1f}s" repeatCount="indefinite"/></circle>')
        if slug: badge(c, cx, y - 28, title, slug, 56)
        else:
            c.rect(cx - 28, y - 28, 56, 56, col(hx), 14); c.text(cx, y + 9, mono, 24, BK, SERIF, anchor="middle")
        c.text(cx, y + 64, f"0{i+1} {title}".upper(), 17, KEY, DISP, track=.06, anchor="middle")
        for k, ln in enumerate(wrap_label(stack, 11.5, gap - 10)):
            c.text(cx, y + 84 + k * 16, ln, 11.5, VAL, anchor="middle")
    return c.render()


def main():
    OUT.mkdir(exist_ok=True)
    for f in OUT.glob("*.svg"):
        if f.name != "contributions.svg": f.unlink()
    cards = {"profile": profile(), "about": about(), "projects": projects_card(), "pipeline": pipeline_card(), "contact": contact(),
             "pill-linkedin": pill("LinkedIn", None, 190, "#0A66C2"), "pill-github": pill("GitHub", "github", 180, "#238636"), "pill-email": pill("Email", "gmail", 164, "#EA4335"),
             "h-analytics": banner("GitHub Analytics", "GitHub Analytics")}
    cards["stack"] = stack_card()
    for name, svg in cards.items():
        audit(svg, name); (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
    img = lambda name, alt, w=100: f'<img src="assets/{name}.svg" alt="{alt}" width="{w}%">'
    a = lambda href, inner: f'<a href="{href}">{inner}</a>'
    q = f"username={USER}"
    pal = "bg_color=0D1117&title_color=F0883E&icon_color=F0883E&text_color=79C0FF&border_color=30363D&hide_border=false"
    LI = "https://www.linkedin.com/in/abdullah-imran-211658230"
    L = ['<div align="center">', "",
         img("profile", "Terminal-style card: Abdullah Imran, AI/ML Engineer, Data Scientist, Computer Vision and Generative AI Developer, Lahore, Pakistan."), "",
         '<img src="https://readme-typing-svg.demolab.com?font=IBM+Plex+Mono&weight=500&size=20&duration=3200&pause=900&color=F0883E&center=true&vCenter=true&width=720&height=44&lines=AI%2FML+Engineering;Data+Science+%26+Predictive+Analytics;Computer+Vision;Generative+AI+%26+RAG+Systems" alt="Animated headline: AI/ML Engineering, Data Science, Computer Vision, Generative AI">', "",
         a(LI, '<img src="assets/pill-linkedin.svg" alt="LinkedIn" height="52">') + "&nbsp;&nbsp;" + a(f"https://github.com/{USER}", '<img src="assets/pill-github.svg" alt="GitHub" height="52">') + "&nbsp;&nbsp;"
         + a("mailto:abdullahmran96@gmail.com", '<img src="assets/pill-email.svg" alt="Email" height="52">'), "",
         img("about", "About Abdullah Imran"), "", img("stack", "Technical expertise: " + "; ".join(f"{t}: " + ", ".join(i for i, _ in it) for _, t, it in SKILLS)), ""]
    L += [img("pipeline", "How I build: Ingest with Pandas and PostgreSQL, Train with PyTorch, LoRA and PEFT, Retrieve with FAISS, pgvector and BM25, Evaluate with RAGAS and Langfuse, Ship with FastAPI, Docker and MLflow."), "",
          img("projects", "Projects: " + "; ".join(n_ for n_, _ in ALL_PROJECTS)), "",
          " &nbsp;·&nbsp; ".join(f'<a href="{u}">{n_}</a>' for n_, u in ALL_PROJECTS if u), "",
          img("h-analytics", "GitHub Analytics"), "",
          f'<img src="https://github-readme-stats.vercel.app/api?{q}&show_icons=true&{pal}" alt="GitHub stats for {USER}" width="49%">'
          f'<img src="https://github-readme-stats.vercel.app/api/top-langs/?{q}&layout=compact&{pal}" alt="Most used languages" width="49%">', "",
          f'<img src="https://streak-stats.demolab.com?user={USER}&background=0D1117&ring=F0883E&fire=F0883E&currStreakLabel=F0883E&currStreakNum=79C0FF&sideLabels=79C0FF&sideNums=79C0FF&dates=6E7681&stroke=30363D&border=30363D" alt="GitHub streak stats" width="98%">', "",
          img("contributions", "Contribution graph for abdullahmran-101, generated daily"), "",
          img("contact", "Contact details"), "",
          a(LI, '<img src="assets/pill-linkedin.svg" alt="LinkedIn" height="52">') + "&nbsp;&nbsp;" + a(f"https://github.com/{USER}", '<img src="assets/pill-github.svg" alt="GitHub" height="52">') + "&nbsp;&nbsp;"
          + a("mailto:abdullahmran96@gmail.com", '<img src="assets/pill-email.svg" alt="Email" height="52">'), "", "</div>", ""]
    (ROOT / "README.md").write_text("\n".join(L), encoding="utf-8")
    print("cards:", len(cards))


if __name__ == "__main__":
    main()
