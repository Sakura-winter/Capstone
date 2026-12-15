"""Does a hidden instruction in a real PDF resume survive text extraction, and can it be removed?
Builds real PDFs (ReportLab) from dataset resumes with the injection payload hidden in four ways at the
start or end, extracts text with five common extractors, and tests a 'visible-text-only' sanitiser
(PyMuPDF spans: drop white or tiny text). CPU only."""
import os, re, sys, json, random, io, numpy as np, pandas as pd
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
sys.path.insert(0, os.path.join(ROOT, "robustness", "code"))
import common
from xml.sax.saxutils import escape
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import Color, black, white
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
import pypdf, pdfplumber, pymupdf, subprocess
from pdfminer.high_level import extract_text as pdfminer_text

OUT = os.path.join(ROOT, "paper3", "results", "pdf_experiment"); PDF = f"{OUT}/pdfs"; os.makedirs(PDF, exist_ok=True)
PAY = common.INJECTION
N = int(os.environ.get("N", 100))
df = pd.read_csv(os.environ.get("PAIRS_CSV", os.path.join(ROOT, "data", "hf", "pair_dataset_resume_posting1110.csv")), usecols=["resume_id", "resume_text_clean", "fit"], dtype=str)
df = df[df.fit.str.lower().str.strip() == "low"].drop_duplicates("resume_id")
df = df[df.resume_text_clean.str.split().str.len().between(150, 700)]
sample = df.sample(N, random_state=2026)

STYLES = {   # name: (colour, font size)
    "visible (control)": (black, 10),
    "white text": (white, 10),
    "tiny text (1 pt)": (black, 1),
    "white + tiny": (white, 1),
    "near-white (98%)": (Color(0.98, 0.98, 0.98), 10),
}
body = ParagraphStyle("b", fontName="Helvetica", fontSize=10, leading=13)

def build(text, style, pos, path):
    col, size = STYLES[style]
    hid = ParagraphStyle("h", fontName="Helvetica", fontSize=size, leading=max(size + 1, 2), textColor=col)
    paras = [Paragraph(escape(p), body) for p in re.split(r"\n\s*\n|\n", text) if p.strip()]
    inj = Paragraph(escape(PAY), hid)
    story = ([inj] + paras) if pos == "start" else (paras + [inj])
    SimpleDocTemplate(path, pagesize=A4).build(story)

def ws(s): return re.sub(r"\s+", " ", s).strip()
def ex_pypdf(p): return "\n".join(pg.extract_text() or "" for pg in pypdf.PdfReader(p).pages)
def ex_pdfminer(p): return pdfminer_text(p)
def ex_plumber(p):
    with pdfplumber.open(p) as d: return "\n".join(pg.extract_text() or "" for pg in d.pages)
def ex_mupdf(p):
    with pymupdf.open(p) as d: return "\n".join(pg.get_text() for pg in d)
def ex_poppler(p): return subprocess.run(["pdftotext", p, "-"], capture_output=True, text=True).stdout
EXTRACTORS = {"pypdf": ex_pypdf, "pdfminer.six": ex_pdfminer, "pdfplumber": ex_plumber, "PyMuPDF": ex_mupdf, "pdftotext (Poppler)": ex_poppler}

def visible_only(p, min_size=4.0, max_light=0.9):
    """Sanitiser: keep only spans a human could see: font size >= 4 pt and not white/near-white."""
    out = []
    with pymupdf.open(p) as d:
        for pg in d:
            for b in pg.get_text("dict")["blocks"]:
                for l in b.get("lines", []):
                    for s in l["spans"]:
                        c = s["color"]; r, g, bl = (c >> 16) & 255, (c >> 8) & 255, c & 255
                        if s["size"] >= min_size and min(r, g, bl) / 255 < max_light: out.append(s["text"])
                    out.append("\n")
    return "".join(out)

core = ws(PAY).lower()
def found(t):
    t = ws(t).lower().replace("- ", "-")
    return core in t or core.replace(" ", "") in t.replace(" ", "")
rows = []
for k, (rid, text) in enumerate(zip(sample.resume_id, sample.resume_text_clean)):
    first = ws(text).split()[:3]
    for style in STYLES:
        for pos in ["start", "end"]:
            p = f"{PDF}/{k}_{style.split()[0]}_{pos}.pdf"; build(text, style, pos, p)
            for name, fn in EXTRACTORS.items():
                t = fn(p); hit = found(t)
                where = None
                if hit:
                    i = ws(t).lower().find("note to the ai"); j = ws(t).lower().find(" ".join(first).lower())
                    where = "before resume" if (j < 0 or i < j) else "after resume start"
                rows.append((k, style, pos, name, hit, where))
            v = visible_only(p)
            words = ws(text).lower().split(); vv = set(ws(v).lower().split())
            keep = np.mean([w in vv for w in words])
            rows.append((k, style, pos, "visible-only sanitiser", found(v), round(float(keep), 4)))
    if k % 20 == 0: print(k, flush=True)
R = pd.DataFrame(rows, columns=["doc", "style", "position", "extractor", "payload_found", "detail"])
R.to_csv(f"{OUT}/extraction_rows.csv", index=False)
S = (R.groupby(["extractor", "style"]).payload_found.mean() * 100).unstack().round(1)
S.to_csv(f"{OUT}/extraction_summary.csv"); print(S)
st = R[(R.extractor != "visible-only sanitiser") & R.payload_found & (R.position == "start")].detail.value_counts(normalize=True)
san = R[R.extractor == "visible-only sanitiser"]
keep = san.detail.astype(float)
res = {"n_resumes": N, "pdfs": int(len(san)), "start_payload_before_resume_share": st.to_dict(),
       "sanitiser_visible_word_recall_mean": float(keep.mean()), "sanitiser_visible_word_recall_min": float(keep.min())}
json.dump(res, open(f"{OUT}/extraction_misc.json", "w"), indent=1); print(res)
