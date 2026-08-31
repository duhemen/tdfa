import pandas as pd
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from src.local_ai import LocalAIProcessor

class DataAnalyzer:
    def __init__(self):
        self.kata_positif = ["meningkat", "menguat", "damai", "tumbuh", "surplus", "sukses", "aman", "inovasi", "kerja sama", "festival", "pulih"]
        self.kata_negatif = ["inflasi", "turun", "melemah", "konflik", "perang", "ketegangan", "sanksi", "krisis", "ancaman", "gagal", "bencana"]
        
        # Daftar Stopwords Indonesia & Inggris yang lengkap
        self.stopwords = set("""
        yang dan di ke dari untuk pada dengan dalam ini itu tidak akan bisa para sebagai adalah
        atau juga saat saatnya hanya bisa lebih harus masih sangat ada pun namun jika karena agar
        oleh secara tersebut bagi suatu setelah sebelum sedang menjadi telah selama tentang terhadap
        the and of to in is it for on with as by at from up about into over after has have was were
        be been being a an or not but this that are their they them his her its our your we you i
        """.split())

        # 🚨 PENTING: Inisialisasi AI Processor di sini!
        self.ai_processor = LocalAIProcessor()

    def _kalkulasi_sentimen(self, teks):
        teks_lower = str(teks).lower()
        skor = 0.0
        for kata in self.kata_positif:
            if kata in teks_lower: skor += 0.2
        for kata in self.kata_negatif:
            if kata in teks_lower: skor -= 0.2
        return round(max(min(skor, 1.0), -1.0), 2)

    def _bersihkan_teks(self, teks):
        # Hapus tanda baca, ubah ke lowercase
        teks = re.sub(r'[^\w\s]', '', str(teks).lower())
        # Hapus stopwords dan kata yang kurang dari 3 karakter
        kata_list = [kata for kata in teks.split() if kata not in self.stopwords and len(kata) > 2]
        return " ".join(kata_list)

    def analyze(self, df):
        if df.empty:
            df["Analisis Sentimen"] = []
            df["Kata Kunci Utama"] = []
            df["AI_Predicted_Category"] = []
            return df

        print("📊 TDFA Analyzer: Menghitung sentimen, kata kunci, dan AI Prediction...")

        df["Analisis Sentimen"] = df["Judul Berita"].apply(self._kalkulasi_sentimen)

        try:
            corpus = df["Judul Berita"].apply(self._bersihkan_teks).tolist()
            vectorizer = TfidfVectorizer(max_features=5)
            X = vectorizer.fit_transform(corpus)
            words = vectorizer.get_feature_names_out()
            kata_kunci_list = []
            for i in range(len(corpus)):
                row = X.getrow(i).toarray()[0]
                top_indices = row.argsort()[-2:][::-1]
                top_words = [words[idx] for idx in top_indices if row[idx] > 0]
                kata_kunci_list.append(", ".join(top_words) if top_words else "Umum")
            df["Kata Kunci Utama"] = kata_kunci_list
        except:
            df["Kata Kunci Utama"] = "Umum"

        print("🤖 Meminta AI Local klasifikasi (Loop 1 judul per request, Anti-Timeout)...")
        judul_list = df["Judul Berita"].tolist()
        ai_predictions = []
        
        for i, judul in enumerate(judul_list):
            if (i + 1) % 10 == 0:
                print(f"   ⏳ Proses AI: {i+1}/{len(judul_list)} judul...")
            
            hasil = self.ai_processor.predict_single(judul, timeout=120)
            ai_predictions.append(hasil)
            
            # Jika AI mati total di awal
            if i == 0 and hasil == "N/A":
                print("❌ Ollama tidak merespons, menandai semua N/A.")
                ai_predictions = ["N/A"] * len(judul_list)
                break

        if len(ai_predictions) != len(df):
            ai_predictions = ["N/A"] * len(df)
        
        df["AI_Predicted_Category"] = ai_predictions
        return df