import sys
import os
import json
import requests
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout, 
                               QVBoxLayout, QListWidget, QTextBrowser, QPushButton, 
                               QProgressBar, QLabel, QSlider)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFontDatabase

# PyInstaller-এর জন্য পাথ ঠিক করার ফাংশন (যাতে .exe ফাইলে সব ঠিকঠাক কাজ করে)
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class QuranApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # অ্যাপের টাইটেল
        self.setWindowTitle("Hafezi Al Quran - Developed By: fabiTECH")
        self.resize(1150, 750)

        # অফলাইন ডেটাবেস ফাইল পাথ
        self.LOCAL_DATA_FILE = "quran_offline_data.json"
        self.BUNDLED_DATA_FILE = resource_path("quran_offline_data.json")
        self.quran_data = {}
        
        self.current_font_size = 34
        self.current_surah_number = None
        self.is_dark_mode = False # ডার্ক মোড ট্র্যাক করার ভেরিয়েবল

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(15)

        # Left Side Layout (List & Download Elements)
        left_layout = QVBoxLayout()
        self.surah_list = QListWidget()
        self.surah_list.setMaximumWidth(320)
        self.surah_list.itemClicked.connect(self.on_surah_clicked)
        left_layout.addWidget(self.surah_list)

        self.download_btn = QPushButton("অফলাইন ডেটা ডাউনলোড করুন")
        self.download_btn.clicked.connect(self.download_all_data)
        left_layout.addWidget(self.download_btn)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        left_layout.addWidget(self.progress_bar)

        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.hide()
        left_layout.addWidget(self.status_label)

        main_layout.addLayout(left_layout)

        # Right Side Layout (Font Slider, Theme & Text Area)
        right_layout = QVBoxLayout()
        
        top_control_layout = QHBoxLayout()
        
        self.font_label = QLabel("ফন্ট সাইজ:")
        
        self.font_slider = QSlider(Qt.Horizontal)
        self.font_slider.setMinimum(20) 
        self.font_slider.setMaximum(100) 
        self.font_slider.setValue(self.current_font_size)
        self.font_slider.setCursor(Qt.PointingHandCursor)
        self.font_slider.valueChanged.connect(self.change_font_size)
        
        self.font_size_label = QLabel(f"{self.current_font_size}px")
        
        self.theme_btn = QPushButton("🌙 ডার্ক মোড")
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.setFixedWidth(140)
        self.theme_btn.clicked.connect(self.toggle_theme)

        top_control_layout.addWidget(self.font_label)
        top_control_layout.addWidget(self.font_slider)
        top_control_layout.addWidget(self.font_size_label)
        top_control_layout.addSpacing(20)
        top_control_layout.addWidget(self.theme_btn)
        
        right_layout.addLayout(top_control_layout)

        self.quran_text = QTextBrowser()
        self.quran_text.setLayoutDirection(Qt.RightToLeft)
        right_layout.addWidget(self.quran_text)

        main_layout.addLayout(right_layout)

        # কাস্টম ফন্ট লোড করা
        font_path = resource_path("Al Majeed Quranic Font Regular.ttf")
        font_id = QFontDatabase.addApplicationFont(font_path)
        if font_id != -1:
            self.arabic_font = QFontDatabase.applicationFontFamilies(font_id)[0]
        else:
            self.arabic_font = "Arial" 

        # প্রথমবার থিম এবং ডেটা চেক করা
        self.apply_theme()
        self.check_local_data()

    def apply_theme(self):
        if self.is_dark_mode:
            self.setStyleSheet("""
                QMainWindow { background-color: #111827; }
                QListWidget {
                    background-color: #1F2937; border: 1px solid #374151; border-radius: 12px;
                    padding: 10px; font-size: 16px; font-family: 'Segoe UI', Arial, sans-serif;
                    color: #E5E7EB; outline: none;
                }
                QListWidget::item { padding: 12px 15px; margin-bottom: 5px; border-radius: 8px; border-bottom: 1px solid #374151; }
                QListWidget::item:selected { background-color: #10B981; color: white; font-weight: bold; border-bottom: none; }
                QListWidget::item:hover:!selected { background-color: #374151; color: #34D399; border-bottom: none; }
                QTextBrowser { background-color: #1F2937; border: 1px solid #374151; border-radius: 12px; padding: 20px; }
                QPushButton {
                    background-color: #10B981; color: white; font-weight: bold; font-size: 15px;
                    padding: 10px 15px; border-radius: 8px; border: none;
                }
                QPushButton:hover { background-color: #059669; }
                QPushButton:disabled { background-color: #4B5563; color: #9CA3AF; }
                QProgressBar {
                    border: 1px solid #374151; border-radius: 8px; text-align: center;
                    font-weight: bold; color: #E5E7EB; background-color: #1F2937;
                }
                QProgressBar::chunk { background-color: #10B981; border-radius: 7px; }
                QScrollBar:vertical { border: none; background: #111827; width: 10px; border-radius: 5px; }
                QScrollBar::handle:vertical { background: #4B5563; min-height: 30px; border-radius: 5px; }
                QScrollBar::handle:vertical:hover { background: #6B7280; }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { border: none; background: none; }
                QLabel { color: #E5E7EB; font-weight: bold; font-size: 14px; }
                QSlider::groove:horizontal { border: 1px solid #4B5563; background: #374151; height: 8px; border-radius: 4px; }
                QSlider::sub-page:horizontal { background: #10B981; border: 1px solid #059669; height: 8px; border-radius: 4px; }
                QSlider::add-page:horizontal { background: #4B5563; border: 1px solid #374151; height: 8px; border-radius: 4px; }
                QSlider::handle:horizontal { background: #ffffff; border: 2px solid #10B981; width: 18px; height: 18px; margin-top: -6px; margin-bottom: -6px; border-radius: 10px; }
            """)
            self.theme_btn.setText("☀️ লাইট মোড")
            self.font_size_label.setStyleSheet("color: #10B981; font-size: 16px; min-width: 40px;")
            self.status_label.setStyleSheet("color: #10B981; font-weight: bold;")
        else:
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
                    background-color: #059669; color: white; font-weight: bold; font-size: 15px;
                    padding: 10px 15px; border-radius: 8px; border: none;
                }
                QPushButton:hover { background-color: #047857; }
                QPushButton:disabled { background-color: #9CA3AF; color: #E5E7EB; }
                QProgressBar {
                    border: 1px solid #E5E7EB; border-radius: 8px; text-align: center;
                    font-weight: bold; color: #374151; background-color: #FFFFFF;
                }
                QProgressBar::chunk { background-color: #059669; border-radius: 7px; }
                QScrollBar:vertical { border: none; background: #F3F4F6; width: 10px; border-radius: 5px; }
                QScrollBar::handle:vertical { background: #D1D5DB; min-height: 30px; border-radius: 5px; }
                QScrollBar::handle:vertical:hover { background: #9CA3AF; }
                QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { border: none; background: none; }
                QLabel { color: #374151; font-weight: bold; font-size: 14px; }
                QSlider::groove:horizontal { border: 1px solid #bbb; background: white; height: 8px; border-radius: 4px; }
                QSlider::sub-page:horizontal { background: #059669; border: 1px solid #047857; height: 8px; border-radius: 4px; }
                QSlider::add-page:horizontal { background: #D1D5DB; border: 1px solid #9CA3AF; height: 8px; border-radius: 4px; }
                QSlider::handle:horizontal { background: #ffffff; border: 2px solid #059669; width: 18px; height: 18px; margin-top: -6px; margin-bottom: -6px; border-radius: 10px; }
            """)
            self.theme_btn.setText("🌙 ডার্ক মোড")
            self.font_size_label.setStyleSheet("color: #059669; font-size: 16px; min-width: 40px;")
            self.status_label.setStyleSheet("color: #059669; font-weight: bold;")

    def toggle_theme(self):
        self.is_dark_mode = not self.is_dark_mode
        self.apply_theme()
        if self.current_surah_number:
            self.render_surah_html()

    def check_local_data(self):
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
            self.download_btn.setEnabled(True)

    def populate_surah_list(self):
        self.surah_list.clear()
        for i in range(1, 115):
            surah = self.quran_data.get(str(i))
            if surah:
                name = f"{surah['number']}. {surah['englishName']} - {surah['name']}"
                self.surah_list.addItem(name)

    def on_surah_clicked(self, item):
        surah_number = item.text().split(".")[0]
        self.current_surah_number = str(surah_number)
        self.render_surah_html()

    def change_font_size(self, size):
        self.current_font_size = size
        self.font_size_label.setText(f"{size}px")
        if self.current_surah_number:
            self.render_surah_html()

    def render_surah_html(self):
        if not self.current_surah_number:
            return

        surah_data = self.quran_data.get(self.current_surah_number)
        if not surah_data:
            return

        ayahs = surah_data['ayahs']
        surah_ar_name = surah_data['name']
        surah_en_name = surah_data['englishName']

        full_text = ""
        bracket_size = int(self.current_font_size * 0.75) 

        bg_color = "#1F2937" if self.is_dark_mode else "#ffffff"
        text_color = "#F9FAFB" if self.is_dark_mode else "#111827"
        green_accent = "#10B981" if self.is_dark_mode else "#059669"
        border_dash = "#374151" if self.is_dark_mode else "#D1FAE5"
        en_text_color = "#9CA3AF" if self.is_dark_mode else "#6B7280"

        for ayah in ayahs:
            full_text += f"{ayah['text']} &nbsp;<span style='color: {green_accent}; font-size: {bracket_size}px;'>﴾{ayah['numberInSurah']}﴿</span>&nbsp; "

        html_content = f"""
        <html>
        <head>
        <style>
            body {{ background-color: {bg_color}; margin: 0; padding: 20px 40px; }}
            .header {{ text-align: center; border-bottom: 2px dashed {border_dash}; padding-bottom: 15px; margin-bottom: 20px; }}
            .title-ar {{ font-size: {self.current_font_size + 12}px; color: {green_accent}; font-family: "{self.arabic_font}", sans-serif; margin: 0; font-weight: normal; }}
            .title-en {{ font-size: 18px; color: {en_text_color}; font-family: 'Segoe UI', sans-serif; margin-top: 5px; }}
        </style>
        </head>
        <body>
            <div class="header">
                <h1 class="title-ar">{surah_ar_name}</h1>
                <div class="title-en">Surah {surah_en_name}</div>
            </div>
            <p align="justify" dir="rtl" style="font-family: '{self.arabic_font}', sans-serif; font-size: {self.current_font_size}px; line-height: 1.2; color: {text_color};">
                {full_text}
            </p>
        </body>
        </html>
        """
        self.quran_text.setHtml(html_content)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QuranApp()
    window.show()
    sys.exit(app.exec())