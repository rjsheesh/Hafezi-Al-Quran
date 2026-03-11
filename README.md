# 📖 Hafezi Al-Quran Desktop App

A premium, fully offline desktop application for reciting the Holy Quran, designed specifically with the **Indo-Pak (Hafezi)** script for an authentic and comfortable reading experience. 

**Developed By: fabiTECH**

## 💡 The Story Behind This Project
A younger brother from my local mosque, who is a Hafiz and leads the Taraweeh prayers, came to me with a request. He wanted to read the Quran on his laptop but was frustrated with the available software. Most of them used the Noorani or Uthmani scripts, while he specifically needed the **Hafezi (Indo-Pak) script**. He also mentioned how reading from PDF files was a terrible experience due to broken fonts and pixelated text. 

He asked, *"Brother, can you build a Hafezi Quran software for me?"*

That request sparked this project! After researching Arabic fonts and finding the perfect Indo-Pak script (Al Majeed Quranic Font), I utilized the AlQuran.cloud API to fetch all 114 Surahs. The result is this smooth, premium, and fully offline desktop application.

## ✨ Features

* **🌍 Completely Offline Support:** Requires the internet only once! A single click downloads the entire Quran database locally. After that, you can read all 114 Surahs completely offline forever.
* **📜 Authentic Hafezi Script:** Uses the Indo-Pak script, which is widely read and recognized in South Asia, avoiding the broken text issues commonly found in PDFs.
* **🌓 Dark & Light Mode Toggle:** Seamlessly switch between a bright, elegant Light Mode and an eye-friendly Dark Mode for comfortable night-time reading.
* **🎚️ Dynamic Font Size Controller:** A smooth slider allows users to instantly increase or decrease the font size (20px to 100px) according to their visual comfort.
* **📏 Perfect Line Spacing:** The Arabic text is perfectly justified with optimized line-height (1.6) to mimic the exact layout of a printed Hafezi Quran page.
* **🚀 Premium User Interface:** Built with a modern Emerald Green theme, rounded corners, custom scrollbars, and interactive hover effects.

## 🛠️ Technology Stack
* **Language:** Python 3
* **GUI Framework:** PySide6 (Qt for Python)
* **API:** [AlQuran.cloud API](https://alquran.cloud/api) (for fetching the `quran-indo-pak` edition)
* **Data Storage:** JSON (Local Offline Storage)
* **Packaging:** PyInstaller (Compiled to a standalone `.exe`)

## 🚀 Installation & Usage

### Option 1: Download the Executable (.exe)
If you are on Windows, you don't need to install Python or any dependencies.
1. Go to the [Releases](https://new9.oxxfile.info/s/yWEs8nfVOn) page.
2. Download the `Hafezi-Al-Quran.exe` file.
3. Double-click to run! (On the first run, click the "Download Offline Data" button).

### Option 2: Run from Source
If you want to run the Python script directly or contribute to the code:

**1. Clone the repository:**
```bash
git clone 
```

**2. Install the required dependencies:**
```bash
pip install PySide6 requests
```

**3. Run the application:**
```bash
python hafezi-al-quran.py
```
*(Note: Ensure the `Al Majeed Quranic Font Regular.ttf` file is in the root directory).*

## 📸 Screenshots
*(Add your screenshots here)*

![Light Mode](Screenshot_107.png)

![Dark Mode](Screenshot_108.png)

## 🤝 Contribution
Contributions, issues, and feature requests are welcome! Feel free to check the issues page.

## 📄 License
This project is open-source and free to use. May Allah accept this effort. Jazakallah Khairan!
