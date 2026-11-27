---
name: nlp-text-processing
description: "Natural Language Processing (NLP) dengan spaCy/NLTK, tokenisasi, NER."
---

# Natural Language Processing (NLP) & Text Engineering

Modul keahlian rekayasa pemrosesan bahasa alami (NLP) modern dan klasik menggunakan spaCy, NLTK, dan Hugging Face: tokenisasi, normalisasi linguistik, pengenalan entitas bernama (NER), analisis sentimen, ekstraksi fitur semantik, dan klasifikasi teks.

## Deskripsi
Keahlian ini mencakup perancangan pipeline komputasi teks berbasis aturan maupun statistik/neural. Meliputi pembersihan teks skala masif (regex sanitization, tokenisasi, stop words handling, lemmatization), analisis morfologi dan sintaksis (Part-of-Speech / POS tagging, dependency parsing), ekstraksi entitas informasi spesifik (Named Entity Recognition), pembuatan representasi vektor teks (TF-IDF, sentence embeddings), hingga klasifikasi dokumen terarah.

## Kapan Menggunakan
- **Analisis Sentimen & Feedback:** Mengevaluasi ulasan pengguna, komentar komunitas, tiket komplain, atau umpan balik gamer secara otomatis.
- **Ekstraksi Informasi & NER:** Mengidentifikasi nama entitas karakter, lokasi, item, mata uang, atau kata sandi dari percakapan obrolan/log dialog.
- **Kategorisasi & Intent Classification:** Mengelompokkan perintah obrolan pemain, tiket dukungan pelanggan, atau artikel berita ke dalam taksonomi terdefinisi.
- **Pembersihan Korpus Data:** Pra-pemrosesan teks mentah sebelum proses pelatihan (*pre-training*) atau *fine-tuning* model bahasa besar (LLM).

## Prosedur Standar Eksekusi

### 1. Sanitasi & Normalisasi Teks Mentah
Lakukan pembersihan pola teks mengganggu dengan ekspresi reguler teroptimasi:
```python
import re
import unicodedata

def clean_text(raw_text: str) -> str:
    if not isinstance(raw_text, str):
        return ""
    # Normalisasi Unicode (NFKD)
    text = unicodedata.normalize("NFKD", raw_text)
    # Hapus URL
    text = re.sub(r"https?://\S+|www\.\S+", "", text)
    # Hapus tag HTML
    text = re.sub(r"<.*?>", "", text)
    # Hapus karakter non-alfanumerik berlebih tetapi pertahankan tanda baca esensial
    text = re.sub(r"[^a-zA-Z0-9\s.,!?-]", "", text)
    # Kolaps multi-spasi menjadi satu spasi
    text = re.sub(r"\s+", " ", text).strip()
    return text.lower()
```

### 2. Pipeline Linguistik Berperforma Tinggi dengan spaCy
Gunakan pipeline spaCy yang dioptimasi untuk parsing cepat dan ekstraksi POS/Lemmatization:
```python
import spacy

# Muat model bahasa (contoh: en_core_web_sm atau model transformer trf)
nlp = spacy.load("en_core_web_sm", disable=["parser"]) # Nonaktifkan parser jika hanya butuh lemma/tagging

def extract_linguistic_features(texts: list[str]):
    processed_tokens = []
    # Gunakan nlp.pipe untuk pemrosesan batch berkecepatan tinggi
    for doc in nlp.pipe(texts, batch_size=500, n_process=2):
        tokens = [
            token.lemma_ for token in doc 
            if not token.is_stop and not token.is_punct and not token.is_space
        ]
        processed_tokens.append(" ".join(tokens))
    return processed_tokens
```

### 3. Named Entity Recognition (NER)
Ekstraksi entitas penting seperti ORG, PERSON, GPE, DATE, atau entitas kustom:
```python
nlp_full = spacy.load("en_core_web_sm")
doc = nlp_full("Commander DAFFA deployed unit alpha at Neo Tokyo base on 2026-09-15.")

entities = [(ent.text, ent.label_) for ent in doc.ents]
print("Entities Found:", entities)
# Hasil: [('DAFFA', 'PERSON'), ('Neo Tokyo', 'GPE'), ('2026-09-15', 'DATE')]
```

### 4. Vektorisasi Fitur & Klasifikasi Teks
Bangun pipeline klasifikasi berbasis TF-IDF dan linear classifier berbobot ringan:
```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report

text_clf = Pipeline([
    ("tfidf", TfidfVectorizer(
        ngram_range=(1, 2),
        max_df=0.95,
        min_df=3,
        sublinear_tf=True
    )),
    ("clf", LogisticRegression(class_weight="balanced", max_iter=500))
])

# Training pipeline klasifikasi
text_clf.fit(train_texts, train_labels)
predictions = text_clf.predict(test_texts)
print(classification_report(test_labels, predictions))
```

### 5. Analisis Sentimen Berbasis Transformer Cepat
Untuk sentimen berbasis nuansa semantik mendalam, manfaatkan model Hugging Face:
```python
from transformers import pipeline

sentiment_analyzer = pipeline(
    "sentiment-analysis",
    model="distilbert-base-uncased-finetuned-sst-2-english",
    device=-1 # Set ke 0 jika CUDA GPU tersedia
)

sample_reviews = [
    "The graphic engine update makes gameplay incredibly smooth!",
    "Massive connection drops and stuttering audio during boss fight."
]
results = sentiment_analyzer(sample_reviews)
for text, res in zip(sample_reviews, results):
    print(f"Text: '{text}' -> {res['label']} ({res['score']:.4f})")
```

## Best Practices
- **Manfaatkan `nlp.pipe()` untuk Pemrosesan Batch:** Jangan memanggil `nlp(text)` dalam perulangan tunggal untuk ribuan dokumen. Gunakan generator `nlp.pipe(texts, batch_size=...)` dengan parameter multi-processing untuk memangkas waktu pemrosesan hingga 5x-10x.
- **Matikan Komponen Pipeline yang Tidak Dibutuhkan:** Selalu gunakan argumen `disable=['parser', 'ner']` saat hanya membutuhkan tokenisasi dan lematisasi dasar untuk menghemat CPU dan RAM secara signifikan.
- **Utamakan Lemmatization dibanding Stemming:** Hindari stemming agresif (PorterStemmer) yang memotong kata menjadi bentuk non-standar; gunakan lematisasi berbasis kamus yang mempertahankan makna leksikal kata.
- **Pertimbangkan Contextual Embeddings:** Untuk teks dengan banyak sarkasme, metafora, atau konteks dinamis, gunakan sentence-transformers (`all-MiniLM-L6-v2`) alih-alih TF-IDF murni.

## Referensi Tools
- **Pustaka Pemrosesan Teks:** `spacy`, `nltk`, `regex`
- **Machine Learning & Vektorisasi:** `scikit-learn`, `gensim`
- **Neural & Transformers:** `transformers`, `sentence-transformers`, `torch`
