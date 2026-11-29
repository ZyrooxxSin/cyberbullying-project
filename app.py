import os
import re
import json
from collections import Counter

import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Auto-Moderator Cyberbullying 3-Zona",
    page_icon="🛡️",
    layout="wide",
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
    has_leetspeak = int(bool(re.search(
        r"\b(?=[a-zA-Z0-9@*$]*[a-zA-Z])(?=[a-zA-Z0-9@*$]*[0-9@*$])[a-zA-Z0-9@*$]{3,}\b", s
    )))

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
# 2. MUAT ARTEFAK MODEL DARI FOLDER models/
# ==========================================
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

try:
    preprocessor, model, config, alay_dict = load_artifacts()
except FileNotFoundError as e:
    st.error(
        f"File tidak ditemukan: `{e.filename}`. "
        "Pastikan `preprocessor_cyberbullying.joblib`, `model_cyberbullying.joblib`, "
        "dan `model_config.json` ada di dalam folder `models/`."
    )
    st.stop()

def classify_zone(prob: float, t_kuning: float, t_merah: float) -> str:
    if prob >= t_merah:
        return "MERAH - Sembunyikan"
    elif prob >= t_kuning:
        return "KUNING - Tinjau Manual"
    return "HIJAU - Aman"

def predict_texts(texts: list, t_kuning: float, t_merah: float) -> pd.DataFrame:
    rows = []
    for raw in texts:
        feats = extract_structural_features(raw)
        cleaned = clean_text(raw, alay_dict)
        rows.append({"text_clean": cleaned, **feats})

    feat_df = pd.DataFrame(rows)
    vec = preprocessor.transform(feat_df)
    probs = model.predict_proba(vec)[:, 1]

    return pd.DataFrame({
        "Komentar Asli": texts,
        "Teks Bersih": feat_df["text_clean"],
        "Skor Toksisitas (%)": np.round(probs * 100, 2),
        "Zona Moderasi": [classify_zone(p, t_kuning, t_merah) for p in probs],
        "Leetspeak/Sensor": feat_df["has_leetspeak_sensor"],
        "Rasio Kapital (%)": np.round(feat_df["upper_ratio"] * 100, 1),
        "Tanda Seru": feat_df["exclam_count"],
        "Huruf Panjang": feat_df["has_elongated"],
        "Jumlah Kata": feat_df["word_count"],
    })

# ==========================================
# 3. SIDEBAR KONFIGURASI 3-ZONA
# ==========================================
with st.sidebar:
    st.header("⚙️ Informasi Model")
    st.markdown(f"**Model Utama:** `{config.get('model_name', 'SVM (LinearSVC)')}`")
    st.markdown(f"**Skema Label:** {config.get('label_desc', 'HS | Abusive')}")
    st.markdown(f"**Kamus Alay:** {'Aktif' if alay_dict else 'Tidak digunakan'}")
    st.divider()

    st.subheader("Ambang Batas 3-Zona (F0.5)")
    default_merah = float(config.get("threshold_merah", 0.65))
    default_kuning = float(config.get("threshold_kuning", 0.45))

    t_merah = st.slider("Batas Zona Merah (Sembunyikan)", 0.45, 0.95, default_merah, 0.01)
    t_kuning = st.slider(
        "Batas Zona Kuning (Tinjau Manual)",
        0.15,
        min(0.80, round(t_merah - 0.05, 2)),
        min(default_kuning, round(t_merah - 0.05, 2)),
        0.01,
    )

    st.caption(
        f"🟢 **Hijau:** < {t_kuning*100:.0f}%  \n"
        f"🟡 **Kuning:** {t_kuning*100:.0f}% – {t_merah*100:.0f}%  \n"
        f"🔴 **Merah:** ≥ {t_merah*100:.0f}%"
    )

# ==========================================
# 4. HEADER & 3 TAB UTAMA
# ==========================================
st.title("🛡️ Sistem Moderasi Komentar Cyberbullying Indonesia")
st.caption("Prototipe klasifikasi teks TF-IDF + Fitur Struktural dengan Moderasi 3-Zona (Optimasi F0.5)")

tab1, tab2, tab3 = st.tabs([
    "🔍 Cek Komentar Satuan",
    "📊 Dashboard Moderasi CSV",
    "📈 Evaluasi & EDA Model",
])

# ---------- TAB 1: CEK SATUAN ----------
with tab1:
    st.subheader("Uji Deteksi Komentar Secara Langsung")

    col_p1, col_p2, col_p3 = st.columns(3)
    if col_p1.button("Contoh: Komentar Aman", use_container_width=True):
        st.session_state["sample_input"] = "Keren banget penjelasannya kak, sangat membantu buat tugas kuliah!"
    if col_p2.button("Contoh: Kritik Wajar", use_container_width=True):
        st.session_state["sample_input"] = "Menurut saya argumen di video ini kurang tepat, sebaiknya dicek lagi datanya."
    if col_p3.button("Contoh: Cyberbullying + Sensor", use_container_width=True):
        st.session_state["sample_input"] = "Dasar g0bl0k otak gak dipake, b@ngs4t lu semua!!!"

    user_text = st.text_area(
        "Masukkan komentar media sosial:",
        value=st.session_state.get("sample_input", ""),
        height=110,
        placeholder="Ketik atau tempel komentar netizen di sini...",
    )

    if st.button("🔍 Analisis Komentar", type="primary"):
        if not user_text.strip():
            st.warning("Masukkan teks komentar terlebih dahulu.")
        else:
            res = predict_texts([user_text], t_kuning, t_merah).iloc[0]
            skor = res["Skor Toksisitas (%)"]
            zona = res["Zona Moderasi"]

            st.markdown("### Hasil Moderasi")
            if zona.startswith("MERAH"):
                st.error(f"🚨 **{zona}** — Probabilitas Cyberbullying/Toksik: **{skor}%**")
            elif zona.startswith("KUNING"):
                st.warning(f"⚠️ **{zona}** — Probabilitas Cyberbullying/Toksik: **{skor}%**")
            else:
                st.success(f"✅ **{zona}** — Probabilitas Cyberbullying/Toksik: **{skor}%**")

            st.progress(min(max(int(round(skor)), 0), 100))

            c1, c2, c3, c4, c5 = st.columns(5)
            c1.metric("Leetspeak/Sensor", "Ya" if res["Leetspeak/Sensor"] else "Tidak")
            c2.metric("Rasio Kapital", f"{res['Rasio Kapital (%)']}%")
            c3.metric("Tanda Seru", int(res["Tanda Seru"]))
            c4.metric("Huruf Memanjang", "Ya" if res["Huruf Panjang"] else "Tidak")
            c5.metric("Jumlah Kata", int(res["Jumlah Kata"]))

            st.info(f"**Hasil Normalisasi Teks (Masuk ke TF-IDF):** `{res['Teks Bersih']}`")

# ---------- TAB 2: UPLOAD CSV & DASHBOARD ----------
with tab2:
    st.subheader("Moderasi Massal & Dashboard Analitik Komentar")

    col_up1, col_up2 = st.columns([3, 1])
    with col_up1:
        uploaded_file = st.file_uploader("Unggah file CSV berisi kumpulan komentar", type=["csv"])
    with col_up2:
        st.write("")
        st.write("")
        sample_path = os.path.join("data", "sample", "sample_komentar_demo.csv")
        use_sample = st.button("📂 Pakai Sample Demo CSV", use_container_width=True, disabled=not os.path.exists(sample_path))

    df_upload = None
    if use_sample and os.path.exists(sample_path):
        df_upload = pd.read_csv(sample_path)
        st.session_state["df_upload_active"] = df_upload
    elif uploaded_file is not None:
        try:
            df_upload = pd.read_csv(uploaded_file)
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            df_upload = pd.read_csv(uploaded_file, encoding="latin-1")
        st.session_state["df_upload_active"] = df_upload

    if "df_upload_active" in st.session_state:
        df_active = st.session_state["df_upload_active"]
        st.write(f"Data aktif: **{len(df_active):,} baris**, **{len(df_active.columns)} kolom**.")
        default_idx = list(df_active.columns).index("komentar") if "komentar" in df_active.columns else 0
        text_col = st.selectbox("Pilih kolom yang berisi teks komentar:", df_active.columns, index=default_idx)

        if st.button("🚀 Jalankan Moderasi Massal", type="primary"):
            with st.spinner("Memproses dan mengklasifikasikan komentar..."):
                texts = df_active[text_col].fillna("").astype(str).tolist()
                st.session_state["batch_result"] = predict_texts(texts, t_kuning, t_merah)

    if "batch_result" in st.session_state:
        df_res = st.session_state["batch_result"]
        total = len(df_res)
        n_hijau = (df_res["Zona Moderasi"].str.startswith("HIJAU")).sum()
        n_kuning = (df_res["Zona Moderasi"].str.startswith("KUNING")).sum()
        n_merah = (df_res["Zona Moderasi"].str.startswith("MERAH")).sum()

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Komentar", f"{total:,}")
        m2.metric("🟢 Aman (Hijau)", f"{n_hijau:,}", f"{n_hijau/total*100:.1f}%")
        m3.metric("🟡 Tinjau Manual (Kuning)", f"{n_kuning:,}", f"{n_kuning/total*100:.1f}%")
        m4.metric("🔴 Sembunyikan (Merah)", f"{n_merah:,}", f"{n_merah/total*100:.1f}%")

        g1, g2 = st.columns(2)
        with g1:
            st.markdown("**Distribusi Zona Moderasi**")
            st.bar_chart(df_res["Zona Moderasi"].value_counts())

        with g2:
            st.markdown("**Top 10 Kata Paling Sering di Komentar Zona Merah**")
            merah_texts = df_res[df_res["Zona Moderasi"].str.startswith("MERAH")]["Teks Bersih"]
            all_words = [w for line in merah_texts for w in str(line).split() if len(w) > 2]
            if all_words:
                top_words_df = pd.DataFrame(Counter(all_words).most_common(10), columns=["Kata", "Frekuensi"]).set_index("Kata")
                st.bar_chart(top_words_df)
            else:
                st.info("Tidak ada komentar yang masuk Zona Merah.")

        st.markdown("**Daftar Hasil Moderasi**")
        filter_zona = st.multiselect(
            "Filter Zona:",
            options=["HIJAU - Aman", "KUNING - Tinjau Manual", "MERAH - Sembunyikan"],
            default=["MERAH - Sembunyikan", "KUNING - Tinjau Manual", "HIJAU - Aman"],
        )
        df_filtered = df_res[df_res["Zona Moderasi"].isin(filter_zona)]
        st.dataframe(df_filtered, use_container_width=True, height=320)

        dl1, dl2 = st.columns(2)
        df_aman = df_res[df_res["Zona Moderasi"].str.startswith("HIJAU")]
        df_toksik = df_res[~df_res["Zona Moderasi"].str.startswith("HIJAU")]

        dl1.download_button(
            "⬇️ Download CSV Komentar Aman (Bersih)",
            data=df_aman.to_csv(index=False).encode("utf-8-sig"),
            file_name="komentar_aman_bersih.csv",
            mime="text/csv",
            use_container_width=True,
        )
        dl2.download_button(
            "⬇️ Download CSV Komentar Tinjau & Blokir",
            data=df_toksik.to_csv(index=False).encode("utf-8-sig"),
            file_name="komentar_terindikasi_cyberbullying.csv",
            mime="text/csv",
            use_container_width=True,
        )

# ---------- TAB 3: EVALUASI & EDA MODEL ----------
with tab3:
    st.subheader("Perbandingan Performa 4 Metode (Data Uji 20%)")
    metrics_data = config.get("metrics_summary", [])
    if metrics_data:
        st.dataframe(pd.DataFrame(metrics_data), use_container_width=True)
    else:
        st.info("Ringkasan metrik belum tersedia di `models/model_config.json`.")

    st.divider()
    st.subheader("Visualisasi Evaluasi Model")
    eval_imgs = [
        ("eval_1_confusion_matrix.png", "Confusion Matrix 4 Metode (Threshold F0.5 Optimal)"),
        ("eval_2_perbandingan_model.png", "Grafik Perbandingan Metrik Evaluasi 4 Metode"),
        ("eval_3_feature_importance.png", "Top 20 Feature Importance (Random Forest)"),
    ]
    for fname, caption in eval_imgs:
        fpath = os.path.join("assets", fname)
        if os.path.exists(fpath):
            st.image(fpath, caption=caption, use_container_width=True)

    st.divider()
    st.subheader("Exploratory Data Analysis (EDA)")
    eda_imgs = [
        ("eda_1_distribusi_kelas.png", "Distribusi Kelas Data Mentah vs Data Bersih Unik"),
        ("eda_2_rincian_label_asli.png", "Rincian Tingkat Keparahan & Sasaran Serangan"),
        ("eda_3_fitur_struktural.png", "Perbandingan Sinyal Fitur Struktural Antar Kelas"),
        ("eda_4_panjang_kata.png", "Distribusi Jumlah Kata per Komentar"),
    ]
    col_e1, col_e2 = st.columns(2)
    for idx, (fname, caption) in enumerate(eda_imgs):
        fpath = os.path.join("assets", fname)
        if os.path.exists(fpath):
            target_col = col_e1 if idx % 2 == 0 else col_e2
            target_col.image(fpath, caption=caption, use_container_width=True)