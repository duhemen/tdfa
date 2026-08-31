import requests
import json
import re
import time

class LocalAIProcessor:
    def __init__(self, model_name="qwen2.5:7b-instruct"):
        self.model_name = model_name
        self.ollama_url = "http://localhost:11434/api/generate"

    def _parse_json_from_text(self, text):
        match = re.search(r'\[.*?\]', text, re.DOTALL)
        if match:
            json_str = match.group(0)
            try:
                return json.loads(json_str)
            except json.JSONDecodeError:
                import ast
                try:
                    return ast.literal_eval(json_str)
                except:
                    return None
        return None

    def predict_single(self, title, timeout=120):
        # Prompt dibuat SANGAT pendek agar model langsung menjawab 1 kata
        prompt = (
            f"Klasifikasikan kategori berita berikut.\n"
            f"Kembalikan HANYA satu kata dari daftar: Geopolitik, Ekonomi, Militer, Politik, Sosial Budaya, Life Style.\n"
            f"Jangan tambahkan teks lain.\n\n"
            f"Judul: \"{title}\"\n\n"
            f"Kategori:"
        )

        # 🔁 FITUR RETRY: Coba 3 kali jika timeout/gagal
        for attempt in range(3):
            try:
                payload = {
                    "model": self.model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 16, # Batasi output hanya 16 token (cukup 1 kata)
                        "num_gpu": -1,
                        "num_thread": 8,
                        "num_ctx": 1024
                    },
                    "keep_alive": "30m"
                }
                
                response = requests.post(self.ollama_url, json=payload, timeout=timeout)
                
                if response.status_code == 200:
                    raw_text = response.json().get("response", "").strip()
                    
                    # Cari kata kategori yang valid
                    valid_categories = ["Geopolitik", "Ekonomi", "Militer", "Politik", "Sosial Budaya", "Life Style"]
                    for cat in valid_categories:
                        if cat.lower() in raw_text.lower():
                            return cat
                    
                    parsed = self._parse_json_from_text(raw_text)
                    if isinstance(parsed, list) and parsed:
                        item = parsed[0]
                        if isinstance(item, str):
                            return item
                        elif isinstance(item, dict):
                            return item.get("category", "N/A")
                    
                    return "N/A"
                    
            except requests.exceptions.Timeout:
                if attempt < 2:
                    time.sleep(2) # Tunggu 2 detik sebelum retry
                    continue
                else:
                    print(f"⚠️ Timeout untuk judul: {title[:30]}...")
                    return "N/A"
            except requests.exceptions.ConnectionError:
                return "N/A" # Ollama mati
            except Exception as e:
                print(f"⚠️ Error: {e}")
                if attempt < 2:
                    time.sleep(2)
                    continue
                return "N/A"
                
        return "N/A"

    def predict_categories(self, titles, timeout=120):
        predictions = []
        for title in titles:
            result = self.predict_single(title, timeout)
            predictions.append(result)
        return predictions