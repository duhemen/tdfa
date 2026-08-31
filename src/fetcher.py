import os, json, ssl, urllib3
import requests, feedparser, pandas as pd
from datetime import datetime

# Matikan warning SSL yang mengganggu di terminal
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class FeedFetcher:
    def __init__(self, config_path=None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            config_path = os.path.join(base_dir, "config", "sources.json")
        self.config_path = config_path
        with open(self.config_path, "r", encoding="utf-8") as f:
            self.sources = json.load(f)
        ssl._create_default_https_context = ssl._create_unverified_context

    def fetch_all(self, on_progress=None, max_items_per_category=5):
        all_articles = []
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "application/rss+xml, application/xml, text/xml, */*"
        }

        for kategori, sub_sources in self.sources.items():
            total_sub = len(sub_sources)
            sub_count = 0
            if on_progress:
                on_progress(kategori, 0, "Memulai...")

            for tipe, url in sub_sources.items():
                url = url.strip()
                if on_progress:
                    on_progress(kategori, 30, f"Menghubungi {tipe}...")
                
                for attempt in range(3):
                    try:
                        response = requests.get(url, headers=headers, timeout=15, verify=False)
                        if response.status_code == 200:
                            feed = feedparser.parse(response.text)
                            if not feed.entries:
                                break
                            
                            count_added = 0
                            for entry in feed.entries:
                                if count_added >= max_items_per_category:
                                    break

                                title = entry.get("title", "").strip()
                                link = entry.get("link", "").strip()
                                published = entry.get("published", "")
                                try:
                                    dt = datetime(*entry.published_parsed[:6])
                                    date_str = dt.strftime("%d-%m-%Y")
                                except:
                                    date_str = str(published)[:16]
                                
                                if title:
                                    all_articles.append({
                                        "Tanggal": date_str,
                                        "Kategori": kategori,
                                        "Wilayah": tipe,
                                        "Judul Berita": title,
                                        "Link": link,
                                        "Feed Sumber": url
                                    })
                                    count_added += 1
                            
                            sub_count += 1
                            break
                        elif response.status_code == 404:
                            break
                    except Exception as e:
                        if attempt == 2:
                            print(f"🔗 Melewati sumber yang tidak responsif: {url}")
                        continue

                if on_progress:
                    on_progress(kategori, 70 + (sub_count / total_sub) * 30, f"Proses {sub_count}/{total_sub}")

            if on_progress:
                on_progress(kategori, 100, f"Selesai! {sub_count} sumber")

        df = pd.DataFrame(all_articles)
        if not df.empty:
            df = df.drop_duplicates(subset=['Judul Berita'], keep='first').reset_index(drop=True)
        return df