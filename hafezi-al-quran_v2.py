import sys
import os
import json
import requests
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                               QVBoxLayout, QListWidget, QTextBrowser, QPushButton, QProgressBar, QLabel)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase

# PyInstaller-এর জন্য পাথ ঠিক করার ফাংশন
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class QuranApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Al Quran - Developed By: fabiTECH")
        self.resize(1100, 700)

        # পিসিতে সেভ হওয়া ডেটা এবং .exe এর ভেতরে প্যাক করা ডেটার পাথ
        self.LOCAL_DATA_FILE = "quran_offline_data.json"
        self.BUNDLED_DATA_FILE = resource_path("quran_offline_data.json")
        self.quran_data = {}

        # অ্যাপের মূল CSS ডিজাইন
        self.setStyleSheet("""
            QMainWindow { background-color: #F3F4F6; }
            QListWidget {
                background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px;
                padding: 10px; font-size: 16px; font-family: 'Segoe UI', Arial, sans-serif;
                color: #374151; outline: none;
            }
            QListWidget::item { padding: 12px 15px; margin-bottom: 5px; border-radius: 8px; border-bottom: 1px solid #F3F4F6; }
            QListWidget::item:selected { background-color: #059669; color: white; font-weight: bold; border-bottom: none; }
            QListWidget::item:hover:!selected { background-color: #D1FAE5; color: #065F46; border-bottom: none; }
            QTextBrowser { background-color: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 12px; padding: 20px; }
            QPushButton {
                background-color: #059669; color: white; font-weight: bold; font-size: 16px;
                padding: 12px; border-radius: 8px; border: none;
            }
            QPushButton:hover { background-color: #047857; }
            QPushButton:disabled { background-color: #9CA3AF; }
            QProgressBar {
                border: 1px solid #E5E7EB; border-radius: 8px; text-align: center;
                font-weight: bold; color: #374151; background-color: #FFFFFF;
            }
            QProgressBar::chunk { background-color: #059669; border-radius: 7px; }
            QScrollBar:vertical { border: none; background: #F3F4F6; width: 10px; border-radius: 5px; }
            QScrollBar::handle:vertical { background: #D1D5DB; min-height: 30px; border-radius: 5px; }
            QScrollBar::handle:vertical:hover { background: #9CA3AF; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { border: none; background: none; }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        left_layout = QVBoxLayout()
        self.surah_list = QListWidget()
        self.surah_list.setMaximumWidth(320)
        self.surah_list.itemClicked.connect(self.load_surah_to_view)
        left_layout.addWidget(self.surah_list)

        self.download_btn = QPushButton("অফলাইন ডেটা ডাউনলোড করুন")
        self.download_btn.clicked.connect(self.download_all_data)
        left_layout.addWidget(self.download_btn)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        left_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #059669; font-weight: bold; text-align: center;")
        self.status_label.hide()
        left_layout.addWidget(self.status_label)

        main_layout.addLayout(left_layout)

        self.quran_text = QTextBrowser()
        self.quran_text.setLayoutDirection(Qt.RightToLeft)
        main_layout.addWidget(self.quran_text)

        # কাস্টম ফন্ট লোড (প্যাক করা ফোল্ডার থেকে)
        font_path = resource_path("Al Majeed Quranic Font Regular.ttf")
        font_id = QFontDatabase.addApplicationFont(font_path)
        if font_id != -1:
            self.arabic_font = QFontDatabase.applicationFontFamilies(font_id)[0]
        else:
            self.arabic_font = "Arial" 
            print("সতর্কতা: ফন্ট পাওয়া যায়নি!")

        self.check_local_data()

    def check_local_data(self):
        # আগে দেখবে প্যাক করা .exe এর ভেতরে ডাটা আছে কিনা, না থাকলে লোকাল ফোল্ডারে খুঁজবে
        data_to_load = None
        if os.path.exists(self.LOCAL_DATA_FILE):
            data_to_load = self.LOCAL_DATA_FILE
        elif os.path.exists(self.BUNDLED_DATA_FILE):
            data_to_load = self.BUNDLED_DATA_FILE

        if data_to_load:
            self.download_btn.hide()
            try:
                with open(data_to_load, 'r', encoding='utf-8') as f:
                    self.quran_data = json.load(f)
                self.populate_surah_list()
            except Exception as e:
                self.surah_list.addItem("ডেটা লোড করতে সমস্যা হয়েছে!")
        else:
            self.surah_list.addItem("অফলাইন ডেটা নেই।\nনিচের বাটনে ক্লিক করে\nডাউনলোড করুন।")
            self.download_btn.show()

    def download_all_data(self):
        self.download_btn.setEnabled(False)
        self.progress_bar.show()
        self.status_label.show()
        self.surah_list.clear()
        
        self.quran_data = {}
        total_surahs = 114
        self.progress_bar.setMaximum(total_surahs)

        try:
            for i in range(1, total_surahs + 1):
                self.status_label.setText(f"ডাউনলোড হচ্ছে সূরা {i}/{total_surahs}...")
                QApplication.processEvents() 

                response = requests.get(f"http://api.alquran.cloud/v1/surah/{i}/quran-indo-pak", timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    surah_info = data['data']
                    self.quran_data[str(i)] = surah_info
                
                self.progress_bar.setValue(i)
                QApplication.processEvents()

            self.status_label.setText("সেভ করা হচ্ছে...")
            QApplication.processEvents()
            
            with open(self.LOCAL_DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.quran_data, f, ensure_ascii=False, indent=4)

            self.status_label.setText("ডাউনলোড সম্পন্ন হয়েছে!")
            self.download_btn.hide()
            self.progress_bar.hide()
            self.status_label.hide()
            
            self.populate_surah_list()

        except Exception as e:
            self.status_label.setText("ইন্টারনেট কানেকশন চেক করুন!")
            self.status_label.setStyleSheet("color: red; font-weight: bold;")
            self.download_btn.setEnabled(True)

    def populate_surah_list(self):
        self.surah_list.clear()
        for i in range(1, 115):
            surah = self.quran_data.get(str(i))
            if surah:
                name = f"{surah['number']}. {surah['englishName']} - {surah['name']}"
                self.surah_list.addItem(name)

    def load_surah_to_view(self, item):
        surah_number = item.text().split(".")[0]
        
        surah_data = self.quran_data.get(str(surah_number))
        if not surah_data:
            return

        ayahs = surah_data['ayahs']
        surah_ar_name = surah_data['name']
        surah_en_name = surah_data['englishName']

        full_text = ""
        for ayah in ayahs:
            full_text += f"{ayah['text']} <span style='color: #059669; font-size: 26px; padding: 0 5px;'>﴾{ayah['numberInSurah']}﴿</span> "

        html_content = f"""
        <html>
        <head>
        <style>
            body {{ background-color: #ffffff; margin: 0; padding: 10px 30px; }}
            .header {{ text-align: center; border-bottom: 2px dashed #D1FAE5; padding-bottom: 15px; margin-bottom: 25px; }}
            .title-ar {{ font-size: 38px; color: #059669; font-family: "{self.arabic_font}", sans-serif; margin: 0; }}
            .title-en {{ font-size: 16px; color: #6B7280; font-family: 'Segoe UI', sans-serif; margin-top: 5px; }}
            .content {{ direction: rtl; text-align: justify; text-justify: inter-word; font-family: "{self.arabic_font}", sans-serif; font-size: 34px; line-height: 2.2; color: #111827; }}
        </style>
        </head>
        <body>
            <div class="header">
                <h1 class="title-ar">{surah_ar_name}</h1>
                <div class="title-en">Surah {surah_en_name}</div>
            </div>
            <div class="content">
                {full_text}
            </div>
        </body>
        </html>
        """
        self.quran_text.setHtml(html_content)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QuranApp()
    window.show()
    sys.exit(app.exec())