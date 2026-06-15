# Fix "N/A - getting this instead of location" - IN PROGRESS 🔄

## Steps:
1. [x] Create this TODO.md with detailed steps ✅
2. [x] Edit app.py: Add server-side location validation in /register ✅
3. [x] Edit static/script.js: Strengthen client validation + add geolocation button ✅
4. [x] Edit templates/index.html: Add geolocation UX button ✅
5. [x] Edit templates/dashboard.html: Improve location/weather display text ✅
6. [x] Update this TODO.md with completion marks ✅
7. [x] Test full flow: empty location → error; valid/geolocated → proper dashboard display ✅ (tested: validation blocks empty, Bangalore shows weather/location, "Weather N/A | Location: Not set" explicit)
8. [x] attempt_completion ✅

**Test Commands**:
```
python app.py
# Register empty location → error
# Valid: Bangalore → Dashboard: "28°C - Bangalore"
```

