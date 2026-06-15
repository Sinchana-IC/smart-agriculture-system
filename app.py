from flask import Flask, render_template, request, jsonify, session, redirect
from flask_sqlalchemy import SQLAlchemy
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'agroalert-secret')




# Google API keys from env
MAPS_JS_KEY = os.getenv('MAPS_JS_KEY')
CSE_ID = os.getenv('CSE_ID')
CSE_SERVER_KEY = os.getenv('CSE_SERVER_KEY')
WEATHER_API_KEY = os.getenv('WEATHER_API_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///agroalert.db'
db = SQLAlchemy(app)

# Multi-language messages
MESSAGES = {
    'en': {
        'welcome': 'Welcome to AgroAlert 🌾',
        'register': 'Farmer Registration',
        'name': 'Name',
        'phone': 'Phone',
        'location': 'Location (City)',
        'crop': 'Select Crop',
        'language': 'Language',
        'submit': 'Start Now 🚀',
        'temp': 'Temperature',
        'humidity': 'Humidity',
        'wind': 'Wind Speed',
        'recommendations': 'Farming Tips 💡',
        'rice': 'Rice 🌾',
        'wheat': 'Wheat 🌾',
        'tomato': 'Tomato 🍅',
        'alert': 'Heavy rain tomorrow - Avoid irrigation ☔',
        'search_land': 'Search Land on Map 🗺️',
        'voice_assistant': 'Voice Assistant 🎤',
        'google_search': 'Google Agri Search 🔍'
    },
    'kn': {
        'welcome': 'AgroAlert ಗೆ ಸ್ವಾಗತ 🌾',
        'register': 'ಕೃಷಕ ನೋಂದಣಿ',
        'name': 'ಹೆಸರು',
        'phone': 'ಫೋನ್',
        'location': 'ಸ್ಥಳ (ನಗರ)',
        'crop': 'ಬೆಳೆ ಆಯ್ಕೆಮಾಡಿ',
        'language': 'ಭಾಷೆ',
        'submit': 'ಈಗ ಆರಂಭಿಸಿ 🚀',
        'temp': 'ಅಂಕಣ',
        'humidity': 'ಆರ್ದ್ರತೆ',
        'wind': 'ಗಾಳಿ ವೇಗ',
        'recommendations': 'ಪಂಡಿತ ಸಲಹೆ 💡',
        'rice': 'ಅಕ್ಕಿ 🌾',
        'wheat': 'ಗೋಧಿ 🌾',
        'tomato': 'ಟೊಮ್ಯಾಟೊ 🍅',
        'alert': 'ನಾಳೆ ಭಾರೀ ಮಳೆ - ನೀರು ಹಾಕಬೇಡ ☔',
        'search_land': 'ನಕ್ಷೆಯಲ್ಲಿ ಜಮೀನು ಹುಡುಕಿ 🗺️',
        'voice_assistant': 'ಧ್ವನಿ ಸಹಾಯಕ 🎤',
        'google_search': 'ಗೂಗಲ್ ಕೃಷಿ ಹುಡುಕಾಟ 🔍'
    },
    'hi': {
        'welcome': 'AgroAlert में आपका स्वागत है 🌾',
        'register': 'किसान पंजीकरण',
        'name': 'नाम',
        'phone': 'फ़ोन',
        'location': 'स्थान (शहर)',
        'crop': 'फसल चुनें',
        'language': 'भाषा',
        'submit': 'अभी शुरू करें 🚀',
        'temp': 'तापमान',
        'humidity': 'आर्द्रता',
        'wind': 'हवा की गति',
        'recommendations': 'कृषि सुझाव 💡',
        'rice': 'चावल 🌾',
        'wheat': 'गेहूं 🌾',
        'tomato': 'टमाटर 🍅',
        'alert': 'कल भारी बारिश - सिंचाई न करें ☔',
        'search_land': 'मानचित्र पर भूमि खोजें 🗺️',
        'voice_assistant': 'वॉइस असिस्टेंट 🎤',
        'google_search': 'गूगल कृषि खोज 🔍'
    }
}

# Crop recommendations in 3 languages
CROP_RECOMMENDATIONS = {
    'rice': {
        'en': ['High temp: Add water to fields', 'Low humidity: Consider irrigation', 'Optimal for transplanting seedlings'],
        'kn': ['ಹೆಚ್ಚು ತಾಪ: ಬೆಳೆಗಳಿಗೆ ನೀರು ಹಾಕಿ', 'ಕಡಿಮೆ ಆರ್ದ್ರತೆ: ನೀರು ಹಾಕಿ ಪರಿಗಣಿಸಿ', 'ತೈ ತಾವುಗಳ ನಾಟಿಗೆ ಸೂಕ್ತ'],
        'hi': ['उच्च तापमान: खेतों में पानी डालें', 'कम नमी: सिंचाई करें', 'बीज रोपण के लिए उपयुक्त']
    },
    'wheat': {
        'en': ['Cool weather perfect for growth', 'Monitor for rust disease regularly'],
        'kn': ['ಥಂಡಿ ಹವಾಮಾನ ಬೆಳವಣಿಗೆಗೆ ಸೂಕ್ತ', 'ಹುಳವನ್ನು ನಿಯಮಿತ ಪರಿಶೀಲಿಸಿ'],
        'hi': ['ठंडा मौसम विकास के लिए सही', 'जंग रोग की नियमित निगरानी करें']
    },
    'tomato': {
        'en': ['Ideal temperature range for fruiting', 'Check for blossom end rot'],
        'kn': ['ಫಲ ಹಚ್ಚಿಸಲು ಸರಿಯಾದ ತಾಪಮಾನ', 'ಹೂವಿನ ಕೊನೆ ಸುರ್ಕು ಪರಿಶೀಲಿಸಿ'],
        'hi': ['फलन के लिए आदर्श तापमान', 'ब्लॉसम एंड रॉट की जाँच करें']
    }
}

CROP_ALERTS = {
    'rice': {
        'en': 'Rice Alert: Heavy rain expected - Avoid irrigation tomorrow ☔',
        'kn': 'ಅಕ್ಕಿ ಸುನ್ದರ: ನಾಳೆ ಭಾರೀ ಮಳೆ - ನೀರು ಹಾಕಬೇಡ ☔',
        'hi': 'चावल अलर्ट: कल भारी बारिश - सिंचाई न करें ☔'
    },
    'wheat': {
        'en': 'Wheat Alert: Frost warning tonight ❄️',
        'kn': 'ಗೋಧಿ ಸುನ್ದರ: ಇರುಳು ಹುಚ್ಚದ ಎಚ್ಚರಿಕೆ ❄️',
        'hi': 'गेहूं अलर्ट: आज रात ठंड की चेतावनी ❄️'
    },
    'tomato': {
        'en': 'Tomato Alert: High humidity - Watch for blight disease 🍅',
        'kn': 'ಟೊಮ್ಯಾಟೊ ಸುನ್ದರ: ಹೆಚ್ಚು ಆರ್ದ್ರತೆ - ಬ್ಲೈಟ್ ರೋಗಕ್ಕೆ ಎಚ್ಚರ 🍅',
        'hi': 'टमाटर अलर्ट: उच्च नमी - झुलसा रोग से सावधान 🍅'
    }
}


class Farmer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    phone = db.Column(db.String(15))
    location = db.Column(db.String(100))
    crop = db.Column(db.String(50))
    language = db.Column(db.String(10), default='en')

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    description = db.Column(db.Text)
    price = db.Column(db.Float)
    image = db.Column(db.String(200))
    category = db.Column(db.String(50))
    stock = db.Column(db.Integer, default=0)

# Removed duplicate WEATHER_API_KEY load, using env

def get_weather(city):
    if not WEATHER_API_KEY or WEATHER_API_KEY == 'None':
        # Mock weather data for demo, varied by city name
        city_hash = sum(ord(c) for c in city.lower()[:5]) % 50
        temp = 25 + (city_hash % 10)
        humidity = 50 + ((city_hash + 10) % 30)
        wind_speed = 2 + ((city_hash + 20) % 6)
        return {
            'main': {'temp': temp, 'humidity': humidity},
            'wind': {'speed': wind_speed}
        }
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    try:
        response = requests.get(url)
        data = response.json() if response.status_code == 200 else None
        return data
    except Exception as e:
        print(f"Weather API error for {city}: {e}")
        return None

def get_translated_weather(weather, lang):
    if not weather:
        return None
    
    translations = {
        'en': {
            'temp': f"{weather['main']['temp']}°C",
            'humidity': f"{weather['main']['humidity']}%",
            'wind': f"{weather['wind']['speed']} m/s"
        },
        'kn': {
            'temp': f"{weather['main']['temp']}°C",
            'humidity': f"{weather['main']['humidity']}%",
            'wind': f"{weather['wind']['speed']} ಮೀ/ಸೆ"
        },
        'hi': {
            'temp': f"{weather['main']['temp']}°C",
            'humidity': f"{weather['main']['humidity']}%",
            'wind': f"{weather['wind']['speed']} मी/से"
        }
    }
    return translations.get(lang, translations['en'])

def get_recommendations(weather, crop, lang):
    base_recs = CROP_RECOMMENDATIONS.get(crop, {}).get(lang, [])
    if weather:
        temp = weather['main']['temp']
        humidity = weather['main']['humidity']
        if crop == 'rice' and temp > 32:
            base_recs.append('Rice: High temp - Increase irrigation 💧')
        elif crop == 'wheat' and temp < 15:
            base_recs.append('Wheat: Cool weather - Perfect growth conditions ❄️')
        elif crop == 'tomato' and humidity > 80:
            base_recs.append('Tomato: High humidity - Monitor for fungal diseases 🌿')
    return base_recs

def get_crop_alert(crop, lang):
    return CROP_ALERTS.get(crop, {}).get(lang, 'No active crop alerts 📊')

@app.route('/')
def index():
    lang = request.args.get('lang', 'en')
    return render_template('index.html', lang=lang, messages=MESSAGES[lang])

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    location = data.get('location', '').strip()
    if not location:
        return jsonify({'success': False, 'error': 'Location (city) is required. Please enter a valid city like Bangalore.'})

    # Sanitize other fields minimally
    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    crop = data.get('crop', '').strip()
    language = data.get('language', 'en')

    if not name or not phone or not crop:
        return jsonify({'success': False, 'error': 'Name, Phone, Crop, and Location are all required.'})

    farmer = Farmer(
        name=name,
        phone=phone,
        location=location,
        crop=crop,
        language=language
    )
    db.session.add(farmer)
    db.session.commit()
    session['farmer_id'] = farmer.id
    session['language'] = language
    return jsonify({'success': True})

@app.route('/dashboard')
def dashboard():
    if 'farmer_id' not in session:
        return redirect('/')
    
    # Support lang switch via query param
    lang = request.args.get('lang', session.get('language', 'en'))
    session['language'] = lang
    farmer = Farmer.query.get(session['farmer_id'])
    if not farmer:
        session.pop('farmer_id')
        return redirect('/')
    
    weather = get_weather(farmer.location)
    weather_translated = get_translated_weather(weather, lang) if weather else None
    recommendations = get_recommendations(weather, farmer.crop, lang)
    alert = get_crop_alert(farmer.crop, lang)
    
    return render_template('dashboard.html', 
                         lang=lang,
                         farmer=farmer,
                         weather=weather,
                         weather_translated=weather_translated,
                         recommendations=recommendations,
                         alert=alert,
                         messages=MESSAGES[lang])

@app.route('/api/map-search', methods=['GET'])
def map_search():
    query = request.args.get('query', '')
    if not CSE_SERVER_KEY or 'placeholder' in CSE_SERVER_KEY:
        return jsonify({'error': 'API key not configured'})
    # Google Places API proxy (use Places backend search)
    url = f"https://maps.googleapis.com/maps/api/place/textsearch/json"
    params = {
        'query': f"{query} farm land agriculture", 
        'key': CSE_SERVER_KEY  # Use CSE_SERVER_KEY as Places key (multi-purpose)
    }
    try:
        resp = requests.get(url, params=params)
        data = resp.json()
        return jsonify(data)
    except Exception as e:
        return jsonify({'error': str(e)})

@app.route('/api/google-search', methods=['GET'])
def google_search():
    query = request.args.get('query', 'agriculture farming tips')
    if not CSE_ID or not CSE_SERVER_KEY or 'placeholder' in CSE_SERVER_KEY:
        return jsonify({'mock': [f"Mock result for '{query}' - Replace API keys for real search"]})
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        'key': CSE_SERVER_KEY,
        'cx': CSE_ID,
        'q': query
    }

@app.route('/store')
def store():
    if 'farmer_id' not in session:
        return redirect('/')
    
    lang = request.args.get('lang', session.get('language', 'en'))
    session['language'] = lang
    farmer = Farmer.query.get(session['farmer_id'])
    if not farmer:
        session.pop('farmer_id')
        return redirect('/')
    
    # Get all products
    products = Product.query.all()
    # Cart from session (simple list of product IDs)
    cart = session.get('cart', [])
    cart_count = len(cart)
    
    # Store messages
    store_messages = {
        'en': {'title': '🛒 Agri Store', 'add_to_cart': 'Add to Cart 🛒', 'view_cart': 'View Cart ({})', 'no_products': 'No products available'},
        'kn': {'title': '🛒 ಕೃಷಿ ದುಕಾನ', 'add_to_cart': 'ಕಾರ್ಟ್ ಗೆ ಸೇರಿಸಿ 🛒', 'view_cart': 'ಕಾರ್ಟ್ ನೋಡಿ ({})', 'no_products': 'ಉತ್ಪನ್ನಗಳು ಲಭ್ಯವಿಲ್ಲ'},
        'hi': {'title': '🛒 कृषि स्टोर', 'add_to_cart': 'कार्ट में जोड़ें 🛒', 'view_cart': 'कार्ट देखें ({})', 'no_products': 'कोई उत्पाद उपलब्ध नहीं'}
    }
    
    return render_template('store.html',
                         lang=lang,
                         farmer=farmer,
                         products=products,
                         cart=cart,
                         cart_count=cart_count,
                         messages=MESSAGES[lang],
                         store_messages=store_messages.get(lang, store_messages['en']))

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'farmer_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'})
    
    data = request.json
    product_id = data.get('product_id')
    if product_id:
        cart = session.get('cart', [])
        if product_id not in cart:
            cart.append(product_id)
            session['cart'] = cart
            session.modified = True
        return jsonify({'success': True, 'cart_count': len(cart)})
    return jsonify({'success': False})

@app.route('/clear_cart', methods=['POST'])
def clear_cart():
    if 'farmer_id' in session:
        session.pop('cart', None)
        session.modified = True
    return jsonify({'success': True})

with app.app_context():

    db.create_all()
    
    # Initialize sample agri products if empty
    if Product.query.count() == 0:
        products = [
            Product(name='Organic Rice Seeds', description='High yield hybrid rice seeds for monsoon season', price=250.0, image='https://images.unsplash.com/photo-1589924691995-e9fb3d6e1925?w=400&h=250&fit=crop', category='seeds', stock=100),
            Product(name='Urea Fertilizer 50kg', description='Nitrogen rich fertilizer for all crops', price=1200.0, image='https://images.unsplash.com/photo-1587372593428-7aabeef686b5?w=400&h=250&fit=crop', category='fertilizers', stock=50),
            Product(name='Drip Irrigation Kit', description='Smart water saving irrigation system', price=4500.0, image='https://images.unsplash.com/photo-1587014611670-94e37440aca7?w=400&h=250&fit=crop', category='equipment', stock=25),
            Product(name='Wheat Seeds Premium', description='Disease resistant wheat variety', price=300.0, image='https://images.unsplash.com/photo-1589924691995-e9fb3d6e1925?w=400&h=250&fit=crop', category='seeds', stock=80),
            Product(name='Pesticide Spray', description='Organic pest control for tomatoes', price=800.0, image='https://images.unsplash.com/photo-1594759672193-898632425f15?w=400&h=250&fit=crop', category='pesticides', stock=40),
            Product(name='Agri Drone Basic', description='Smart farming drone for monitoring', price=15000.0, image='https://images.unsplash.com/photo-1578928316400-9bb3b34a6a69?w=400&h=250&fit=crop', category='drones', stock=10)
        ]
        db.session.bulk_save_objects(products)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)
