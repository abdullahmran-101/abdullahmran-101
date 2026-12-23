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
TITLE = Face(FD / "GoogleSansFlex-SemiBold.ttf")
BODY = Face(FD / "Carlito-Regular.ttf")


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


def pill(label, slug, w, bg, fg=WH):
    c = C(w, 52, label, bg=BG2)
    c.frame(1, 1, w - 2, 50, bg, 25, 1, bg)
    x = 26
    if slug: brand(c, slug, x, 14, 24, fg); x += 36
    else: c.text(x, 33, "in", 17, fg, SERIF); x += 28
    c.text(x, 31, label.upper(), 12.5, fg, track=.1)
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


PAD = 56
MUTED = "#8B949E"


def fs(size):
    """Body type runs a step larger than the nominal size for readability."""
    return size * 1.18 if size < 20 else size


class Section(C):
    def text(s, x, y, t, size, fill, face=BODY, track=0, anchor="start"):
        return super().text(x, y, t, fs(size) if face is BODY else size, fill, face, track, anchor)


def card(h, label):
    return Section(W, h, label, bg=None)


def heading(c, num, title, note):
    c.text(PAD, 50, num, 12, KEY, track=.12)
    c.text(PAD, 88, title, 30, WH, TITLE)
    c.text(W - PAD, 86, note, 11.5, MUTED, anchor="end", track=.04)
    c.rect(PAD, 108, W - 2 * PAD, 1, LN)
    c.rect(PAD, 107, 40, 3, KEY)


def lines_of(t, size, maxw, face=BODY):
    out, cur = [], ""
    size = fs(size) if face is BODY else size
    for word in t.split():
        trial = (cur + " " + word).strip()
        if face.width(trial, size) <= maxw or not cur: cur = trial
        else: out.append(cur); cur = word
    return out + [cur]


def about_card():
    lead = "I take intelligent, data-driven applications from notebook to working service."
    cols = [("BUILD", "Retrieval-augmented generation, agentic workflows, computer vision and the backends that serve them."),
            ("MEASURE", "Grounded answers and evaluated models, so quality is a number you can check."),
            ("SHIP", "APIs that are containerised, tracked and built to hold up outside the demo.")]
    colw, gap = 232, (W - 2 * PAD - 3 * 232) / 2
    body = [lines_of(t, 12, colw) for _, t in cols]
    big = lines_of(lead, 22, W - 2 * PAD, TITLE)
    y0 = 148 + len(big) * 34 + 18
    c = card(y0 + 28 + max(map(len, body)) * 20 + 46, "About: " + lead + " " + " ".join(t for _, t in cols))
    heading(c, "01", "About", "WHO I AM")
    for i, ln in enumerate(big): c.text(PAD, 150 + i * 34, ln, 22, TXT, TITLE)
    for i, ((k, _), ls) in enumerate(zip(cols, body)):
        x = PAD + i * (colw + gap)
        c.rect(x, y0, colw, 1, LN)
        c.text(x, y0 + 26, k, 12, KEY, track=.14)
        for j, ln in enumerate(ls): c.text(x, y0 + 52 + j * 20, ln, 12, MUTED)
    return c


SHORT = ["Machine Learning", "Generative AI & LLMs", "RAG & Agents", "Evaluation", "Vision & Deep Learning", "Backend & APIs", "Data & Databases", "MLOps & Cloud", "Languages"]


def flow(names, size, maxw):
    """Wrap whole skill names into lines, separated by middots."""
    lines, cur = [], ""
    for name in names:
        trial = f"{cur}   \u00b7   {name}" if cur else name
        if BODY.width(trial, fs(size)) <= maxw or not cur: cur = trial
        else: lines.append(cur); cur = name
    return lines + [cur]


def stack_card():
    gap, size, lh = 18, 13, 27
    half = (W - 2 * PAD - gap) / 2
    widths = [half] * 8 + [W - 2 * PAD]
    texts = [flow([i for i, _ in items], size, w - 48) for (_, _, items), w in zip(SKILLS, widths)]
    rows = [range(r, min(r + 2, 9)) for r in range(0, 9, 2)]
    heights = [136 + max(len(texts[k]) for k in row) * lh for row in rows]
    c = card(132 + sum(heights) + gap * (len(rows) - 1) + 30, "Technical expertise. " + "; ".join(f"{t}: " + ", ".join(i for i, _ in it) for _, t, it in SKILLS))
    heading(c, "02", "Technical Expertise", "NINE DISCIPLINES")
    y = 132
    for row, th in zip(rows, heights):
        for col_i, k in enumerate(row):
            x, tw = PAD + col_i * (half + gap), widths[k]
            c.frame(x, y, tw, th, LN, 14, 1, BK)
            c.text(x + 24, y + 40, SHORT[k], 20, WH, TITLE)
            slugs = list(dict.fromkeys(sl for _, sl in SKILLS[k][2] if sl))[:6]
            if len(slugs) > 1:
                for j, sl in enumerate(slugs): brand(c, sl, x + 24 + j * 38, y + 62, 22, col(BRAND[sl]))
            elif SKILLS[k][0] == "03":      # retrieval: magnifier over documents
                c.spath(f"M{n(x+25)} {n(y+63)}h15v20h-15z M{n(x+29)} {n(y+69)}h7 M{n(x+29)} {n(y+74)}h7", KEY, 1.5)
                c.circle(x + 57, y + 71, 7.5, "none", KEY, 1.8)
                c.spath(f"M{n(x+63)} {n(y+77)}l6 6", KEY, 2)
            else:                           # evaluation: rising bars
                for j, h in enumerate((8, 13, 17, 22)): c.rect(x + 25 + j * 11, y + 84 - h, 6, h, KEY, 1.5)
            c.rect(x + 24, y + 104, tw - 48, 1, LN)
            for j, ln in enumerate(texts[k]): c.text(x + 24, y + 135 + j * lh, ln, size, TXT)
        y += th + gap
    return c


PIPE = [("Ingest", ["Pandas", "PostgreSQL"]), ("Train", ["PyTorch", "LoRA · PEFT"]), ("Retrieve", ["FAISS · BM25", "pgvector"]),
        ("Evaluate", ["RAGAS", "Langfuse"]), ("Ship", ["FastAPI · Docker", "MLflow"])]


def pipeline_card():
    c = card(268, "How I build: " + "; ".join(f"{t}: {', '.join(s)}" for t, s in PIPE))
    heading(c, "03", "How I Build", "NOTEBOOK TO PRODUCTION")
    step = (W - 2 * PAD) / 5
    xs = [PAD + step * i + step / 2 for i in range(5)]
    c.line(xs[0], 146, xs[-1], 146, LN, 1.5)
    c.p.append(f'<circle cx="{n(xs[0])}" cy="146" r="4" fill="{KEY}"><animate attributeName="cx" values="{n(xs[0])};{n(xs[-1])}" dur="6s" repeatCount="indefinite"/></circle>')
    for i, ((title, stack), x) in enumerate(zip(PIPE, xs)):
        c.circle(x, 146, 9, PN, KEY, 1.5)
        c.circle(x, 146, 3, KEY)
        c.text(x, 190, title, 19, WH, TITLE, anchor="middle")
        for j, ln in enumerate(stack): c.text(x, 214 + j * 18, ln, 11.5, MUTED, anchor="middle")
    return c


def contact_card():
    items = [("EMAIL", "abdullahmran96@gmail.com"), ("ALTERNATE", "abdullahmran.001@gmail.com"), ("LINKEDIN", "abdullah-imran-211658230"), ("GITHUB", USER)]
    c = card(300, "Contact: open to roles and contracts. " + ", ".join(v for _, v in items) + ". Lahore, Pakistan, remote.")
    heading(c, "05", "Let\u2019s work together", "OPEN TO ROLES & CONTRACTS")
    for i, (k, v) in enumerate(items):
        x, y = PAD + (i % 2) * 400, 146 + (i // 2) * 58
        c.text(x, y, k, 11, KEY, track=.14); c.text(x, y + 24, v, 13.5, TXT)
    c.text(PAD, 266, "Lahore, Pakistan  \u00b7  Working remotely", 11.5, MUTED)
    return c


def page(sections):
    """Stack the sections inside a single panel, divided only by space."""
    y, parts, labels = 14, [], []
    for c in sections:
        parts.append(f'<g transform="translate(0 {n(y)})">' + "".join(c.p) + "</g>")
        labels.append(c.label); y += c.h - 8
    out = C(W, y + 26, " ".join(labels), bg=BG2)
    out.frame(24, 14, W - 48, y, LN, 16, 1, PN)
    out.p += parts
    return out.render()


LINKEDIN = "M4 0h16a4 4 0 014 4v16a4 4 0 01-4 4H4a4 4 0 01-4-4V4a4 4 0 014-4zm1 9.5V19h3V9.5zM6.5 5a1.8 1.8 0 100 3.6 1.8 1.8 0 000-3.6zM10.5 9.5V19h3v-5c0-2.6 3-2.8 3 0v5h3v-6c0-4.3-4.6-4.2-6-2V9.5z"


def button(label, d, colour):
    c = C(172, 44, label, bg=None)
    c.frame(0, 0, 172, 44, LN, 10, 1, PN)
    x = (172 - 18 - 12 - BODY.width(label, 17)) / 2
    c.p.append(f'<path transform="translate({n(x)} 13) scale(.75)" d="{d}" fill="{colour}" fill-rule="evenodd"/>')
    c.text(x + 30, 28, label, 17, TXT, BODY)
    return c.render()


def main():
    OUT.mkdir(exist_ok=True)
    # profile.svg is kept exactly as committed; page.svg is written by contrib.py
    for name, svg in {"btn-linkedin": button("LinkedIn", LINKEDIN, "#3B9BFF"), "btn-github": button("GitHub", icon_d("github"), "#E6EDF3"),
                      "btn-email": button("Email", icon_d("gmail"), "#F0883E")}.items():
        audit(svg, name); (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    main()
