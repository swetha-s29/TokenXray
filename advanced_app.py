import difflib
import html
import re

import streamlit as st

from tokenizer_utils import analyze_text


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="TokenXray",
    page_icon="🔬",
    layout="wide",
)


# ============================================================
# STAGE DEFINITIONS
# ============================================================

STEPS = [
    {
        "num": "01",
        "title": "Text Input",
        "icon": "⌨️",
        "short": "The raw text you typed",
        "purpose": "The pipeline starts with a plain string of characters.",
        "explain": (
            "Models cannot read letters. Before anything else happens, the "
            "tokenizer receives your text exactly as typed, including "
            "capital letters, punctuation and extra spaces."
        ),
        "why": (
            "Everything downstream depends on this string. Change one "
            "character here and every later stage can change."
        ),
    },
    {
        "num": "02",
        "title": "Normalization",
        "icon": "🧹",
        "short": "Clean and standardize the text",
        "purpose": "Clean the text so equivalent inputs look identical.",
        "explain": (
            "The tokenizer applies fixed cleanup rules, such as lowercasing, "
            "removing accents and collapsing odd whitespace. Which rules "
            "apply depends on the tokenizer you use."
        ),
        "why": (
            "Without normalization, 'Hello' and 'hello' could become "
            "different tokens and the model would have to learn them "
            "separately."
        ),
    },
    {
        "num": "03",
        "title": "Pre-tokenization",
        "icon": "✂️",
        "short": "Split text into basic pieces",
        "purpose": "Split the cleaned text into words and punctuation.",
        "explain": (
            "A first, rough split happens on whitespace and punctuation. "
            "This sets the boundaries that the subword step is not allowed "
            "to cross."
        ),
        "why": (
            "It keeps the vocabulary manageable: the next stage only has "
            "to break individual words down, not whole sentences."
        ),
    },
    {
        "num": "04",
        "title": "Subword Tokenization",
        "icon": "🧩",
        "short": "Break words into subwords",
        "purpose": "Split rare words into smaller pieces from the vocabulary.",
        "explain": (
            "Common words stay whole. Rare or long words are cut into "
            "known fragments. In WordPiece, a fragment that continues a "
            "word starts with ##."
        ),
        "why": (
            "The model can handle any word, even one it has never seen, "
            "by building it from familiar pieces instead of failing on "
            "an unknown word."
        ),
    },
    {
        "num": "05",
        "title": "Vocabulary Lookup",
        "icon": "🔢",
        "short": "Convert tokens into IDs",
        "purpose": "Replace every token with its integer ID.",
        "explain": (
            "The tokenizer owns a fixed table that maps each token to a "
            "number. Each token is looked up in that table."
        ),
        "why": (
            "Neural networks work on numbers. The ID is the only thing "
            "that tells the model which token it is looking at."
        ),
    },
    {
        "num": "06",
        "title": "Special Tokens",
        "icon": "🏷️",
        "short": "Add model control tokens",
        "purpose": "Add the control tokens the model expects.",
        "explain": (
            "Models like BERT expect markers: [CLS] at the start and [SEP] "
            "at the end. They are added around your tokens."
        ),
        "why": (
            "These markers give the model structure: where a sequence "
            "starts, where it ends, and where one sentence stops and the "
            "next begins."
        ),
    },
    {
        "num": "07",
        "title": "Truncation",
        "icon": "📏",
        "short": "Cut the sequence if too long",
        "purpose": "Cut the sequence down when it exceeds the maximum length.",
        "explain": (
            "Models accept a fixed maximum number of positions. If the "
            "sequence is longer, the extra tokens at the end are dropped."
        ),
        "why": (
            "Memory and compute grow with sequence length. A hard limit "
            "keeps every input within what the model can process."
        ),
    },
    {
        "num": "08",
        "title": "Padding",
        "icon": "📦",
        "short": "Make the sequence fixed length",
        "purpose": "Fill short sequences with [PAD] up to the maximum length.",
        "explain": (
            "[PAD] tokens are added at the end until the sequence is "
            "exactly the target length."
        ),
        "why": (
            "Batches are processed as rectangular blocks of numbers, so "
            "every sequence in a batch needs the same length."
        ),
    },
    {
        "num": "09",
        "title": "Attention Mask",
        "icon": "👁️",
        "short": "Tell the model what to attend to",
        "purpose": "Mark which positions are real tokens and which are padding.",
        "explain": (
            "A list of 1s and 0s is created, one value per position. 1 "
            "means a real token and 0 means padding."
        ),
        "why": (
            "Without the mask, the model would treat [PAD] as meaningful "
            "input and its answers would be affected by empty filler."
        ),
    },
    {
        "num": "10",
        "title": "Final Output",
        "icon": "✅",
        "short": "The model-ready input",
        "purpose": "The finished input that is handed to the model.",
        "explain": (
            "Two equally long lists remain: the token IDs and the "
            "attention mask. Together they are the model's actual input."
        ),
        "why": (
            "This is the only thing the model ever sees. Your original "
            "sentence is gone; only these numbers go in."
        ),
    },
]

TOTAL_STEPS = len(STEPS)

EXAMPLES = [
    "AI is amazing!",
    "Hello, World! I'm learning NLP.",
    "Order #4521 cost $1,250.50 on 12/05/2026.",
    "Unbelievably, transformers revolutionized tokenization.",
    "Café   déjà vu: naïve résumé",
    "Visit https://example.com/docs for the full guide.",
    "Don't you think GPT-4 can't read \"plain\" text?",
    "The quick brown fox jumps over the lazy dog while the sun sets behind the hills.",
]


# ============================================================
# SESSION STATE
# ============================================================

if "result" not in st.session_state:
    st.session_state.result = None

if "current_step" not in st.session_state:
    st.session_state.current_step = 1

if "text_input" not in st.session_state:
    st.session_state.text_input = ""

if "original_text" not in st.session_state:
    st.session_state.original_text = ""

if "analyzed_max_length" not in st.session_state:
    st.session_state.analyzed_max_length = 10


# ============================================================
# CALLBACKS
# (run before the script reruns, so changing widget state is safe)
# ============================================================


def set_step(step):
    st.session_state.current_step = step


def load_example(text):
    st.session_state.text_input = text


def reset_all():
    st.session_state.result = None
    st.session_state.current_step = 1
    st.session_state.text_input = ""
    st.session_state.original_text = ""


# ============================================================
# STYLES
# ============================================================

BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --blue: #38bdf8;
    --cyan: #22d3ee;
    --text: #e6edf7;
    --muted: #9fb3c8;
    --line: rgba(56, 189, 248, 0.20);
    --amber: #fbbf24;
    --violet: #a78bfa;
    --green: #34d399;
    --red: #f87171;
}

/* ---------- App shell ---------- */
.stApp {
    background:
        radial-gradient(1100px 560px at 10% -10%, rgba(14, 165, 233, 0.17), transparent 60%),
        radial-gradient(900px 500px at 100% 0%, rgba(99, 102, 241, 0.13), transparent 55%),
        linear-gradient(160deg, #070d1a 0%, #0b1730 55%, #08111f 100%);
    color: var(--text);
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

header[data-testid="stHeader"] { background: transparent; }
#MainMenu, footer { visibility: hidden; }

.block-container {
    max-width: 1380px;
    padding-top: 1.4rem;
    padding-bottom: 3rem;
}

.stApp p, .stApp label, .stApp li { color: var(--text); }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: var(--muted) !important; }

/* ---------- Glass containers ---------- */
.st-key-input_card,
.st-key-pipeline,
.st-key-detail_card,
.st-key-summary_card {
    background: rgba(15, 26, 48, 0.64);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 1.1rem 1.2rem;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.30);
    backdrop-filter: blur(10px);
}

.st-key-pipeline { gap: 0.12rem !important; }
.st-key-pipeline [data-testid="stVerticalBlock"] { gap: 0.12rem; }

/* ---------- Header ---------- */
.brand {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    margin-bottom: 1.1rem;
}
.logo {
    width: 48px; height: 48px;
    border-radius: 14px;
    display: flex; align-items: center; justify-content: center;
    background: linear-gradient(135deg, #0ea5e9, #22d3ee);
    box-shadow: 0 6px 20px rgba(34, 211, 238, 0.30);
}
.brand-title { font-size: 30px; font-weight: 800; letter-spacing: -0.8px; color: #fff; line-height: 1.1; }
.brand-title span { color: var(--cyan); }
.brand-tag { font-size: 14px; color: var(--muted); margin-top: 2px; }

/* ---------- Text blocks ---------- */
.section-label { font-size: 13px; font-weight: 700; color: var(--blue); margin: 14px 0 6px 0; }
.panel-title { font-size: 16px; font-weight: 700; color: #fff; margin-bottom: 8px; }
.muted { color: var(--muted); font-size: 13px; }

.explain {
    border-left: 3px solid var(--blue);
    padding: 0.6rem 0.9rem;
    background: rgba(56, 189, 248, 0.06);
    border-radius: 0 10px 10px 0;
    color: #d6e2f0;
    font-size: 14.5px;
    line-height: 1.55;
}
.why { color: #cbd5e1; font-size: 14.5px; line-height: 1.55; }

/* ---------- Stage header ---------- */
.detail-head { display: flex; align-items: center; gap: 14px; margin-bottom: 6px; }
.detail-badge {
    width: 46px; height: 46px; border-radius: 13px; font-size: 22px;
    display: flex; align-items: center; justify-content: center;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.5);
    box-shadow: 0 0 18px rgba(56, 189, 248, 0.22);
}
.detail-kicker { font-size: 12px; font-weight: 700; color: var(--cyan); }
.detail-title { font-size: 26px; font-weight: 800; color: #fff; line-height: 1.15; }
.detail-purpose { color: #cbd5e1; font-size: 15px; margin: 4px 0 4px 0; }

/* ---------- Buttons ---------- */
div.stButton > button {
    width: 100%;
    border-radius: 10px;
    border: 1px solid rgba(56, 189, 248, 0.38);
    background: rgba(56, 189, 248, 0.08);
    color: #e0f2fe;
    font-weight: 600;
    min-height: 40px;
    transition: all 0.18s ease;
}
div.stButton > button p { color: inherit; }
div.stButton > button:hover {
    border-color: var(--blue);
    background: rgba(56, 189, 248, 0.18);
    color: #fff;
}
div.stButton > button:disabled { opacity: 0.35; }

.st-key-analyze_btn button {
    background: linear-gradient(135deg, #0ea5e9, #22d3ee) !important;
    color: #04111f !important;
    border: none !important;
    font-weight: 800 !important;
    box-shadow: 0 6px 20px rgba(34, 211, 238, 0.28);
}
.st-key-analyze_btn button p { color: #04111f !important; }
.st-key-analyze_btn button:hover { filter: brightness(1.08); transform: translateY(-1px); }

/* ---------- Inputs ---------- */
.stTextArea textarea {
    background: rgba(7, 13, 26, 0.85) !important;
    color: var(--text) !important;
    border: 1px solid rgba(56, 189, 248, 0.38) !important;
    border-radius: 12px !important;
    font-family: 'JetBrains Mono', monospace;
    font-size: 15px;
}
.stTextArea textarea:focus {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 0 2px rgba(34, 211, 238, 0.22) !important;
}
.stSlider [role="slider"] { background-color: var(--blue) !important; }

/* ---------- Token chips ---------- */
.chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 4px 0; }
.chip {
    font-family: 'JetBrains Mono', monospace;
    font-size: 14px;
    padding: 4px 10px;
    border-radius: 8px;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.42);
    color: #e0f2fe;
    white-space: pre-wrap;
}
.chip.sub     { background: rgba(167, 139, 250, 0.14); border-color: rgba(167, 139, 250, 0.55); color: #ede9fe; }
.chip.special { background: rgba(251, 191, 36, 0.12);  border-color: rgba(251, 191, 36, 0.55);  color: #fef3c7; }
.chip.pad     { background: rgba(148, 163, 184, 0.10); border-color: rgba(148, 163, 184, 0.38); color: #cbd5e1; }
.chip.drop    { background: rgba(248, 113, 113, 0.12); border-color: rgba(248, 113, 113, 0.55); color: #fecaca; text-decoration: line-through; }

/* ---------- ID cards ---------- */
.idcards { display: flex; flex-wrap: wrap; gap: 8px; margin: 4px 0; }
.idcard {
    display: flex; flex-direction: column; align-items: center; gap: 2px;
    min-width: 68px; padding: 6px 10px; border-radius: 10px;
    background: rgba(7, 13, 26, 0.70);
    border: 1px solid rgba(56, 189, 248, 0.38);
}
.idcard.sub     { border-color: rgba(167, 139, 250, 0.55); }
.idcard.special { border-color: rgba(251, 191, 36, 0.55); }
.idcard.pad     { border-color: rgba(148, 163, 184, 0.38); }
.idcard .t { font-family: 'JetBrains Mono', monospace; font-size: 13px; color: #cbd5e1; }
.idcard .i { font-family: 'JetBrains Mono', monospace; font-size: 16px; font-weight: 700; color: #67e8f9; }

/* ---------- Input -> Output row ---------- */
.io { display: flex; gap: 14px; align-items: stretch; flex-wrap: wrap; }
.io-col { flex: 1 1 260px; min-width: 0; }
.io-label { font-size: 12.5px; font-weight: 700; color: var(--muted); margin-bottom: 6px; }
.io-arrow { align-self: center; color: var(--blue); font-size: 24px; }

.box {
    padding: 10px 12px; border-radius: 10px;
    background: rgba(7, 13, 26, 0.65);
    border: 1px solid var(--line);
    font-family: 'JetBrains Mono', monospace; font-size: 14px;
    word-break: break-word; color: var(--text);
}
.del { background: rgba(248, 113, 113, 0.28); color: #fecaca; border-radius: 3px; }
.ins { background: rgba(52, 211, 153, 0.25);  color: #d1fae5; border-radius: 3px; }

/* ---------- Stats ---------- */
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 10px; margin: 6px 0; }
.stat { padding: 10px 12px; border-radius: 12px; background: rgba(7, 13, 26, 0.55); border: 1px solid var(--line); }
.stat .v { font-size: 22px; font-weight: 800; color: #67e8f9; line-height: 1.2; }
.stat .k { font-size: 12.5px; color: var(--muted); }

/* ---------- Badges / gauge / legend ---------- */
.badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 12.5px; font-weight: 700; margin: 4px 6px 4px 0; }
.badge.ok   { background: rgba(52, 211, 153, 0.14);  border: 1px solid rgba(52, 211, 153, 0.5);  color: #a7f3d0; }
.badge.warn { background: rgba(251, 191, 36, 0.14);  border: 1px solid rgba(251, 191, 36, 0.5);  color: #fde68a; }
.badge.info { background: rgba(56, 189, 248, 0.14);  border: 1px solid rgba(56, 189, 248, 0.5);  color: #bae6fd; }

.gauge { height: 10px; border-radius: 999px; background: rgba(148, 163, 184, 0.18); overflow: hidden; margin: 4px 0 2px 0; }
.gauge > div { height: 100%; border-radius: 999px; background: linear-gradient(90deg, #0ea5e9, #22d3ee); }
.gauge-label { font-size: 12.5px; color: var(--muted); margin-bottom: 6px; }

.legend { display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: 12.5px; color: var(--muted); margin-top: 8px; }
.legend i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: middle; }

/* ---------- Flow arrows ---------- */
.flow-arrow { text-align: center; color: var(--blue); font-size: 14px; line-height: 12px; height: 12px; opacity: 0.85; }

/* ---------- Attention mask grid ---------- */
.mask-grid { display: flex; flex-wrap: wrap; gap: 8px; margin: 6px 0; }
.mcol { display: flex; flex-direction: column; align-items: stretch; gap: 4px; min-width: 56px; }
.mcol .chip { text-align: center; }
.mval { text-align: center; font-weight: 800; padding: 3px 0; border-radius: 6px; font-family: 'JetBrains Mono', monospace; }
.mval.one  { background: rgba(34, 211, 238, 0.18); color: #67e8f9; border: 1px solid rgba(34, 211, 238, 0.5); }
.mval.zero { background: rgba(148, 163, 184, 0.08); color: #94a3b8; border: 1px solid rgba(148, 163, 184, 0.25); }

/* ---------- Table ---------- */
.tbl-wrap { overflow-x: auto; }
.tbl { width: 100%; border-collapse: collapse; font-size: 14px; }
.tbl th { text-align: left; font-size: 12.5px; color: var(--muted); padding: 6px 10px; border-bottom: 1px solid var(--line); }
.tbl td { padding: 6px 10px; border-bottom: 1px solid rgba(148, 163, 184, 0.12); font-family: 'JetBrains Mono', monospace; color: var(--text); }
.tbl tr.padrow td { color: #7f90a5; }

/* ---------- Summary cards ---------- */
.grid2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 14px; margin-top: 10px; }
.rcard { padding: 12px 14px; border-radius: 14px; background: rgba(7, 13, 26, 0.50); border: 1px solid var(--line); min-width: 0; }
.rcard.span2 { grid-column: 1 / -1; }
.rcard .rtitle { font-size: 14px; font-weight: 700; color: #fff; margin-bottom: 8px; }

/* ---------- Credit line ---------- */
.credit {
    text-align: center;
    font-size: 12px;
    color: var(--muted);
    margin-top: 2.2rem;
    padding-top: 0.9rem;
    border-top: 1px solid rgba(148, 163, 184, 0.15);
}
.credit b { color: var(--cyan); font-weight: 600; }

/* ---------- Progress ---------- */
.stProgress > div > div > div { background-color: var(--blue); }

@media (prefers-reduced-motion: reduce) {
    * { transition: none !important; }
}
</style>
"""


def node_css(index, state):
    """Per-node CSS so each flowchart button shows its state."""
    if state == "active":
        look = (
            "background: linear-gradient(135deg, rgba(56,189,248,0.30), rgba(34,211,238,0.12));"
            "border: 1px solid #38bdf8; color: #ffffff;"
            "box-shadow: 0 0 0 1px rgba(56,189,248,0.35), 0 0 18px rgba(56,189,248,0.30);"
        )
    elif state == "done":
        look = (
            "background: rgba(16,185,129,0.10);"
            "border: 1px solid rgba(52,211,153,0.45); color: #d1fae5;"
        )
    else:
        look = (
            "background: rgba(255,255,255,0.03);"
            "border: 1px solid rgba(148,163,184,0.25); color: #9fb3c8;"
        )

    return (
        f".st-key-node_{index} button {{ {look}"
        f"justify-content: flex-start; min-height: 40px; padding: 0.3rem 0.8rem; }}"
        f".st-key-node_{index} button p {{ text-align: left; width: 100%; font-size: 14px; }}"
        f".st-key-node_{index} button:hover {{ border-color: #38bdf8; color: #ffffff; }}"
    )


def build_css(current_step):
    parts = []
    for i in range(1, TOTAL_STEPS + 1):
        if i == current_step:
            state = "active"
        elif i < current_step:
            state = "done"
        else:
            state = "todo"
        parts.append(node_css(i, state))
    return BASE_CSS + "<style>" + "".join(parts) + "</style>"


st.markdown(build_css(st.session_state.current_step), unsafe_allow_html=True)


# ============================================================
# HTML HELPERS
# ============================================================

SPECIAL_RE = re.compile(r"\[[A-Z_]+\]|<[^>\s]+>")


def esc(value):
    """Escape text for safe use inside HTML rendered by st.markdown."""
    return (
        html.escape(str(value))
        .replace("$", "&#36;")
        .replace("\n", "<br>")
    )


def render(markup):
    """Render HTML. Lines are stripped and joined so Markdown never
    mistakes indented HTML for a code block."""
    flat = "".join(line.strip() for line in markup.splitlines())
    st.markdown(flat, unsafe_allow_html=True)


def as_list(value):
    """Turn lists, tuples, arrays or tensors into a flat Python list."""
    if value is None:
        return []
    if hasattr(value, "tolist"):
        value = value.tolist()
    if isinstance(value, tuple):
        value = list(value)
    if not isinstance(value, list):
        return [value]
    if len(value) == 1 and isinstance(value[0], (list, tuple)):
        inner = value[0]
        if inner and not isinstance(inner[0], (str, int, float)):
            return list(value)
        return list(inner)
    return value


def label_of(item):
    """Pre-tokenizers may return (word, (start, end)) pairs."""
    if isinstance(item, (tuple, list)) and item:
        return str(item[0])
    return str(item)


def tokens_of(result, key):
    return [label_of(x) for x in as_list(result.get(key))]


def ids_of(result, key):
    return as_list(result.get(key))


def is_special(token):
    return bool(SPECIAL_RE.fullmatch(str(token)))


def kind_of(token):
    token = str(token)
    if token == "[PAD]":
        return "pad"
    if is_special(token):
        return "special"
    if token.startswith("##"):
        return "sub"
    return ""


def chip(token, force=None):
    cls = force if force is not None else kind_of(token)
    return f'<span class="chip {cls}">{esc(token)}</span>'


def chips(items, force=None):
    if not items:
        return '<div class="muted">(empty)</div>'
    return '<div class="chips">' + "".join(chip(t, force) for t in items) + "</div>"


def idcards(tokens, ids):
    if not ids:
        return '<div class="muted">(empty)</div>'
    if len(tokens) != len(ids):
        return '<div class="chips">' + "".join(
            f'<span class="chip">{esc(i)}</span>' for i in ids
        ) + "</div>"
    cards = "".join(
        f'<div class="idcard {kind_of(t)}"><span class="t">{esc(t)}</span>'
        f'<span class="i">{esc(i)}</span></div>'
        for t, i in zip(tokens, ids)
    )
    return f'<div class="idcards">{cards}</div>'


def box(text):
    return f'<div class="box">{esc(text) if text != "" else "(empty)"}</div>'


def io_row(in_label, in_html, out_label, out_html):
    return (
        '<div class="io">'
        f'<div class="io-col"><div class="io-label">{esc(in_label)}</div>{in_html}</div>'
        '<div class="io-arrow">➜</div>'
        f'<div class="io-col"><div class="io-label">{esc(out_label)}</div>{out_html}</div>'
        "</div>"
    )


def stats(pairs):
    cells = "".join(
        f'<div class="stat"><div class="v">{esc(v)}</div><div class="k">{esc(k)}</div></div>'
        for k, v in pairs
    )
    return f'<div class="stats">{cells}</div>'


def gauge(value, maximum, label):
    pct = min(100, (value / maximum) * 100) if maximum else 0
    return (
        f'<div class="gauge-label">{esc(label)}</div>'
        f'<div class="gauge"><div style="width:{pct:.0f}%"></div></div>'
    )


def mask_grid(tokens, mask):
    if len(tokens) != len(mask):
        return '<div class="chips">' + "".join(
            f'<span class="chip">{esc(m)}</span>' for m in mask
        ) + "</div>"
    cols = ""
    for t, m in zip(tokens, mask):
        cls = "one" if str(m) == "1" else "zero"
        cols += f'<div class="mcol">{chip(t)}<div class="mval {cls}">{esc(m)}</div></div>'
    return f'<div class="mask-grid">{cols}</div>'


def diff_html(before, after):
    """Highlight what normalization removed (red) or inserted (green)."""
    matcher = difflib.SequenceMatcher(None, before, after)
    left, right, changed = [], [], 0
    for op, i1, i2, j1, j2 in matcher.get_opcodes():
        if op == "equal":
            left.append(esc(before[i1:i2]))
            right.append(esc(after[j1:j2]))
        else:
            changed += max(i2 - i1, j2 - j1)
            if i2 > i1:
                left.append(f'<span class="del">{esc(before[i1:i2])}</span>')
            if j2 > j1:
                right.append(f'<span class="ins">{esc(after[j1:j2])}</span>')
    return "".join(left), "".join(right), changed


def group_subwords(tokens):
    groups = []
    for t in tokens:
        if t.startswith("##") and groups:
            groups[-1].append(t)
        else:
            groups.append([t])
    return groups


# ============================================================
# STAGE BODIES
# ============================================================


def render_body(step, r, original, max_len):
    normalized = str(r.get("normalized_text", ""))
    pre_tokens = tokens_of(r, "pre_tokens")
    tokens = tokens_of(r, "tokens")
    token_ids = ids_of(r, "token_ids")
    special_tokens = tokens_of(r, "special_tokens")
    special_ids = ids_of(r, "special_token_ids")
    truncated_tokens = tokens_of(r, "truncated_tokens")
    truncated_ids = ids_of(r, "truncated_ids")
    padded_tokens = tokens_of(r, "padded_tokens")
    padded_ids = ids_of(r, "padded_ids")
    mask = ids_of(r, "attention_mask")
    final = r.get("final_output", {}) or {}
    final_ids = as_list(final.get("input_ids"))
    final_mask = as_list(final.get("attention_mask"))

    # ---------- 01 Text Input ----------
    if step == 1:
        render('<div class="section-label">Input and output</div>')
        render(io_row("You typed", box(original), "Handed to the tokenizer", box(original)))
        render(
            stats(
                [
                    ("Characters", len(original)),
                    ("Words (by spaces)", len(original.split())),
                    ("Max length setting", max_len),
                ]
            )
        )

    # ---------- 02 Normalization ----------
    elif step == 2:
        left, right, changed = diff_html(original, normalized)
        render('<div class="section-label">Input and output</div>')
        render(io_row("Before", f'<div class="box">{left}</div>', "After", f'<div class="box">{right}</div>'))
        if changed:
            render(f'<span class="badge warn">{changed} character(s) changed</span>'
                   '<span class="muted">red = removed or replaced, green = new</span>')
        else:
            render('<span class="badge ok">No changes needed</span>'
                   '<span class="muted">the text was already in standard form</span>')

    # ---------- 03 Pre-tokenization ----------
    elif step == 3:
        render('<div class="section-label">Input and output</div>')
        render(io_row("Normalized text", box(normalized), f"{len(pre_tokens)} basic pieces", chips(pre_tokens, force="")))

    # ---------- 04 Subword Tokenization ----------
    elif step == 4:
        render('<div class="section-label">Input and output</div>')
        render(io_row("Basic pieces", chips(pre_tokens, force=""), f"{len(tokens)} subword tokens", chips(tokens)))
        split_groups = [g for g in group_subwords(tokens) if len(g) > 1]
        render('<div class="section-label">Which words were split?</div>')
        if split_groups:
            for g in split_groups:
                whole = g[0] + "".join(p[2:] for p in g[1:])
                render(io_row("Word", chip(whole, force=""), "Pieces", chips(g)))
        else:
            render('<span class="badge ok">No splits</span>'
                   '<span class="muted">every word was found whole in the vocabulary</span>')
        render('<div class="legend"><span><i style="background:#38bdf8"></i>whole word or first piece</span>'
               '<span><i style="background:#a78bfa"></i>continuation piece (##)</span></div>')

    # ---------- 05 Vocabulary Lookup ----------
    elif step == 5:
        render('<div class="section-label">Input and output</div>')
        render(io_row("Tokens", chips(tokens), "Token → ID", idcards(tokens, token_ids)))

    # ---------- 06 Special Tokens ----------
    elif step == 6:
        added = sum(1 for t in special_tokens if is_special(t))
        render('<div class="section-label">Input and output</div>')
        render(io_row("Tokens so far", chips(tokens), "With special tokens", chips(special_tokens)))
        render(f'<span class="badge info">{added} special token(s) added</span>')
        render('<div class="section-label">Special token IDs</div>')
        render(idcards(special_tokens, special_ids))

    # ---------- 07 Truncation ----------
    elif step == 7:
        before_len = len(special_tokens)
        after_len = len(truncated_tokens)
        dropped = special_tokens[after_len:] if before_len > after_len else []
        render(gauge(before_len, max_len, f"{before_len} tokens before truncation / limit {max_len}"))
        if dropped:
            render(f'<span class="badge warn">{len(dropped)} token(s) removed</span>')
        else:
            render('<span class="badge ok">No truncation needed</span>'
                   f'<span class="muted">{before_len} ≤ {max_len}</span>')
        render('<div class="section-label">Input and output</div>')
        render(io_row("Before", chips(special_tokens), f"After ({after_len} tokens)", chips(truncated_tokens)))
        if dropped:
            render('<div class="section-label">Removed tokens</div>')
            render(chips(dropped, force="drop"))
        render('<div class="section-label">Token IDs after truncation</div>')
        render(idcards(truncated_tokens, truncated_ids))

    # ---------- 08 Padding ----------
    elif step == 8:
        pad_count = max(0, len(padded_ids) - len(truncated_ids))
        render(gauge(len(padded_ids), max_len, f"{len(padded_ids)} of {max_len} positions filled"))
        if pad_count:
            render(f'<span class="badge info">{pad_count} [PAD] token(s) added</span>')
        else:
            render('<span class="badge ok">No padding needed</span>'
                   '<span class="muted">the sequence already fills every position</span>')
        render('<div class="section-label">Input and output</div>')
        render(io_row(f"Before ({len(truncated_tokens)} tokens)", chips(truncated_tokens),
                      f"After ({len(padded_tokens)} tokens)", chips(padded_tokens)))
        render('<div class="section-label">Token IDs after padding</div>')
        render(idcards(padded_tokens, padded_ids))

    # ---------- 09 Attention Mask ----------
    elif step == 9:
        render('<div class="section-label">Each token with its mask value</div>')
        render(mask_grid(padded_tokens, mask))
        render('<div class="legend"><span><i style="background:#22d3ee"></i>1 = real token, model attends</span>'
               '<span><i style="background:#94a3b8"></i>0 = padding, model ignores</span></div>')
        render(stats([("Real tokens", sum(1 for m in mask if str(m) == "1")),
                      ("Padding", sum(1 for m in mask if str(m) == "0"))]))

    # ---------- 10 Final Output ----------
    elif step == 10:
        render('<div class="section-label">Position by position</div>')
        rows = ""
        aligned = len(padded_tokens) == len(final_ids) == len(final_mask)
        for pos, (tid, m) in enumerate(zip(final_ids, final_mask)):
            tok = padded_tokens[pos] if aligned else "—"
            cls = "padrow" if str(m) == "0" else ""
            rows += (f'<tr class="{cls}"><td>{pos}</td><td>{esc(tok)}</td>'
                     f'<td>{esc(tid)}</td><td>{esc(m)}</td></tr>')
        render('<div class="tbl-wrap"><table class="tbl"><thead><tr>'
               '<th>Position</th><th>Token</th><th>ID</th><th>Mask</th>'
               f'</tr></thead><tbody>{rows}</tbody></table></div>')
        render('<div class="section-label">What the model receives</div>')
        st.caption("input_ids")
        st.code(str(final_ids), language="text")
        st.caption("attention_mask")
        st.code(str(final_mask), language="text")


def render_detail(step, r, original, max_len):
    meta = STEPS[step - 1]

    render(
        '<div class="detail-head">'
        f'<div class="detail-badge">{meta["icon"]}</div>'
        '<div>'
        f'<div class="detail-kicker">Stage {step} of {TOTAL_STEPS}</div>'
        f'<div class="detail-title">{esc(meta["title"])}</div>'
        '</div></div>'
    )
    render(f'<div class="detail-purpose">{esc(meta["purpose"])}</div>')
    render(f'<div class="section-label">What happens inside</div><div class="explain">{esc(meta["explain"])}</div>')

    if r is None:
        st.info(
            "Enter some text above and press **Analyze Text**. "
            "This panel will then show the real input and output of this stage."
        )
    else:
        render_body(step, r, original, max_len)

    render(f'<div class="section-label">Why it matters</div><div class="why">{esc(meta["why"])}</div>')

    st.write("")
    prev_col, next_col, _ = st.columns([1, 1, 2])
    with prev_col:
        st.button("← Previous", key="prev_btn", disabled=step <= 1,
                  on_click=set_step, args=(step - 1,))
    with next_col:
        st.button("Next →", key="next_btn", disabled=step >= TOTAL_STEPS,
                  on_click=set_step, args=(step + 1,))


# ============================================================
# HEADER
# ============================================================

render(
    '<div class="brand">'
    '<div class="logo"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" '
    'stroke="#04111f" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M7 4H4v16h3"/><path d="M17 4h3v16h-3"/><path d="M9 9h6M9 12h6M9 15h4"/>'
    '</svg></div>'
    '<div><div class="brand-title">Token<span>Xray</span></div>'
    '<div class="brand-tag">An interactive tokenization visualizer. See exactly how text becomes model-ready input.</div></div>'
    '</div>'
)


# ============================================================
# INPUT SECTION
# ============================================================

with st.container(key="input_card"):

    render('<div class="panel-title">Input text</div>')
    st.caption("Try an example:")

    EXAMPLES_PER_ROW = 4
    for row_start in range(0, len(EXAMPLES), EXAMPLES_PER_ROW):
        row_examples = EXAMPLES[row_start:row_start + EXAMPLES_PER_ROW]
        row_cols = st.columns(EXAMPLES_PER_ROW)
        for offset, (col, example) in enumerate(zip(row_cols, row_examples)):
            with col:
                st.button(
                    example,
                    key=f"example_{row_start + offset + 1}",
                    on_click=load_example,
                    args=(example,),
                )

    text_input = st.text_area(
        "Enter your text",
        key="text_input",
        placeholder="Type your own sentence here...",
        height=110,
        label_visibility="collapsed",
    )

    control_col1, control_col2, control_col3 = st.columns(
        [3, 1.2, 1], vertical_alignment="bottom"
    )

    with control_col1:
        max_length = st.slider(
            "Maximum sequence length",
            min_value=5,
            max_value=50,
            value=10,
            step=1,
            help="The model accepts at most this many positions. "
                 "Longer text is truncated, shorter text is padded.",
        )

    with control_col2:
        analyze_clicked = st.button("🔍 Analyze Text", key="analyze_btn")

    with control_col3:
        st.button("↻ Reset", key="reset_btn", on_click=reset_all)


# ============================================================
# ANALYZE
# ============================================================

if analyze_clicked:

    if text_input.strip() == "":
        st.warning("Please enter some text first.")

    else:
        with st.spinner("Analyzing text..."):
            result = analyze_text(text_input, max_length=max_length)

        st.session_state.result = result
        st.session_state.original_text = text_input
        st.session_state.analyzed_max_length = max_length
        st.session_state.current_step = 1
        st.rerun()


# ============================================================
# TOKENIZATION PIPELINE + STAGE DETAILS
# ============================================================

current_step = st.session_state.current_step
result = st.session_state.result
original_text = st.session_state.original_text
analyzed_max_length = st.session_state.analyzed_max_length

st.write("")
render('<div class="panel-title" style="text-align:center;font-size:22px;">🧩 Tokenization Pipeline</div>')

flow_col, detail_col = st.columns([1, 2.5], gap="large")

with flow_col:
    with st.container(key="pipeline"):

        render('<div class="panel-title">Pipeline</div>')

        for i, meta in enumerate(STEPS, start=1):

            mark = " ✓" if i < current_step else ""
            st.button(
                f'{meta["num"]}  {meta["icon"]}  {meta["title"]}{mark}',
                key=f"node_{i}",
                help=meta["short"],
                on_click=set_step,
                args=(i,),
            )

            if i < TOTAL_STEPS:
                render('<div class="flow-arrow">▼</div>')

        render(
            '<div class="legend">'
            '<span><i style="background:#38bdf8"></i>Active</span>'
            '<span><i style="background:#34d399"></i>Completed</span>'
            '<span><i style="background:#64748b"></i>Upcoming</span>'
            '</div>'
        )

with detail_col:
    with st.container(key="detail_card"):
        render_detail(current_step, result, original_text, analyzed_max_length)


# ============================================================
# FINAL OUTPUT SUMMARY
# ============================================================

if result is not None:

    r = result
    normalized = str(r.get("normalized_text", ""))
    pre_tokens = tokens_of(r, "pre_tokens")
    tokens = tokens_of(r, "tokens")
    token_ids = ids_of(r, "token_ids")
    special_tokens = tokens_of(r, "special_tokens")
    special_ids = ids_of(r, "special_token_ids")
    truncated_tokens = tokens_of(r, "truncated_tokens")
    padded_tokens = tokens_of(r, "padded_tokens")
    padded_ids = ids_of(r, "padded_ids")
    truncated_ids = ids_of(r, "truncated_ids")
    mask = ids_of(r, "attention_mask")

    special_added = sum(1 for t in special_tokens if is_special(t))
    removed = max(0, len(special_tokens) - len(truncated_tokens))
    pad_added = max(0, len(padded_ids) - len(truncated_ids))
    real_tokens = sum(1 for m in mask if str(m) == "1")

    st.write("")
    with st.container(key="summary_card"):

        render('<div class="panel-title" style="font-size:20px;">Final output summary</div>')

        render(
            stats(
                [
                    ("Characters in", len(original_text)),
                    ("Tokens generated", len(tokens)),
                    ("Special tokens added", special_added),
                    ("Tokens truncated", removed),
                    ("Padding added", pad_added),
                    ("Real tokens in final", real_tokens),
                ]
            )
        )

        render(
            '<div class="grid2">'
            '<div class="rcard"><div class="rtitle">Original → normalized text</div>'
            + io_row("Original", box(original_text), "Normalized", box(normalized))
            + "</div>"
            '<div class="rcard"><div class="rtitle">Tokens generated</div>'
            + chips(tokens)
            + "</div>"
            '<div class="rcard"><div class="rtitle">Token IDs</div>'
            + idcards(tokens, token_ids)
            + "</div>"
            '<div class="rcard"><div class="rtitle">Special tokens</div>'
            + chips(special_tokens)
            + "</div>"
            '<div class="rcard"><div class="rtitle">Truncation and padding</div>'
            + gauge(len(special_tokens), analyzed_max_length,
                    f"Before truncation: {len(special_tokens)} of limit {analyzed_max_length}")
            + (f'<span class="badge warn">{removed} token(s) truncated</span>' if removed
               else '<span class="badge ok">No truncation</span>')
            + (f'<span class="badge info">{pad_added} [PAD] added</span>' if pad_added
               else '<span class="badge ok">No padding</span>')
            + "</div>"
            '<div class="rcard"><div class="rtitle">Attention mask</div>'
            + mask_grid(padded_tokens, mask)
            + "</div>"
            "</div>"
        )


# ============================================================
# PROGRESS
# ============================================================

if result is not None:

    st.write("")
    st.progress(current_step / TOTAL_STEPS)
    st.caption(f"Exploring stage {current_step} of {TOTAL_STEPS}")


# ============================================================
# CREDIT
# ============================================================

render('<div class="credit">Built by <b>Swetha</b></div>')