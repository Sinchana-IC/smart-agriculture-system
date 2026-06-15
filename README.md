# 🌾 AgroAlert - Smart Farming Assistant (Enhanced)

## ✨ New Features (BLACKBOXAI)
- **Voice Assistant** 🎤: Speak commands like "search land near Bangalore", "google search crop disease"
- **Google Maps Land Search** 🗺️: Find farms/land near your location
- **Google Custom Search** 🔍: Agri-specific web search
- All multi-language preserved (EN/ಕನ್ನಡ/हिंदी)

## Features
- Multi-language support: English 🇬🇧, Kannada 🇮🇳, Hindi 🇮🇳
- Farmer registration & personalized dashboard
- Location-based weather (mock/real)
- Crop-specific recommendations & alerts (Rice 🌾, Wheat 🌾, Tomato 🍅)
- Responsive UI with modern cards

## 🚀 Quick Start
1. **Activate venv**:
   ```
   cd "c:/Users/sinch/OneDrive/Desktop/smart agri"
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure API Keys** (.env):
   ```
   MAPS_JS_KEY=your_google_maps_js_key
   CSE_ID=your_cse_id
   CSE_SERVER_KEY=your_cse_server_key
   ```

3. **Run**:
   ```
   python app.py
   ```
   Open http://127.0.0.1:5000

## 📱 Usage
1. Register with location/crop
2. Dashboard: Weather → **Voice/Maps/Search** cards
3. Voice: Click mic → "search land near [city]"
4. Works offline (mock data/search)

## 🔧 Reset DB
```
rmdir /s instance
```

## Tech Stack
Flask, SQLite, Chart.js, Google APIs, Web Speech API

**Replace API placeholders for full features!** 🌾🚀
