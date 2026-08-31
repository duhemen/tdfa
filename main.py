import os
os.environ["QT_API"] = "pyqt6"

import sys
import json
import pandas as pd
import matplotlib
matplotlib.use("QtAgg")
import matplotlib.pyplot as plt
from datetime import datetime
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QLabel, QProgressBar, QTextEdit, QGroupBox, QMessageBox, QFrame, QSplitter, QFileDialog,
    QDialog, QDialogButtonBox
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QColor

from src.fetcher import FeedFetcher
from src.analyzer import DataAnalyzer

try:
    from fpdf import FPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# =====================================================================
# STYLESHEET VALID & LENGKAP
# =====================================================================
STYLESHEET = """
QMainWindow {
    background-color: #F4F6F9;
    font-family: 'Segoe UI', Arial, sans-serif;
}
QGroupBox {
    border: 1px solid #dcdcdc;
    border-radius: 8px;
    margin-top: 12px;
    background-color: #ffffff;
    font-weight: bold;
    padding-top: 15px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 15px;
    padding: 0 5px 0 5px;
    color: #2C3E50;
}
QPushButton {
    background-color: #3498DB;
    color: white;
    border: none;
    padding: 12px;
    border-radius: 6px;
    font-weight: bold;
    font-size: 13px;
}
QPushButton:hover {
    background-color: #2980B9;
}
QPushButton:disabled {
    background-color: #BDC3C7;
}
QTableWidget {
    background-color: white;
    alternate-background-color: #F9F9F9;
    gridline-color: #EEEEEE;
    border: 1px solid #dcdcdc;
    border-radius: 6px;
}
QHeaderView::section {
    background-color: #2C3E50;
    color: white;
    padding: 8px;
    border: none;
    font-weight: bold;
}
QProgressBar {
    border: none;
    border-radius: 5px;
    background-color: #E0E0E0;
    text-align: center;
    height: 18px;
}
QProgressBar::chunk {
    background-color: #27AE60;
    border-radius: 5px;
}
QTextEdit {
    border: 1px solid #dcdcdc;
    border-radius: 6px;
    background-color: #FAFAFA;
    font-family: 'Segoe UI', sans-serif;
}
"""

# =====================================================================
# DIALOG PENGATURAN SUMBER FEED (SUDAH DIPERBAIKI)
# =====================================================================
class SourceManagerDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("⚙️ Kelola Sumber Feed (sources.json)")
        self.resize(600, 500)
        
        layout = QVBoxLayout(self)
        
        info_label = QLabel("Silakan edit URL feed di bawah ini. Klik Simpan untuk memperbarui konfigurasi.")
        info_label.setStyleSheet("color: #555; margin-bottom: 10px;")
        layout.addWidget(info_label)
        
        # Tabel untuk mengedit sumber
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Kategori", "Wilayah", "URL Feed"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)
        
        # Tombol Simpan/Batal
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
        self.load_sources()
    
    def load_sources(self):
        """Muat data dari sources.json ke dalam tabel."""
        # ✅ PERBAIKAN PATH: Gunakan satu tingkat dirname dari main.py (C:\tdfa)
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "sources.json")
        
        if not os.path.exists(config_path):
            QMessageBox.critical(self, "Error", f"File konfigurasi tidak ditemukan di:\n{config_path}")
            return

        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        self.table.setRowCount(0)
        for kategori, wilayah_dict in data.items():
            for wilayah, url in wilayah_dict.items():
                row = self.table.rowCount()
                self.table.insertRow(row)
                self.table.setItem(row, 0, QTableWidgetItem(kategori))
                self.table.setItem(row, 1, QTableWidgetItem(wilayah))
                self.table.setItem(row, 2, QTableWidgetItem(url))
    
    def get_data(self):
        """Ambil data dari tabel dan kembalikan dalam format dict JSON."""
        data = {}
        for row in range(self.table.rowCount()):
            kategori_item = self.table.item(row, 0)
            wilayah_item = self.table.item(row, 1)
            url_item = self.table.item(row, 2)
            
            if kategori_item and wilayah_item and url_item:
                kategori = kategori_item.text().strip()
                wilayah = wilayah_item.text().strip()
                url = url_item.text().strip()
                
                if kategori and wilayah and url:
                    if kategori not in data:
                        data[kategori] = {}
                    data[kategori][wilayah] = url
        return data
    
    def accept(self):
        """Simpan perubahan ke sources.json."""
        data = self.get_data()
        if not data:
            QMessageBox.warning(self, "Peringatan", "Data sumber tidak boleh kosong!")
            return
        
        # ✅ PERBAIKAN PATH: Gunakan satu tingkat dirname dari main.py (C:\tdfa)
        config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config", "sources.json")
        
        try:
            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            super().accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan sumber:\n{str(e)}")


# =====================================================================
# WORKER UNTUK FETCH & ANALYZE
# =====================================================================
class FetchWorker(QThread):
    progress_updated = pyqtSignal(str, int, str)
    fetch_finished = pyqtSignal(pd.DataFrame)
    
    def __init__(self):
        super().__init__()
        self.fetcher = FeedFetcher()  # Baca ulang sources.json setiap kali run
        self.analyzer = DataAnalyzer()
    
    def run(self):
        try:
            df = self.fetcher.fetch_all(on_progress=self.progress_updated.emit)
            if not df.empty:
                df = self.analyzer.analyze(df)
            self.fetch_finished.emit(df)
        except Exception:
            import traceback
            traceback.print_exc()
            self.fetch_finished.emit(pd.DataFrame())


class MplCanvas(FigureCanvas):
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#FFFFFF')
        super().__init__(self.fig)
        self.setParent(parent)


# =====================================================================
# APLIKASI UTAMA
# =====================================================================
class TDFA_App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("THE DATA FEED ANALYTIC (TDFA) v4.0 - Dynamic Source Edition")
        self.resize(1400, 900)
        self.df_data = pd.DataFrame()
        self.canvas_bar = MplCanvas(self, width=4, height=3, dpi=100)
        self.canvas_pie = MplCanvas(self, width=4, height=3, dpi=100)
        self.init_ui()

    def init_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout(main_widget)

        # ================= HEADER =================
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #2C3E50; color: white; border-radius: 8px;")
        header_layout = QHBoxLayout(header_frame)
        
        title_lbl = QLabel("📊 THE DATA FEED ANALYTIC (TDFA) v4.0")
        title_lbl.setStyleSheet("font-size: 22px; font-weight: bold; color: white; padding: 10px;")
        header_layout.addWidget(title_lbl)
        
        # Tombol Kelola Sumber
        self.btn_manage_sources = QPushButton("⚙️ Kelola Sumber Feed")
        self.btn_manage_sources.setStyleSheet("""
            QPushButton { background-color: #E67E22; color: white; font-weight: bold; padding: 8px 15px; border-radius: 5px; }
            QPushButton:hover { background-color: #D35400; }
        """)
        self.btn_manage_sources.clicked.connect(self.open_source_manager)
        header_layout.addWidget(self.btn_manage_sources)
        
        main_layout.addWidget(header_frame)

        # ================= KPI CARDS =================
        kpi_layout = QHBoxLayout()
        self.lbl_total = self.create_kpi_card("Total Berita", "0", "#3498DB")
        self.lbl_dom = self.create_kpi_card("Kategori Dominan", "-", "#E67E22")
        self.lbl_lokal = self.create_kpi_card("Berita Lokal", "0", "#27AE60")
        self.lbl_intl = self.create_kpi_card("Berita Internasional", "0", "#9B59B6")
        kpi_layout.addWidget(self.lbl_total); kpi_layout.addWidget(self.lbl_dom)
        kpi_layout.addWidget(self.lbl_lokal); kpi_layout.addWidget(self.lbl_intl)
        main_layout.addLayout(kpi_layout)

        # ================= SPLITTER =================
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # --- KIRI ---
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        progress_group = QGroupBox("🔄 REAL-TIME STREAMING MONITOR")
        progress_layout = QVBoxLayout(progress_group)
        self.prog_bars = {}; self.prog_labels = {}
        kategori_list = ["Geopolitik", "Ekonomi", "Militer", "Politik", "Sosial Budaya", "Life Style"]
        for kat in kategori_list:
            row = QHBoxLayout()
            lbl = QLabel(f"<b>{kat}</b>"); lbl.setFixedWidth(90)
            pbar = QProgressBar(); pbar.setValue(0)
            st = QLabel("💤 Antre"); st.setStyleSheet("color: #7f8c8d; font-size: 11px;")
            row.addWidget(lbl); row.addWidget(pbar); row.addWidget(st)
            progress_layout.addLayout(row)
            self.prog_bars[kat] = pbar; self.prog_labels[kat] = st
        left_layout.addWidget(progress_group)

        self.btn_fetch = QPushButton("🚀 Ambil & Olah Data (Anti-Stuck)")
        self.btn_fetch.clicked.connect(self.mulai_penarikan_data)
        left_layout.addWidget(self.btn_fetch)

        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(["Kategori", "Wilayah", "Waktu", "Judul Feed", "Sentimen", "Kata Kunci", "AI Prediksi"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        left_layout.addWidget(self.table)
        splitter.addWidget(left_panel)

        # --- KANAN ---
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        top_btn_layout = QHBoxLayout()
        self.btn_report = QPushButton("📝 Generate Report & Charts")
        self.btn_report.setEnabled(False)
        self.btn_report.clicked.connect(self.generate_executive_report)
        top_btn_layout.addWidget(self.btn_report)

        self.btn_excel = QPushButton("📊 Ekspor Excel")
        self.btn_excel.setEnabled(False)
        self.btn_excel.clicked.connect(lambda: self.export_data("excel"))
        top_btn_layout.addWidget(self.btn_excel)

        self.btn_csv = QPushButton("📄 Ekspor CSV")
        self.btn_csv.setEnabled(False)
        self.btn_csv.clicked.connect(lambda: self.export_data("csv"))
        top_btn_layout.addWidget(self.btn_csv)

        self.btn_pdf = QPushButton("📑 Ekspor PDF")
        self.btn_pdf.setEnabled(False)
        self.btn_pdf.clicked.connect(self.export_pdf)
        top_btn_layout.addWidget(self.btn_pdf)

        right_layout.addLayout(top_btn_layout)

        chart_group = QGroupBox("📊 VISUALISASI DATA AKURAT")
        chart_layout = QVBoxLayout(chart_group)
        chart_layout.addWidget(QLabel("Distribusi Kategori:"))
        chart_layout.addWidget(self.canvas_bar)
        chart_layout.addWidget(QLabel("Proporsi Lokal vs Internasional:"))
        chart_layout.addWidget(self.canvas_pie)
        right_layout.addWidget(chart_group)

        report_group = QGroupBox("📜 EXECUTIVE REASONING REPORT")
        report_layout = QVBoxLayout(report_group)
        self.report_display = QTextEdit()
        self.report_display.setReadOnly(True)
        report_layout.addWidget(self.report_display)
        right_layout.addWidget(report_group)

        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 5)
        splitter.setStretchFactor(1, 4)
        main_layout.addWidget(splitter)

    def create_kpi_card(self, title, value, color):
        frame = QFrame(); frame.setStyleSheet("background-color: white; border-radius: 10px; border: 1px solid #dcdcdc;")
        layout = QVBoxLayout(frame)
        lbl_t = QLabel(title); lbl_t.setStyleSheet("color: #7f8c8d; font-weight: bold; font-size: 12px;")
        lbl_v = QLabel(value); lbl_v.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: bolder;")
        layout.addWidget(lbl_t); layout.addWidget(lbl_v)
        return frame

    # ================= FUNGSI KELOLA SUMBER =================
    def open_source_manager(self):
        """Membuka dialog kelola sumber feed."""
        dialog = SourceManagerDialog(self)
        if dialog.exec():
            QMessageBox.information(self, "Berhasil", "Sumber feed berhasil diperbarui! Silakan klik 'Ambil & Olah Data' untuk memuat ulang.")
            # Reset progress bar agar user tahu harus refresh
            for kat in self.prog_bars:
                self.prog_bars[kat].setValue(0)
                self.prog_labels[kat].setText("💤 Perubahan sumber terdeteksi...")

    def update_kpi(self):
        total = len(self.df_data)
        self.lbl_total.findChildren(QLabel)[1].setText(str(total))
        if total > 0:
            self.lbl_dom.findChildren(QLabel)[1].setText(self.df_data["Kategori"].value_counts().idxmax())
            self.lbl_lokal.findChildren(QLabel)[1].setText(str(len(self.df_data[self.df_data["Wilayah"] == "Lokal"])))
            self.lbl_intl.findChildren(QLabel)[1].setText(str(len(self.df_data[self.df_data["Wilayah"] == "Internasional"])))

    def mulai_penarikan_data(self):
        for kat in self.prog_bars:
            self.prog_bars[kat].setValue(0); self.prog_labels[kat].setText("⏳ Menunggu...")
        self.btn_fetch.setEnabled(False); self.btn_fetch.setText("⏳ Mengunduh Data...")
        self.worker = FetchWorker()  # Ini akan membaca ulang sources.json
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.fetch_finished.connect(self.data_fetched)
        self.worker.start()

    def update_progress(self, kategori, persen, pesan):
        if kategori in self.prog_bars:
            self.prog_bars[kategori].setValue(persen)
            self.prog_labels[kategori].setText(pesan)

    def data_fetched(self, df):
        self.btn_fetch.setEnabled(True); self.btn_fetch.setText("🚀 Ambil & Olah Data (Anti-Stuck)")
        if df.empty:
            QMessageBox.warning(self, "Pemberitahuan", "Data gagal ditarik. Cek internet / URL.")
            return

        self.df_data = df
        self.update_kpi()

        self.table.setRowCount(len(df))
        for row_idx, row in df.iterrows():
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row["Kategori"])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(row["Wilayah"])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row["Tanggal"])))
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row["Judul Berita"])))
            
            sent = row.get("Analisis Sentimen", 0)
            item = QTableWidgetItem(f"{sent:+.2f}")
            if sent > 0: item.setForeground(QColor("#27AE60"))
            elif sent < 0: item.setForeground(QColor("#E74C3C"))
            else: item.setForeground(QColor("#7F8C8D"))
            self.table.setItem(row_idx, 4, item)

            self.table.setItem(row_idx, 5, QTableWidgetItem(str(row.get("Kata Kunci Utama", "-"))))

            ai_cat = row.get("AI_Predicted_Category", "N/A")
            ai_item = QTableWidgetItem(str(ai_cat))
            if ai_cat == "N/A":
                ai_item.setForeground(QColor("#BDC3C7"))
            elif ai_cat != row["Kategori"]:
                ai_item.setBackground(QColor("#FFF3CD"))
                ai_item.setForeground(QColor("#856404"))
            else:
                ai_item.setForeground(QColor("#2980B9"))
            self.table.setItem(row_idx, 6, ai_item)

        for btn in [self.btn_report, self.btn_excel, self.btn_csv, self.btn_pdf]:
            btn.setEnabled(True)
        QMessageBox.information(self, "Sukses", f"Berhasil memuat {len(df)} berita! Silakan Generate atau Ekspor.")

    # ================= LAPORAN & EKSPOR =================
    def _build_executive_report_text(self):
        if self.df_data.empty: return ""
        total = len(self.df_data)
        waktu = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        distribusi_kat = self.df_data["Kategori"].value_counts()
        dom_kat = distribusi_kat.index[0]
        rata_sentimen = self.df_data['Analisis Sentimen'].mean()
        tren = "Positif" if rata_sentimen > 0 else ("Negatif" if rata_sentimen < 0 else "Netral")

        text = f"""
LAPORAN STRATEGIS EKSEKUTIF TDFA
=================================
Waktu Sinkronisasi: {waktu}

1. RINGKASAN EKSEKUTIF
Sistem berhasil mengamankan {total} matriks informasi. 
Dominasi arus informasi saat ini berpusat pada sektor {dom_kat} 
({distribusi_kat.iloc[0]} berita).

2. DISTRIBUSI KATEGORI
"""
        for k, v in distribusi_kat.items():
            text += f"   - {k}: {v} berita\n"

        text += f"""
3. ANALISIS SENTIMEN
Rata-rata sentimen: {rata_sentimen:+.2f}
Tren yang terdeteksi: {tren}

4. BUKTI TEKSTUAL, KATA KUNCI & ALAMAT SUMBER PER KATEGORI
"""
        mismatch_indicators = {
            "Militer": ["fifa", "sepak bola", "reasuransi", "keuangan", "olahraga", "investasi"],
            "Politik": ["kri", "tni", "alutsista", "kapal", "militer", "perang"],
            "Ekonomi": ["presiden", "menteri", "pemilu", "partai"],
            "Life Style": ["perang", "rudal", "tni", "alutsista"],
            "Geopolitik": ["film", "musik", "selebriti", "resep"],
            "Sosial Budaya": ["fifa", "saham", "pasar", "uang"]
        }

        for kat in distribusi_kat.index:
            subset = self.df_data[self.df_data["Kategori"] == kat]
            check_words = mismatch_indicators.get(kat, [])
            
            lokal = subset[subset["Wilayah"] == "Lokal"]
            intl = subset[subset["Wilayah"] == "Internasional"]
            
            if not lokal.empty:
                row_l = lokal.iloc[0]
                sumber_l = row_l.get('Feed Sumber', 'Tidak diketahui')
                judul_l = row_l['Judul Berita']
                ai_cat_l = row_l.get('AI_Predicted_Category', 'N/A')
                flag_l = ""
                if ai_cat_l != "N/A" and ai_cat_l != kat:
                    flag_l = f" ⚠️ [AI Memprediksi: {ai_cat_l}]"
                elif ai_cat_l == "N/A":
                    flag_l = " ⚠️ [AI Tidak Aktif]"
                text += f"   * {kat} (Lokal): \"{judul_l}\"\n"
                text += f"     [Sumber: {sumber_l}] [Kata Kunci: {row_l.get('Kata Kunci Utama', '-')}]{flag_l}\n"
                
            if not intl.empty:
                row_i = intl.iloc[0]
                sumber_i = row_i.get('Feed Sumber', 'Tidak diketahui')
                judul_i = row_i['Judul Berita']
                ai_cat_i = row_i.get('AI_Predicted_Category', 'N/A')
                flag_i = ""
                if ai_cat_i != "N/A" and ai_cat_i != kat:
                    flag_i = f" ⚠️ [AI Memprediksi: {ai_cat_i}]"
                elif ai_cat_i == "N/A":
                    flag_i = " ⚠️ [AI Tidak Aktif]"
                text += f"   * {kat} (Internasional): \"{judul_i}\"\n"
                text += f"     [Sumber: {sumber_i}] [Kata Kunci: {row_i.get('Kata Kunci Utama', '-')}]{flag_i}\n"

        text += """
=================================
Analisis dihasilkan secara otomatis oleh sistem TDFA.
"""
        return text

    def export_data(self, format_type):
        if self.df_data.empty: return
        try:
            if format_type == "excel":
                file_path, _ = QFileDialog.getSaveFileName(self, "Simpan Excel", "", "Excel Files (*.xlsx)")
                if file_path:
                    self.df_data.to_excel(file_path, index=False)
                    QMessageBox.information(self, "Sukses", f"Data berhasil diekspor ke: {file_path}")
            elif format_type == "csv":
                file_path, _ = QFileDialog.getSaveFileName(self, "Simpan CSV", "", "CSV Files (*.csv)")
                if file_path:
                    self.df_data.to_csv(file_path, index=False, encoding='utf-8-sig')
                    QMessageBox.information(self, "Sukses", f"Data berhasil diekspor ke: {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error Ekspor", f"Gagal menyimpan file:\n{str(e)}")

    def _sanitize_text_for_pdf(self, text):
        if not isinstance(text, str):
            text = str(text)
        replacements = {
            '&': 'and', '£': 'GBP ', '€': 'EUR ',
            '‘': "'", '’': "'", '“': '"', '”': '"',
            '–': '-', '—': '-', '…': '...',
        }
        for old, new in replacements.items():
            text = text.replace(old, new)
        return ''.join(c if ord(c) < 128 else '?' for c in text)

    def export_pdf(self):
        if self.df_data.empty: return
        if not PDF_AVAILABLE:
            QMessageBox.warning(self, "Library Missing", "Install library 'fpdf2' terlebih dahulu: pip install fpdf2")
            return
        try:
            file_path, _ = QFileDialog.getSaveFileName(self, "Simpan PDF Laporan", "", "PDF Files (*.pdf)")
            if not file_path: return

            pdf = FPDF()
            pdf.add_page()
            
            font_path = None
            possible_fonts = [
                "C:/Windows/Fonts/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"
            ]
            for path in possible_fonts:
                if os.path.exists(path):
                    font_path = path
                    break

            if font_path:
                pdf.add_font("UnicodeFont", "", font_path, uni=True)
                pdf.set_font("UnicodeFont", 'B', 16)
            else:
                pdf.set_font("Helvetica", 'B', 16)

            pdf.cell(0, 10, "LAPORAN EKSEKUTIF TDFA", ln=True, align='C')
            
            teks_laporan = self._build_executive_report_text()
            
            if font_path:
                pdf.set_font("UnicodeFont", size=10)
            else:
                pdf.set_font("Helvetica", size=10)

            for line in teks_laporan.split("\n"):
                if not font_path:
                    line = self._sanitize_text_for_pdf(line)
                if line.strip() == "":
                    pdf.ln(5)
                else:
                    if line.startswith("   "):
                        pdf.set_x(15)
                        line = line.strip()
                    else:
                        pdf.set_x(10)
                    pdf.multi_cell(0, 6, line)
            
            pdf.output(file_path)
            QMessageBox.information(self, "Sukses", f"Laporan PDF berhasil disimpan di: {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error Ekspor", f"Gagal membuat PDF:\n{str(e)}")

    def generate_executive_report(self):
        if self.df_data.empty: return
        distribusi_kat = self.df_data["Kategori"].value_counts()
        self.canvas_bar.fig.clear()
        ax1 = self.canvas_bar.fig.add_subplot(111)
        colors = ['#3498DB', '#E67E22', '#27AE60', '#9B59B6', '#E74C3C', '#F1C40F']
        distribusi_kat.plot(kind="bar", ax=ax1, color=colors[:len(distribusi_kat)])
        ax1.set_title("Volume Berita per Kategori", fontsize=12, fontweight='bold')
        ax1.set_ylabel("Jumlah"); ax1.tick_params(axis='x', rotation=45)
        self.canvas_bar.draw()

        distribusi_wil = self.df_data["Wilayah"].value_counts()
        self.canvas_pie.fig.clear()
        ax2 = self.canvas_pie.fig.add_subplot(111)
        ax2.pie(distribusi_wil.values, labels=distribusi_wil.index, autopct="%1.1f%%", startangle=90, colors=['#27AE60', '#9B59B6'])
        ax2.set_title("Proporsi Lokal vs Internasional", fontsize=12, fontweight='bold')
        self.canvas_pie.draw()

        teks_polos = self._build_executive_report_text()
        html_report = teks_polos.replace("\n", "<br>")
        html_report = f"<div style='font-family: Consolas, monospace;'>{html_report}</div>"
        self.report_display.setHtml(html_report)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    window = TDFA_App()
    window.show()
    sys.exit(app.exec())