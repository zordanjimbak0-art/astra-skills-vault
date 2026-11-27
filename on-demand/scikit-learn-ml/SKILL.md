---
name: scikit-learn-ml
description: "Machine learning klasik Scikit-learn, preprocessing."
---

# Scikit-Learn Classical Machine Learning

Modul keahlian machine learning klasik end-to-end menggunakan Scikit-learn: rekayasa fitur (*feature engineering*), pipeline otomatisasi, algoritma klasifikasi, regresi, pengelompokan (*clustering*), validasi silang (*cross-validation*), dan optimasi hiperparameter.

## Deskripsi
Keahlian ini mencakup implementasi standar industri pembelajaran mesin terawasi (*supervised*) dan tak terawasi (*unsupervised*) berbasis Scikit-learn. Mencakup penyusunan pipeline terpadu (`Pipeline`, `ColumnTransformer`) untuk mencegah kebocoran data (*data leakage*), encoding variabel kategorikal, penskalaan numerik, reduksi dimensi (PCA), pelatihan model ansambel (Random Forest, Gradient Boosting), regularisasi (Ridge, Lasso, ElasticNet), evaluasi metrik diagnostik komprehensif, serta persistensi artefak model.

## Kapan Menggunakan
- **Pemodelan Prediktif Tabular:** Memprediksi churn pemain, skor performa, perkiraan harga, atau estimasi waktu penyelesaian level.
- **Klasifikasi Multi-Kelas & Biner:** Deteksi kecurangan (fraud/anti-cheat), kategorisasi status error sistem, atau klasifikasi sentimen teks ringkas.
- **Segmentasi & Deteksi Anomali:** Segmentasi profil gamer menggunakan KMeans/DBSCAN, atau identifikasi anomali log dengan Isolation Forest.
- **Baseline Model Cepat:** Membangun baseline ML dengan inferensi ultra-ringan sebelum memutuskan menggunakan arsitektur deep learning yang kompleks.

## Prosedur Standar Eksekusi

### 1. Desain Preprocessing Pipeline Terisolasi
Gunakan `ColumnTransformer` agar data train dan test tidak mengalami kebocoran data:
```python
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import train_test_split

# Pembagian data
X = df.drop(columns=["target"])
y = df["target"]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)

# Kolom numerik dan kategorikal
num_features = X.select_dtypes(include=[np.number]).columns.tolist()
cat_features = X.select_dtypes(exclude=[np.number]).columns.tolist()

# Transformer pipeline
num_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

cat_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="constant", fill_value="missing")),
    ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False))
])

preprocessor = ColumnTransformer(transformers=[
    ("num", num_transformer, num_features),
    ("cat", cat_transformer, cat_features)
])
```

### 2. Pembangunan End-to-End Pipeline & Estimator
Gabungkan langkah pra-pemrosesan dengan model machine learning:
```python
full_pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", HistGradientBoostingClassifier(random_state=42))
])

# Training model
full_pipeline.fit(X_train, y_train)
```

### 3. Cross-Validation & Hyperparameter Tuning
Optimasi parameter model dengan `RandomizedSearchCV` atau `HalvingGridSearchCV`:
```python
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold

param_distributions = {
    "classifier__learning_rate": [0.01, 0.05, 0.1, 0.2],
    "classifier__max_iter": [100, 200, 300],
    "classifier__max_leaf_nodes": [15, 31, 63],
    "classifier__min_samples_leaf": [10, 20, 50]
}

cv_strategy = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

search = RandomizedSearchCV(
    estimator=full_pipeline,
    param_distributions=param_distributions,
    n_iter=20,
    scoring="roc_auc",
    cv=cv_strategy,
    n_jobs=-1,
    random_state=42
)
search.fit(X_train, y_train)

best_model = search.best_estimator_
print("Best Hyperparameters:", search.best_params_)
print("CV ROC-AUC:", search.best_score_)
```

### 4. Evaluasi Diagnostik Komprehensif
Evaluasi performa model pada data uji yang belum pernah dilihat:
```python
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score

y_pred = best_model.predict(X_test)
y_prob = best_model.predict_proba(X_test)[:, 1]

print("Classification Report:\n", classification_report(y_test, y_pred))
print("ROC-AUC Score:", roc_auc_score(y_test, y_prob))
print("Confusion Matrix:\n", confusion_matrix(y_test, y_pred))
```

### 5. Penyimpanan & Pemuatan Model (Persistensi Artefak)
Simpan model terlatih secara aman untuk produksi menggunakan `joblib`:
```python
import joblib

# Serialisasi pipeline lengkap beserta skema pra-pemrosesannya
joblib.dump(best_model, "artifacts/production_model_pipeline.joblib", compress=3)

# Pemuatan kembali saat runtime inferensi
loaded_model = joblib.load("artifacts/production_model_pipeline.joblib")
prediction = loaded_model.predict(new_data_df)
```

## Best Practices
- **Karantina Preprocessing dalam Pipeline:** Jangan pernah memanggil `fit` atau `fit_transform` pada keseluruhan dataset sebelum memisahkannya menjadi train dan test set, karena akan mengakibatkan kebocoran distribusi target atau fitur.
- **Pilih Metrik Evaluasi yang Tepat:** Hindari mengandalkan akurasi (*accuracy*) pada dataset tidak seimbang (*imbalanced dataset*); gunakan F1-score makro, Precision-Recall AUC (PR-AUC), atau Balanced Accuracy.
- **Pertimbangkan Skalabilitas Algoritma:** Untuk dataset jutaan baris, gunakan `HistGradientBoostingClassifier` atau model linear berbasis SGD (`SGDClassifier`) daripada `SVC(kernel='rbf')` yang kompleksitas komputasinya kuadratik.
- **Reproduksibilitas Eksperimen:** Tetapkan argumen `random_state` secara konsisten pada setiap proses pemisahan train/test, cross-validation split, dan inisialisasi estimator.

## Referensi Tools
- **Pustaka Utama:** `scikit-learn`, `joblib`
- **Model Eksternal Terintegrasi:** `xgboost`, `lightgbm`, `catboost`
- **Interpretasi Model:** `shap`, `lime`, `permutation_importance`
