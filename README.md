# Sistem Moderasi Komentar Cyberbullying Indonesia (3-Zona)

Prototipe aplikasi web berbasis **Streamlit** untuk mendeteksi dan memoderasi komentar *cyberbullying* / ujaran kebencian berbahasa Indonesia menggunakan kombinasi **TF-IDF (Unigram–Bigram)** dan **5 Fitur Struktural** (*leetspeak*/sensor huruf-angka, rasio huruf kapital, jumlah tanda seru, pemanjangan huruf, dan panjang kata) dengan optimasi ambang batas **$F_{0.5}$**.

## Struktur Direktori

```text
cyberbullying-project/
├── app.py                              # Aplikasi web utama Streamlit
├── requirements.txt                    # Daftar dependensi library Python
├── README.md                           # Dokumentasi proyek
├── .gitignore                          # Daftar file yang diabaikan Git
├── notebooks/
│   └── train_model.ipynb               # Notebook eksperimen & pelatihan 4 model
├── data/
│   ├── raw/data.csv                    # Dataset mentah
│   ├── processed/                      # Dataset bersih hasil preprocessing
│   └── sample/sample_komentar_demo.csv # Sampel CSV untuk demo dashboard
├── models/
│   ├── preprocessor_cyberbullying.joblib
│   ├── model_cyberbullying.joblib
│   └── model_config.json
└── assets/                             # Grafik EDA dan evaluasi model (.png)