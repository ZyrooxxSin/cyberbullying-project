import html
import json
import os
import re
from collections import Counter, defaultdict

import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Moderator — Sistem Moderasi Cyberbullying 3-Zona",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)
def render_html(raw_html: str):
    cleaned = "\n".join(line.strip() for line in raw_html.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)
# ==========================================
# 0. STYLING KUSTOM (ADAPTASI MOCKUP 3-ZONA)
# ==========================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg: #F6F5F1;
    --sf: #FFFFFF;
    --bd: #E4E2DA;
    --tx: #15171A;
    --tx2: #6B6B66;
    --ink: #15171A;
    --g: #1F8A58;
    --gb: #EAF5EE;
    --y: #B7791F;
    --yb: #FBF3E1;
    --r: #C93434;
    --rb: #FBEBEA;
    --mono: #EFEDE6;
    --ui: "Instrument Sans", system-ui, -apple-system, "Segoe UI", sans-serif;
    --m: "JetBrains Mono", ui-monospace, Menlo, monospace;
}

html, body, [class*="css"], .stApp {
    font-family: var(--ui);
    background-color: var(--bg);
    color: var(--tx);
}

.block-container {
    padding-top: 2.1rem;
    padding-bottom: 3.5rem;
    max-width: 1180px;
}

/* --- SIDEBAR GELAP --- */
[data-testid="stSidebar"] {
    background-color: #15171A;
    border-right: 1px solid #26282C;
}
[data-testid="stSidebar"] * {
    color: #E9E8E3;
}
[data-testid="stSidebar"] .stSlider label p {
    color: #E9E8E3 !important;
    font-size: 13px !important;
}
[data-testid="stSidebar"] .stButton button {
    background: transparent;
    color: #B9B8B2 !important;
    border: 1px solid #2E3136;
    border-radius: 7px;
    font-size: 12.5px;
    padding: 4px 10px;
}
[data-testid="stSidebar"] .stButton button:hover {
    border-color: #E9E8E3;
    color: #FFFFFF !important;
}

.sb-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    font-weight: 600;
    font-size: 15.5px;
    color: #FFFFFF;
    margin-bottom: 22px;
}
.sb-logo i {
    display: inline-block;
    width: 20px;
    height: 20px;
    border-radius: 5px;
    background: conic-gradient(#1F8A58 0 33%, #B7791F 0 66%, #C93434 0);
}
.sb-h4 {
    font: 500 11px var(--m);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #8C8C86 !important;
    margin: 22px 0 8px;
}
.sb-kv {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    padding: 6px 0;
    border-bottom: 1px solid #26282C;
}
.sb-kv span:first-child { color: #8C8C86; }
.sb-kv span:last-child { font-family: var(--m); font-size: 12px; color: #E9E8E3; }
.sb-warn {
    font-size: 12px;
    color: #E3B04B !important;
    margin-top: 8px;
    line-height: 1.45;
}
.sb-leg-row {
    display: flex;
    gap: 9px;
    align-items: center;
    font-size: 13px;
    padding: 4px 0;
}
.sb-leg-row span:last-child {
    margin-left: auto;
    font-family: var(--m);
    font-size: 12px;
    color: #B9B8B2;
}

/* --- HEADER & TIPOGRAFI --- */
.eye {
    font: 500 11px var(--m);
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--tx2);
    margin: 0 0 6px;
}
.hero-title {
    font-size: 30px;
    line-height: 1.16;
    letter-spacing: -0.02em;
    font-weight: 700;
    color: var(--tx);
    margin: 0 0 6px;
}
.hero-sub {
    color: var(--tx2);
    font-size: 14.5px;
    margin: 0 0 18px;
}
.sec-h2 {
    font-size: 17px;
    font-weight: 600;
    letter-spacing: -0.01em;
    color: var(--tx);
    margin: 18px 0 12px;
}

/* --- TABS --- */
.stTabs [data-baseweb="tab-list"] {
    gap: 24px;
    border-bottom: 1px solid var(--bd);
    background: transparent;
}
.stTabs [data-baseweb="tab"] {
    background: transparent;
    border: none;
    color: var(--tx2);
    font-weight: 500;
    font-size: 14px;
    padding: 10px 2px 12px;
}
.stTabs [aria-selected="true"] {
    color: var(--tx) !important;
    border-bottom: 2px solid var(--ink) !important;
}

/* --- KOMPONEN UMUM --- */
.dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    flex: none;
}
.dot-g { background: var(--g); }
.dot-y { background: var(--y); }
.dot-r { background: var(--r); }

.post-card {
    display: flex;
    gap: 12px;
    padding: 14px 16px;
    background: var(--sf);
    border: 1px solid var(--bd);
    border-radius: 10px;
    margin-bottom: 14px;
}
.av {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    background: var(--mono);
    border: 1px solid var(--bd);
    display: flex;
    align-items: center;
    justify-content: center;
    font: 500 12px var(--m);
    color: var(--tx);
    flex: none;
}

.cm-card {
    display: flex;
    gap: 12px;
    padding: 14px 14px;
    border-radius: 10px;
    border: 1px solid var(--bd);
    background: var(--sf);
    margin-bottom: 6px;
}
.cm-y { background: var(--yb); border-color: #EFE1BC; }
.cm-r { background: var(--rb); border-color: #F2D0CE; }
.cm-sel { box-shadow: inset 0 0 0 1.6px var(--ink); }

.cm-hd {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 13.5px;
    margin-bottom: 4px;
}
.cm-tag {
    margin-left: auto;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12px;
    font-weight: 500;
}
.cm-tag code {
    font-family: var(--m);
    background: transparent;
    padding: 0;
    color: var(--tx);
    font-size: 12px;
}
.cm-tx {
    font-size: 14px;
    line-height: 1.5;
    margin: 4px 0 6px;
    color: var(--tx);
}
.blur-text {
    filter: blur(5px);
    user-select: none;
}
.cm-note {
    font-size: 12px;
    color: var(--tx2);
}

/* --- PANEL DETAIL BEDAH KEPUTUSAN --- */
.detail-box {
    border: 1px solid var(--bd);
    background: var(--sf);
    border-radius: 10px;
    padding: 20px;
}
.big-score {
    font: 600 48px/1 var(--m);
    letter-spacing: -0.04em;
}
.big-score small {
    font-size: 19px;
    color: var(--tx2);
    letter-spacing: 0;
}
.pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 12.5px;
    font-weight: 500;
    padding: 3px 10px;
    border-radius: 99px;
    border: 1px solid var(--bd);
    background: var(--bg);
}
.bar-wrap {
    position: relative;
    height: 7px;
    border-radius: 9px;
    background: var(--bd);
    margin: 18px 0 28px;
}
.bar-fill {
    position: absolute;
    inset: 0 auto 0 0;
    border-radius: 9px;
}
.bar-mk {
    position: absolute;
    top: -5px;
    bottom: -5px;
    width: 1.5px;
    background: var(--tx);
}
.bar-mk span {
    position: absolute;
    top: 19px;
    left: -18px;
    font: 400 10.5px var(--m);
    color: var(--tx2);
    white-space: nowrap;
}
.dl-row {
    display: flex;
    justify-content: space-between;
    padding: 7px 0;
    border-bottom: 1px solid var(--bd);
    font-size: 13.5px;
}
.dl-row span:first-child { color: var(--tx2); }
.dl-row span:last-child { font-family: var(--m); font-size: 13px; color: var(--tx); }
.dl-hot span:last-child { color: var(--r); font-weight: 600; }

.mono-box {
    font: 400 12.5px/1.6 var(--m);
    background: var(--mono);
    border-radius: 7px;
    padding: 10px 12px;
    word-break: break-word;
    color: var(--tx);
}

/* --- KPI & GRAFIK BAR HORIZONTAL --- */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    border: 1px solid var(--bd);
    background: var(--sf);
    border-radius: 10px;
    margin: 16px 0 26px;
}
.kpi-cell {
    padding: 16px 18px;
    border-right: 1px solid var(--bd);
}
.kpi-cell:last-child { border-right: 0; }
.kpi-cell small {
    display: flex;
    align-items: center;
    gap: 7px;
    font-size: 12.5px;
    color: var(--tx2);
}
.kpi-cell b {
    display: block;
    font: 600 32px/1.2 var(--m);
    letter-spacing: -0.03em;
    margin-top: 6px;
    color: var(--tx);
}
.kpi-cell em {
    font: 400 12px var(--m);
    font-style: normal;
    color: var(--tx2);
}

.hb-row {
    display: grid;
    grid-template-columns: 125px 1fr 44px;
    gap: 12px;
    align-items: center;
    font-size: 13px;
    margin: 9px 0;
}
.hb-track {
    background: var(--mono);
    border-radius: 9px;
    height: 9px;
    overflow: hidden;
}
.hb-bar {
    height: 100%;
    border-radius: 9px;
}
.hb-val {
    font: 500 12px var(--m);
    text-align: right;
    color: var(--tx);
}

.tradeoff-card {
    display: flex;
    align-items: center;
    gap: 28px;
    flex-wrap: wrap;
    border: 1px solid var(--bd);
    background: var(--sf);
    border-radius: 10px;
    padding: 18px 22px;
    margin: 10px 0 24px;
}

/* Tombol Streamlit agar lebih bersih */
.stButton > button {
    border-radius: 7px;
    font-family: var(--ui);
    font-weight: 500;
    font-size: 13px;
}
.stButton > button[kind="primary"] {
    background-color: var(--ink);
    color: #FFFFFF;
    border-color: var(--ink);
}
.stButton > button[kind="primary"]:hover {
    background-color: #2B2E33;
    border-color: #2B2E33;
}

@media (max-width: 900px) {
    .kpi-grid { grid-template-columns: 1fr 1fr; }
    .kpi-cell:nth-child(2) { border-right: 0; }
}
</style>
""",
    unsafe_allow_html=True,
)

# ==========================================
# 1. FUNGSI PREPROCESSING (IDENTIK DGN COLAB)
# ==========================================
def strip_twitter_artifacts(text: str) -> str:
    s = str(text)
    s = re.sub(r"\\n", " ", s)
    s = re.sub(r"\\x[0-9a-fA-F]{2}", " ", s)
    s = re.sub(r"\b(?:USER|RT|URL)\b", " ", s)
    s = re.sub(r"http\S+|www\.\S+", " ", s)
    s = re.sub(r"@\w+", " ", s)
    s = s.strip().strip("'").strip('"')
    s = re.sub(r"\s+", " ", s).strip()
    return s


def extract_structural_features(text: str) -> dict:
    s = strip_twitter_artifacts(text)

    # 1. Pola sensor huruf-angka/simbol (misal: g0bl0k, b@ngs4t)
    has_leetspeak = int(
        bool(
            re.search(
                r"\b(?=[a-zA-Z0-9@*$]*[a-zA-Z])(?=[a-zA-Z0-9@*$]*[0-9@*$])[a-zA-Z0-9@*$]{3,}\b",
                s,
            )
        )
    )

    # 2. Rasio huruf kapital penuh terhadap total huruf alfabet
    alpha_chars = [c for c in s if c.isalpha()]
    upper_chars = [c for c in alpha_chars if c.isupper()]
    upper_ratio = len(upper_chars) / max(len(alpha_chars), 1)

    # 3. Jumlah tanda seru
    exclam_count = s.count("!")

    # 4. Pemanjangan huruf berlebih (3+ huruf identik berturut-turut)
    has_elongated = int(bool(re.search(r"([a-zA-Z])\1{2,}", s)))

    # 5. Panjang komentar (jumlah kata)
    word_count = len(s.split())

    return {
        "has_leetspeak_sensor": has_leetspeak,
        "upper_ratio": round(upper_ratio, 4),
        "exclam_count": exclam_count,
        "has_elongated": has_elongated,
        "word_count": word_count,
    }


def clean_text(text: str, kamus_alay: dict = None) -> str:
    s = strip_twitter_artifacts(text).lower()
    s = re.sub(r"[^a-z0-9\s]", " ", s)
    s = re.sub(r"([a-z])\1{2,}", r"\1", s)
    tokens = s.split()
    if kamus_alay:
        tokens = [kamus_alay.get(tok, tok) for tok in tokens]
    return " ".join(tokens).strip()


# ==========================================
# 2. MUAT ARTEFAK MODEL & EKSTRAK BOBOT KATA
# ==========================================
STOPWORDS_ID = {
    "yang", "dan", "ini", "itu", "di", "ke", "dari", "untuk", "dengan", "tidak",
    "tak", "gak", "ga", "nggak", "ngga", "yg", "aja", "saja", "sudah", "udah",
    "udh", "bisa", "ada", "akan", "juga", "kalo", "kalau", "tapi", "sama", "nya",
    "apa", "aku", "kamu", "dia", "kita", "kami", "mereka", "jadi", "lagi", "banget",
    "bgt", "sih", "deh", "nih", "kok", "kan", "yah", "ya", "dgn", "dlm", "utk",
    "pada", "atau", "oleh", "sebagai", "karena", "karna", "buat", "biar", "mau",
    "harus", "cuma", "cuman", "masih", "lebih", "sangat", "semua", "orang", "lu",
    "lo", "gw", "gue", "elo", "elu", "kau", "pun", "lah", "kah", "dong", "tuh",
    "kak", "min", "bang", "mas", "mbak", "bro", "sis", "nya", "saya", "anda",
    "video", "videonya", "konten", "kontennya", "komentar", "mending", "terus",
    "sangat", "agak", "kurang", "bagian", "dalam", "bukan", "jangan", "bikin",
    "punya", "gitu", "gini", "kayak", "kek", "kaya", "sama", "sekali", "emang",
    "memang", "sering", "baru", "lama", "tadi", "sekarang", "biar", "supaya",
}

LEET_TOKEN_RE = re.compile(
    r"^(?=[a-zA-Z0-9@*$]*[a-zA-Z])(?=[a-zA-Z0-9@*$]*[0-9@*$])[a-zA-Z0-9@*$]{3,}$"
)


def deobfuscate_token(tok: str) -> str:
    s = tok.lower()
    s = (
        s.replace("0", "o")
        .replace("4", "a")
        .replace("@", "a")
        .replace("3", "e")
        .replace("1", "i")
        .replace("!", "i")
        .replace("5", "s")
        .replace("$", "s")
        .replace("7", "t")
    )
    s = re.sub(r"[^a-z]", "", s)
    s = re.sub(r"([a-z])\1{2,}", r"\1", s)
    return s


@st.cache_resource
def load_artifacts():
    preprocessor = joblib.load(os.path.join("models", "preprocessor_cyberbullying.joblib"))
    model = joblib.load(os.path.join("models", "model_cyberbullying.joblib"))
    with open(os.path.join("models", "model_config.json"), "r", encoding="utf-8") as f:
        config = json.load(f)

    alay_dict = {}
    alay_path = os.path.join("models", "kamus_alay.json")
    if os.path.exists(alay_path):
        with open(alay_path, "r", encoding="utf-8") as f:
            alay_dict = json.load(f)

    return preprocessor, model, config, alay_dict


@st.cache_resource
def extract_tfidf_weights(_preprocessor, _model) -> dict:
    """Ambil bobot positif per kata/frasa dari LinearSVC (jika tersedia)."""
    weights = {}
    try:
        coefs = []
        if hasattr(_model, "calibrated_classifiers_"):
            for cc in _model.calibrated_classifiers_:
                est = getattr(cc, "estimator", None) or getattr(cc, "base_estimator", None)
                if est is not None and hasattr(est, "coef_"):
                    coefs.append(np.asarray(est.coef_).ravel())
        elif hasattr(_model, "coef_"):
            coefs.append(np.asarray(_model.coef_).ravel())

        if not coefs:
            return weights

        mean_coef = np.mean(coefs, axis=0)
        feat_names = _preprocessor.get_feature_names_out()
        if len(feat_names) != len(mean_coef):
            return weights

        num_feats = {
            "has_leetspeak_sensor",
            "upper_ratio",
            "exclam_count",
            "has_elongated",
            "word_count",
        }
        for name, val in zip(feat_names, mean_coef):
            token = name.split("__", 1)[-1]
            if token in num_feats:
                continue
            if float(val) > 0:
                weights[token] = float(val)
    except Exception:
        return {}
    return weights


try:
    preprocessor, model, config, alay_dict = load_artifacts()
    tfidf_weights = extract_tfidf_weights(preprocessor, model)
except FileNotFoundError as e:
    st.error(
        f"File tidak ditemukan: `{e.filename}`. "
        "Pastikan `preprocessor_cyberbullying.joblib`, `model_cyberbullying.joblib`, "
        "dan `model_config.json` ada di dalam folder `models/`."
    )
    st.stop()


# ==========================================
# 3. FUNGSI PREDIKSI & REKOMENDASI KATA FILTER
# ==========================================
ZONE_META = {
    "g": ("HIJAU - Aman", "Aman", "var(--g)"),
    "y": ("KUNING - Tinjau Manual", "Tinjau", "var(--y)"),
    "r": ("MERAH - Sembunyikan", "Disembunyikan", "var(--r)"),
}


def prob_to_zone_code(prob: float, t_kuning: float, t_merah: float) -> str:
    if prob >= t_merah:
        return "r"
    if prob >= t_kuning:
        return "y"
    return "g"


def predict_raw(texts: list) -> pd.DataFrame:
    rows = []
    for raw in texts:
        feats = extract_structural_features(raw)
        cleaned = clean_text(raw, alay_dict)
        rows.append({"text_clean": cleaned, **feats})

    feat_df = pd.DataFrame(rows)
    vec = preprocessor.transform(feat_df)
    probs = model.predict_proba(vec)[:, 1]

    return pd.DataFrame(
        {
            "Komentar Asli": texts,
            "Teks Bersih": feat_df["text_clean"],
            "Prob": probs,
            "Skor Toksisitas (%)": np.round(probs * 100, 2),
            "Leetspeak/Sensor": feat_df["has_leetspeak_sensor"],
            "Rasio Kapital (%)": np.round(feat_df["upper_ratio"] * 100, 1),
            "Tanda Seru": feat_df["exclam_count"],
            "Huruf Panjang": feat_df["has_elongated"],
            "Jumlah Kata": feat_df["word_count"],
        }
    )


def suggest_keywords_for_comment(raw_text: str, clean_str: str, zone_code: str) -> list:
    """Ekstrak kata/frasa pemicu + variasi leetspeak untuk filter komentar satuan."""
    if zone_code == "g":
        return []

    candidates = []  # (score, token_display)
    seen = set()

    # 1. Cek token mentah untuk menangkap variasi sensor / leetspeak
    raw_stripped = strip_twitter_artifacts(raw_text)
    raw_tokens = [re.sub(r"^[.,!?;:\"'()]+|[.,!?;:\"'()]+$", "", w) for w in raw_stripped.split()]

    for rt in raw_tokens:
        if len(rt) < 3:
            continue
        is_leet = bool(LEET_TOKEN_RE.match(rt))
        deobf = deobfuscate_token(rt)
        w_raw = tfidf_weights.get(rt.lower(), 0.0)
        w_deobf = tfidf_weights.get(deobf, 0.0) if deobf else 0.0
        best_w = max(w_raw, w_deobf)

        if is_leet and deobf and deobf not in STOPWORDS_ID:
            key = rt.lower()
            if key not in seen:
                seen.add(key)
                candidates.append((max(best_w, 0.85) + 0.5, rt))
            if deobf not in seen and len(deobf) >= 3:
                seen.add(deobf)
                candidates.append((max(best_w, 0.75), deobf))
        elif best_w >= 0.35 and rt.lower() not in STOPWORDS_ID:
            key = rt.lower()
            if key not in seen:
                seen.add(key)
                candidates.append((best_w, rt.lower()))

    # 2. Cek unigram & bigram dari teks bersih terhadap bobot LinearSVC
    clean_tokens = [t for t in clean_str.split() if len(t) >= 3]
    for tok in clean_tokens:
        if tok in STOPWORDS_ID or tok in seen:
            continue
        w = tfidf_weights.get(tok, 0.0)
        if w >= 0.35:
            seen.add(tok)
            candidates.append((w, tok))

    for i in range(len(clean_tokens) - 1):
        bg = f"{clean_tokens[i]} {clean_tokens[i + 1]}"
        if bg in seen:
            continue
        w = tfidf_weights.get(bg, 0.0)
        if w >= 0.45:
            seen.add(bg)
            candidates.append((w, bg))

    # Fallback jika model non-linear (bobot kosong) tapi komentar masuk zona kuning/merah
    if not candidates and clean_tokens:
        for tok in clean_tokens:
            if tok not in STOPWORDS_ID and tok not in seen:
                seen.add(tok)
                candidates.append((0.1, tok))
                if len(candidates) >= 3:
                    break

    candidates.sort(key=lambda x: x[0], reverse=True)
    return [tok for _, tok in candidates[:6]]


def generate_blocklist_recommendations(
    df_res: pd.DataFrame, top_n: int = 20, include_leet: bool = True
) -> tuple:
    """
    Menyusun daftar rekomendasi kata filter dari komentar Zona Merah dibanding Zona Hijau,
    sekaligus menghitung simulasi false positive pada komentar Zona Hijau.
    """
    df_red = df_res[df_res["ZoneCode"] == "r"]
    df_green = df_res[df_res["ZoneCode"] == "g"]

    if df_red.empty:
        return pd.DataFrame(), [], 0

    red_doc_freq = Counter()
    green_doc_freq = Counter()
    leet_variants = defaultdict(Counter)

    # Hitung document frequency di Zona Merah & tangkap variasi sensor mentah
    for _, row in df_red.iterrows():
        raw_s = strip_twitter_artifacts(row["Komentar Asli"])
        clean_toks = [t for t in str(row["Teks Bersih"]).split() if len(t) >= 3 and t not in STOPWORDS_ID]

        doc_terms = set(clean_toks)
        for rt in raw_s.split():
            tok_clean = re.sub(r"^[.,!?;:\"'()]+|[.,!?;:\"'()]+$", "", rt)
            if LEET_TOKEN_RE.match(tok_clean):
                deobf = deobfuscate_token(tok_clean)
                if len(deobf) >= 3 and deobf not in STOPWORDS_ID:
                    leet_variants[deobf][tok_clean.lower()] += 1
                    doc_terms.add(deobf)

        for term in doc_terms:
            red_doc_freq[term] += 1

    # Hitung document frequency di Zona Hijau
    green_docs_tokens = []
    for _, row in df_green.iterrows():
        raw_s = strip_twitter_artifacts(row["Komentar Asli"]).lower()
        clean_toks = set(str(row["Teks Bersih"]).split())
        raw_toks = set(re.findall(r"[a-z0-9@*$]+", raw_s))
        combined = clean_toks | raw_toks
        green_docs_tokens.append(combined)
        for term in clean_toks:
            if len(term) >= 3 and term not in STOPWORDS_ID:
                green_doc_freq[term] += 1

    records = []
    for term, fm in red_doc_freq.items():
        fh = green_doc_freq.get(term, 0)
        if fm <= fh and fm < 2:
            continue
        ratio = (fm + 1.0) / (fh + 1.0)
        svm_w = tfidf_weights.get(term, 0.0)
        score = ratio + max(svm_w, 0.0) * 1.5
        variants = [v for v, _ in leet_variants.get(term, Counter()).most_common(3)]
        risk = "Tinggi" if (fh == 0 and (fm >= 2 or svm_w >= 0.45)) or ratio >= 4.0 else "Sedang"

        records.append(
            {
                "Kata / Frasa": term,
                "Variasi Sensor": ", ".join(variants) if variants else "-",
                "_variants_list": variants,
                "Zona Merah": int(fm),
                "Zona Aman": int(fh),
                "Risiko": risk,
                "_score": round(score, 3),
            }
        )

    if not records:
        return pd.DataFrame(), [], 0

    rec_df = pd.DataFrame(records).sort_values(
        by=["_score", "Zona Merah"], ascending=[False, False]
    ).head(top_n)

    # Susun daftar kata final siap salin
    final_keywords = []
    seen_kw = set()
    for _, r in rec_df.iterrows():
        base = r["Kata / Frasa"]
        if base not in seen_kw:
            seen_kw.add(base)
            final_keywords.append(base)
        if include_leet:
            for v in r["_variants_list"]:
                if v not in seen_kw:
                    seen_kw.add(v)
                    final_keywords.append(v)

    # Simulasi False Positive nyata pada komentar Zona Hijau
    kw_set = set(final_keywords)
    fp_count = sum(1 for doc_toks in green_docs_tokens if doc_toks & kw_set)

    display_df = rec_df[["Kata / Frasa", "Variasi Sensor", "Zona Merah", "Zona Aman", "Risiko"]].reset_index(drop=True)
    return display_df, final_keywords, fp_count


# ==========================================
# 4. STATE AWAL & SIDEBAR KONFIGURASI 3-ZONA
# ==========================================
DEFAULT_MERAH = round(float(config.get("threshold_merah", 0.74)), 2)
DEFAULT_KUNING = round(float(config.get("threshold_kuning", 0.45)), 2)

if "t_merah" not in st.session_state:
    st.session_state["t_merah"] = DEFAULT_MERAH
if "t_kuning" not in st.session_state:
    st.session_state["t_kuning"] = min(DEFAULT_KUNING, round(DEFAULT_MERAH - 0.05, 2))


def reset_thresholds():
    st.session_state["t_merah"] = DEFAULT_MERAH
    st.session_state["t_kuning"] = min(DEFAULT_KUNING, round(DEFAULT_MERAH - 0.05, 2))


with st.sidebar:
    st.markdown('<div class="sb-logo"><i></i>Moderator</div>', unsafe_allow_html=True)

    model_name = config.get("model_name", "SVM (LinearSVC)")
    label_desc = config.get("label_desc", "HS | Abusive")
    alay_status = "aktif" if alay_dict else "tidak digunakan"

    st.markdown(
        f"""
        <div class="sb-h4" style="margin-top:0">Model aktif</div>
        <div class="sb-kv"><span>Algoritma</span><span>{html.escape(str(model_name))}</span></div>
        <div class="sb-kv"><span>Label</span><span>{html.escape(str(label_desc))}</span></div>
        <div class="sb-kv"><span>Fitur</span><span>TF-IDF + 5</span></div>
        <div class="sb-kv"><span>Kamus alay</span><span>{alay_status}</span></div>
        <div class="sb-h4">Ambang 3-zona</div>
        """,
        unsafe_allow_html=True,
    )

    t_merah = st.slider(
        "Batas merah (sembunyikan)",
        min_value=0.45,
        max_value=0.95,
        step=0.01,
        key="t_merah",
    )

    max_kuning = min(0.80, round(t_merah - 0.05, 2))
    if st.session_state["t_kuning"] > max_kuning:
        st.session_state["t_kuning"] = max_kuning

    t_kuning = st.slider(
        "Batas kuning (tinjau manual)",
        min_value=0.15,
        max_value=max_kuning,
        step=0.01,
        key="t_kuning",
    )

    st.button("Reset ke default", on_click=reset_thresholds)

    if abs(t_merah - DEFAULT_MERAH) > 0.001:
        st.markdown(
            f'<div class="sb-warn">Ambang berbeda dari titik optimal F0.5 ({DEFAULT_MERAH:.2f}). Precision bisa berubah.</div>',
            unsafe_allow_html=True,
        )

    a_pct = int(round(t_kuning * 100))
    b_pct = int(round(t_merah * 100))
    st.markdown(
        f"""
        <div class="sb-h4">Legenda</div>
        <div class="sb-leg-row"><i class="dot dot-g"></i><span>Aman</span><span>< {a_pct}%</span></div>
        <div class="sb-leg-row"><i class="dot dot-y"></i><span>Tinjau manual</span><span>{a_pct}–{max(b_pct - 1, a_pct)}%</span></div>
        <div class="sb-leg-row"><i class="dot dot-r"></i><span>Sembunyikan</span><span>≥ {b_pct}%</span></div>
        """,
        unsafe_allow_html=True,
    )

# ==========================================
# 5. HEADER UTAMA & 3 TAB
# ==========================================
st.markdown(
    """
    <p class="eye">Prototipe · Optimasi F0.5 · Sistem Moderasi 3-Zona</p>
    <h1 class="hero-title">Moderasi komentar cyberbullying Indonesia</h1>
    <p class="hero-sub">Klasifikasi TF-IDF + 5 fitur struktural. Setiap keputusan ditampilkan lengkap dengan alasan dan rekomendasi kata filternya.</p>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs(
    [
        "01  Simulasi live",
        "02  Dashboard CSV",
        "03  Evaluasi model",
    ]
)

# ==========================================
# TAB 01: SIMULASI LIVE & BEDAH KEPUTUSAN
# ==========================================
STARTER_COMMENTS = [
    ("rina.p", "Setuju banget kak, penjelasannya runtut dan gampang dipahami."),
    ("dimas_k", "Ah datanya kurang lengkap nih, masa gitu doang risetnya?"),
    ("sari.w", "Videonya bagus tapi audionya agak pelan ya"),
    ("bagas99", "TOLOL banget sihhh kontennya, mending berhenti aja deh"),
    ("anon_77", "Dasar g0bl0k otak gak dipake, b@ngs4t lu semua!!!"),
]

if "feed_comments" not in st.session_state:
    starter_preds = predict_raw([txt for _, txt in STARTER_COMMENTS])
    feed_list = []
    for idx, (user, _) in enumerate(STARTER_COMMENTS, start=1):
        row = starter_preds.iloc[idx - 1].to_dict()
        row["id"] = idx
        row["user"] = user
        feed_list.append(row)
    st.session_state["feed_comments"] = feed_list
    st.session_state["next_id"] = len(feed_list) + 1
    st.session_state["selected_id"] = len(feed_list)  # default pilih komentar terbaru
    st.session_state["overrides"] = {}
    st.session_state["revealed"] = {}

if "comment_input" not in st.session_state:
    st.session_state["comment_input"] = ""


def set_example_text(text_val: str):
    st.session_state["comment_input"] = text_val


def submit_new_comment():
    txt = st.session_state.get("comment_input", "").strip()
    if not txt:
        return
    pred_row = predict_raw([txt]).iloc[0].to_dict()
    cid = st.session_state["next_id"]
    pred_row["id"] = cid
    pred_row["user"] = "kamu"
    st.session_state["feed_comments"].append(pred_row)
    st.session_state["next_id"] += 1
    st.session_state["selected_id"] = cid
    st.session_state["comment_input"] = ""


with tab1:
    col_left, col_right = st.columns([1.22, 1.0], gap="large")

    with col_left:
        st.markdown(
            """
            <div class="post-card">
                <div class="av">E</div>
                <div>
                    <b>@edukasi_digital.id</b>
                    <span style="color:var(--tx2);font-size:12.5px"> · 2 jam lalu</span>
                    <p style="margin:4px 0 0;font-size:14px">
                        Bagaimana cara kita menyikapi hoaks dan ujaran kebencian di kolom komentar? Yuk diskusi sehat.
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        ex1, ex2, ex3 = st.columns(3)
        ex1.button(
            "Contoh: Aman",
            use_container_width=True,
            on_click=set_example_text,
            args=("Setuju banget kak, penjelasannya runtut dan gampang dipahami.",),
        )
        ex2.button(
            "Contoh: Kritik",
            use_container_width=True,
            on_click=set_example_text,
            args=("Ah datanya kurang lengkap nih, masa gitu doang risetnya?",),
        )
        ex3.button(
            "Contoh: Cyberbullying",
            use_container_width=True,
            on_click=set_example_text,
            args=("Dasar g0bl0k otak gak dipake, b@ngs4t lu semua!!!",),
        )

        st.text_area(
            "Tulis komentar:",
            key="comment_input",
            height=90,
            placeholder="Ketik atau tempel komentar netizen di sini...",
            label_visibility="collapsed",
        )
        st.button("Kirim & analisis", type="primary", on_click=submit_new_comment)

        st.markdown('<h2 class="sec-h2">Komentar</h2>', unsafe_allow_html=True)

        for item in reversed(st.session_state["feed_comments"]):
            cid = item["id"]
            auto_z = prob_to_zone_code(float(item["Prob"]), t_kuning, t_merah)
            z = st.session_state["overrides"].get(cid, auto_z)
            is_sel = st.session_state["selected_id"] == cid
            is_rev = st.session_state["revealed"].get(cid, False)

            _, short_lbl, _ = ZONE_META[z]
            blur_cls = "blur-text" if (z == "r" and not is_rev) else ""
            card_cls = f"cm-card cm-{z}" + (" cm-sel" if is_sel else "")

            note_html = ""
            if z == "y":
                note_html = '<div class="cm-note">Ditahan untuk tinjauan moderator</div>'
            elif z == "r":
                note_html = '<div class="cm-note">Disembunyikan otomatis: terindikasi cyberbullying</div>'
            elif cid in st.session_state["overrides"]:
                note_html = '<div class="cm-note">Diloloskan manual oleh moderator</div>'

            safe_user = html.escape(item["user"])
            safe_text = html.escape(item["Komentar Asli"])
            initial = safe_user[0].upper() if safe_user else "U"

            st.markdown(
                f"""
                <div class="{card_cls}">
                    <div class="av">{initial}</div>
                    <div style="flex:1;min-width:0">
                        <div class="cm-hd">
                            <b>{safe_user}</b>
                            <span class="cm-tag"><i class="dot dot-{z}"></i>{short_lbl} <code>{item['Skor Toksisitas (%)']:.1f}%</code></span>
                        </div>
                        <div class="cm-tx {blur_cls}">{safe_text}</div>
                        {note_html}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Baris tombol aksi per komentar
            if z == "y":
                b1, b2, b3, _ = st.columns([1.1, 1.3, 1.2, 1.8])
                if b1.button("Loloskan", key=f"lo_{cid}", use_container_width=True):
                    st.session_state["overrides"][cid] = "g"
                    st.rerun()
                if b2.button("Sembunyikan", key=f"sb_{cid}", use_container_width=True):
                    st.session_state["overrides"][cid] = "r"
                    st.rerun()
                if b3.button("Lihat detail", key=f"sel_{cid}", use_container_width=True):
                    st.session_state["selected_id"] = cid
                    st.rerun()
            elif z == "r":
                b1, b2, _ = st.columns([1.35, 1.2, 2.8])
                btn_lbl = "Tutup sensor" if is_rev else "Buka sensor"
                if b1.button(btn_lbl, key=f"rv_{cid}", use_container_width=True):
                    st.session_state["revealed"][cid] = not is_rev
                    st.rerun()
                if b2.button("Lihat detail", key=f"sel_{cid}", use_container_width=True):
                    st.session_state["selected_id"] = cid
                    st.rerun()
            else:
                b1, _ = st.columns([1.2, 4.0])
                if b1.button("Lihat detail", key=f"sel_{cid}", use_container_width=True):
                    st.session_state["selected_id"] = cid
                    st.rerun()

            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    with col_right:
        selected = next(
            (x for x in st.session_state["feed_comments"] if x["id"] == st.session_state["selected_id"]),
            st.session_state["feed_comments"][-1],
        )
        sel_id = selected["id"]
        auto_z = prob_to_zone_code(float(selected["Prob"]), t_kuning, t_merah)
        z = st.session_state["overrides"].get(sel_id, auto_z)
        _, short_lbl, color_var = ZONE_META[z]
        pct = float(selected["Skor Toksisitas (%)"])

        leet_hot = "dl-hot" if selected["Leetspeak/Sensor"] else ""
        ex_hot = "dl-hot" if int(selected["Tanda Seru"]) > 1 else ""
        el_hot = "dl-hot" if selected["Huruf Panjang"] else ""

        safe_clean = html.escape(str(selected["Teks Bersih"])) or "(kosong setelah normalisasi)"

        st.markdown(
            f"""
            <div class="detail-box">
                <p class="eye">Bedah keputusan · @{html.escape(selected['user'])}</p>
                <div style="display:flex;align-items:flex-end;gap:14px;flex-wrap:wrap">
                    <div class="big-score" style="color:{color_var}">{pct:.1f}<small>%</small></div>
                    <span class="pill" style="margin-bottom:6px"><i class="dot dot-{z}"></i>{short_lbl}</span>
                </div>
                <div class="bar-wrap">
                    <div class="bar-fill" style="width:{min(max(pct, 0), 100):.1f}%;background:{color_var}"></div>
                    <div class="bar-mk" style="left:{t_kuning * 100:.1f}%"><span>kuning {t_kuning:.2f}</span></div>
                    <div class="bar-mk" style="left:{t_merah * 100:.1f}%"><span>merah {t_merah:.2f}</span></div>
                </div>
                <div class="dl-row {leet_hot}"><span>Leetspeak / sensor</span><span>{'ya' if selected['Leetspeak/Sensor'] else 'tidak'}</span></div>
                <div class="dl-row"><span>Rasio kapital</span><span>{selected['Rasio Kapital (%)']:.1f}%</span></div>
                <div class="dl-row {ex_hot}"><span>Tanda seru</span><span>{int(selected['Tanda Seru'])}</span></div>
                <div class="dl-row {el_hot}"><span>Huruf memanjang</span><span>{'ya' if selected['Huruf Panjang'] else 'tidak'}</span></div>
                <div class="dl-row"><span>Jumlah kata</span><span>{int(selected['Jumlah Kata'])}</span></div>
                <p class="eye" style="margin-top:20px">Teks setelah normalisasi</p>
                <div class="mono-box">{safe_clean}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Panel Rekomendasi Kata Filter (Interaktif dengan Checkbox)
        suggested_kws = suggest_keywords_for_comment(
            selected["Komentar Asli"], str(selected["Teks Bersih"]), z
        )
        st.markdown('<p class="eye" style="margin-top:18px">Kata filter yang disarankan</p>', unsafe_allow_html=True)
        if suggested_kws:
            chosen_kws = []
            chk_cols = st.columns(min(len(suggested_kws), 3))
            for idx_kw, kw in enumerate(suggested_kws):
                col_c = chk_cols[idx_kw % len(chk_cols)]
                if col_c.checkbox(kw, value=True, key=f"kw_{sel_id}_{idx_kw}_{kw}"):
                    chosen_kws.append(kw)

            if chosen_kws:
                st.code(", ".join(chosen_kws), language=None)
                st.caption("Klik ikon salin di kanan atas kotak untuk menempel ke fitur Hidden Words.")
            else:
                st.caption("Centang minimal satu kata di atas untuk membentuk daftar filter.")
        else:
            st.caption("Tidak ada kata filter yang disarankan untuk komentar ini.")

# ==========================================
# TAB 02: DASHBOARD CSV & AUTO-BLOCKLIST
# ==========================================
with tab2:
    col_up1, col_up2 = st.columns([2.6, 1.0], gap="medium")
    with col_up1:
        uploaded_file = st.file_uploader(
            "Unggah file .csv berisi kumpulan komentar",
            type=["csv"],
        )
    with col_up2:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        sample_path = os.path.join("data", "sample", "sample_komentar_demo.csv")
        use_sample = st.button(
            "Pakai sampel demo",
            use_container_width=True,
            disabled=not os.path.exists(sample_path),
        )

    if use_sample and os.path.exists(sample_path):
        st.session_state["df_upload_active"] = pd.read_csv(sample_path)
        st.session_state["batch_source_name"] = "sample_komentar_demo.csv"
    elif uploaded_file is not None:
        try:
            df_up = pd.read_csv(uploaded_file)
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            df_up = pd.read_csv(uploaded_file, encoding="latin-1")
        st.session_state["df_upload_active"] = df_up
        st.session_state["batch_source_name"] = uploaded_file.name

    if "df_upload_active" in st.session_state:
        df_active = st.session_state["df_upload_active"]
        src_name = st.session_state.get("batch_source_name", "CSV")
        c_sel, c_btn = st.columns([2.2, 1.0])
        default_idx = list(df_active.columns).index("komentar") if "komentar" in df_active.columns else 0
        with c_sel:
            text_col = st.selectbox(
                f"Kolom teks komentar ({src_name} · {len(df_active):,} baris):",
                df_active.columns,
                index=default_idx,
            )
        with c_btn:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            run_batch = st.button("Jalankan moderasi", type="primary", use_container_width=True)

        if run_batch:
            with st.spinner("Menganalisis komentar..."):
                texts = df_active[text_col].fillna("").astype(str).tolist()
                st.session_state["batch_raw_df"] = predict_raw(texts)

    if "batch_raw_df" in st.session_state:
        # Hitung ulang zona secara live mengikuti slider sidebar
        df_res = st.session_state["batch_raw_df"].copy()
        df_res["ZoneCode"] = [prob_to_zone_code(p, t_kuning, t_merah) for p in df_res["Prob"]]
        df_res["Zona Moderasi"] = [ZONE_META[z][0] for z in df_res["ZoneCode"]]

        total = len(df_res)
        n_g = int((df_res["ZoneCode"] == "g").sum())
        n_y = int((df_res["ZoneCode"] == "y").sum())
        n_r = int((df_res["ZoneCode"] == "r").sum())

        st.markdown(
            f"""
            <div class="kpi-grid">
                <div class="kpi-cell"><small>Total komentar</small><b>{total:,}</b><em> </em></div>
                <div class="kpi-cell"><small><i class="dot dot-g"></i>Aman</small><b>{n_g:,}</b><em>{n_g / max(total, 1) * 100:.1f}%</em></div>
                <div class="kpi-cell"><small><i class="dot dot-y"></i>Tinjau manual</small><b>{n_y:,}</b><em>{n_y / max(total, 1) * 100:.1f}%</em></div>
                <div class="kpi-cell"><small><i class="dot dot-r"></i>Sembunyikan</small><b>{n_r:,}</b><em>{n_r / max(total, 1) * 100:.1f}%</em></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Grafik Distribusi Zona & Kata Dominan Zona Merah
        g1, g2 = st.columns(2, gap="large")
        with g1:
            st.markdown('<h2 class="sec-h2">Distribusi zona</h2>', unsafe_allow_html=True)
            bars_html = ""
            for lbl, cnt, col_var in [
                ("Aman", n_g, "var(--g)"),
                ("Tinjau manual", n_y, "var(--y)"),
                ("Sembunyikan", n_r, "var(--r)"),
            ]:
                w_pct = cnt / max(total, 1) * 100
                bars_html += (
                    f'<div class="hb-row"><span>{lbl}</span>'
                    f'<div class="hb-track"><div class="hb-bar" style="width:{w_pct:.1f}%;background:{col_var}"></div></div>'
                    f'<b class="hb-val">{cnt}</b></div>'
                )
            st.markdown(bars_html, unsafe_allow_html=True)

        with g2:
            st.markdown('<h2 class="sec-h2">Kata dominan di zona merah</h2>', unsafe_allow_html=True)
            merah_texts = df_res[df_res["ZoneCode"] == "r"]["Teks Bersih"]
            all_words = [
                w
                for line in merah_texts
                for w in str(line).split()
                if len(w) > 2 and w not in STOPWORDS_ID
            ]
            if all_words:
                top_w = Counter(all_words).most_common(8)
                mx = top_w[0][1]
                w_html = ""
                for w_tok, cnt in top_w:
                    w_pct = cnt / max(mx, 1) * 100
                    w_html += (
                        f'<div class="hb-row"><span>{html.escape(w_tok)}</span>'
                        f'<div class="hb-track"><div class="hb-bar" style="width:{w_pct:.1f}%;background:var(--ink)"></div></div>'
                        f'<b class="hb-val">{cnt}</b></div>'
                    )
                st.markdown(w_html, unsafe_allow_html=True)
            else:
                st.info("Belum ada kata dominan pada Zona Merah di ambang batas saat ini.")

        # --- FITUR REKOMENDASI KATA FILTER (AUTO-BLOCKLIST GENERATOR) ---
        st.markdown('<h2 class="sec-h2" style="margin-top:28px">Rekomendasi kata filter</h2>', unsafe_allow_html=True)
        opt1, opt2, _ = st.columns([1.2, 1.8, 2.0])
        with opt1:
            top_n = st.selectbox("Tampilkan kata teratas:", [10, 20, 30], index=1)
        with opt2:
            st.markdown("<div style='height:30px'></div>", unsafe_allow_html=True)
            include_leet = st.checkbox("Sertakan variasi sensor (leetspeak)", value=True)

        rec_df, final_kws, fp_count = generate_blocklist_recommendations(
            df_res, top_n=top_n, include_leet=include_leet
        )

        if not rec_df.empty:
            st.dataframe(rec_df, use_container_width=True, hide_index=True)

            kw_comma = ", ".join(final_kws)
            st.code(kw_comma, language=None)
            st.caption(
                f"Simulasi false positive: sekitar **{fp_count}** dari {n_g} komentar zona aman "
                "berpotensi ikut terblokir jika seluruh kata di atas dipasang ke filter otomatis."
            )

            b_txt, b_csv, _ = st.columns([1.0, 1.0, 2.5])
            b_txt.download_button(
                "Unduh daftar (.txt)",
                data="\n".join(final_kws).encode("utf-8"),
                file_name="rekomendasi_kata_filter.txt",
                mime="text/plain",
                type="primary",
                use_container_width=True,
            )
            b_csv.download_button(
                "Unduh audit (.csv)",
                data=rec_df.to_csv(index=False).encode("utf-8-sig"),
                file_name="audit_rekomendasi_kata_filter.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.info("Tidak ada kata spesifik di Zona Merah yang dapat direkomendasikan sebagai filter.")

        # --- TABEL HASIL MODERASI & EKSPOR ---
        st.markdown('<h2 class="sec-h2" style="margin-top:28px">Hasil moderasi</h2>', unsafe_allow_html=True)
        filter_zona = st.multiselect(
            "Filter zona:",
            options=["MERAH - Sembunyikan", "KUNING - Tinjau Manual", "HIJAU - Aman"],
            default=["MERAH - Sembunyikan", "KUNING - Tinjau Manual", "HIJAU - Aman"],
        )
        display_cols = [
            "Komentar Asli",
            "Skor Toksisitas (%)",
            "Zona Moderasi",
            "Leetspeak/Sensor",
            "Rasio Kapital (%)",
            "Tanda Seru",
            "Jumlah Kata",
        ]
        df_filtered = df_res[df_res["Zona Moderasi"].isin(filter_zona)][display_cols]
        st.dataframe(df_filtered, use_container_width=True, height=320, hide_index=True)

        dl1, dl2, _ = st.columns([1.3, 1.5, 1.7])
        df_aman = df_res[df_res["ZoneCode"] == "g"][display_cols]
        df_toksik = df_res[df_res["ZoneCode"] != "g"][display_cols]

        dl1.download_button(
            "Unduh CSV komentar aman",
            data=df_aman.to_csv(index=False).encode("utf-8-sig"),
            file_name="komentar_aman_bersih.csv",
            mime="text/csv",
            use_container_width=True,
        )
        dl2.download_button(
            "Unduh CSV antrean tinjau & blokir",
            data=df_toksik.to_csv(index=False).encode("utf-8-sig"),
            file_name="komentar_terindikasi_cyberbullying.csv",
            mime="text/csv",
            use_container_width=True,
        )
    else:
        st.info("Unggah file CSV atau klik **Pakai sampel demo** untuk melihat analitik 3-Zona dan rekomendasi kata filter.")

# ==========================================
# TAB 03: EVALUASI & EDA MODEL
# ==========================================
with tab3:
    st.markdown('<h2 class="sec-h2" style="margin-top:6px">Perbandingan 4 algoritma (data uji 20%)</h2>', unsafe_allow_html=True)
    metrics_data = config.get("metrics_summary", [])
    if metrics_data:
        df_metrics = pd.DataFrame(metrics_data)
        st.dataframe(df_metrics, use_container_width=True, hide_index=True)
    else:
        st.info("Ringkasan metrik belum tersedia di `models/model_config.json`.")

    # Sorotan Trade-off F0.5
    st.markdown('<h2 class="sec-h2">Trade-off optimasi F0.5</h2>', unsafe_allow_html=True)
    prec_default = config.get("precision_default", 86.66)
    prec_opt = config.get("precision_optimal", 93.15)
    st.markdown(
        f"""
        <div class="tradeoff-card">
            <div>
                <small style="color:var(--tx2);font-size:12.5px">Precision @ ambang standar (0,50)</small>
                <div class="big-score" style="font-size:36px;margin-top:4px">{float(prec_default):.2f}<small>%</small></div>
            </div>
            <span style="font-size:24px;color:var(--tx2)">→</span>
            <div>
                <small style="color:var(--tx2);font-size:12.5px">Precision @ ambang optimal F0.5 ({DEFAULT_MERAH:.2f})</small>
                <div class="big-score" style="font-size:36px;margin-top:4px;color:var(--g)">{float(prec_opt):.2f}<small>%</small></div>
            </div>
            <div style="flex:1;min-width:220px;font-size:13px;color:var(--tx2);line-height:1.5">
                Menaikkan ambang Zona Merah menekan kesalahan blokir (<i>False Positive</i>) terhadap komentar aman,
                sementara kasus berprobabilitas menengah tetap ditampung di Zona Kuning untuk tinjauan manual.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<h2 class="sec-h2">Visualisasi evaluasi model</h2>', unsafe_allow_html=True)
    eval_imgs = [
        ("eval_1_confusion_matrix.png", "Confusion Matrix 4 Metode (Threshold F0.5 Optimal)"),
        ("eval_2_perbandingan_model.png", "Grafik Perbandingan Metrik Evaluasi 4 Metode"),
        ("eval_3_feature_importance.png", "Top 20 Feature Importance (Random Forest)"),
    ]
    found_eval = False
    for fname, caption in eval_imgs:
        fpath = os.path.join("assets", fname)
        if os.path.exists(fpath):
            found_eval = True
            st.image(fpath, caption=caption, use_container_width=True)
    if not found_eval:
        st.caption("Gambar evaluasi (`eval_*.png`) belum ditemukan di folder `assets/`.")

    st.markdown('<h2 class="sec-h2" style="margin-top:28px">Exploratory Data Analysis (EDA)</h2>', unsafe_allow_html=True)
    eda_imgs = [
        ("eda_1_distribusi_kelas.png", "Distribusi Kelas Data Mentah vs Data Bersih Unik"),
        ("eda_2_rincian_label_asli.png", "Rincian Tingkat Keparahan & Sasaran Serangan"),
        ("eda_3_fitur_struktural.png", "Perbandingan Sinyal Fitur Struktural Antar Kelas"),
        ("eda_4_panjang_kata.png", "Distribusi Jumlah Kata per Komentar"),
    ]
    col_e1, col_e2 = st.columns(2, gap="medium")
    found_eda = False
    for idx, (fname, caption) in enumerate(eda_imgs):
        fpath = os.path.join("assets", fname)
        if os.path.exists(fpath):
            found_eda = True
            target_col = col_e1 if idx % 2 == 0 else col_e2
            target_col.image(fpath, caption=caption, use_container_width=True)
    if not found_eda:
        st.caption("Gambar EDA (`eda_*.png`) belum ditemukan di folder `assets/`.")