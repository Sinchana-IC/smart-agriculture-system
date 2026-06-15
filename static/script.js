// Auto-detect language from browser
function detectLanguage() {
    const lang = navigator.language || navigator.userLanguage || 'en';
    if (lang.includes('kn') || lang.includes('kannada')) return 'kn';
    if (lang.includes('hi') || lang.includes('hindi')) return 'hi';
    return 'en';
}

// Language switcher
document.querySelectorAll('.lang-btn, .lang-switch a').forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        const url = new URL(link.href, window.location.origin);
        const langParam = url.searchParams.get('lang') || 'en';
        localStorage.setItem('preferredLang', langParam);
    });
});

// Load preferred language on page load & init features
window.addEventListener('load', () => {
    const urlParams = new URLSearchParams(window.location.search);
    if (!urlParams.has('lang')) {
        const preferredLang = localStorage.getItem('preferredLang') || detectLanguage();
        urlParams.set('lang', preferredLang);
        window.location.search = urlParams.toString();
        return;
    }
    initFeatures();
});

// Registration form handler + Geolocation
if (document.getElementById('registerForm')) {
    // Add geolocation button if location input exists
    const locationInput = document.getElementById('location');
    if (locationInput && navigator.geolocation) {
        const geoBtn = document.createElement('button');
        geoBtn.type = 'button';
        geoBtn.id = 'geoBtn';
        geoBtn.textContent = '📍 Use My Location';
        geoBtn.className = 'geo-btn';
        geoBtn.style.marginTop = '5px';
        locationInput.parentNode.insertBefore(geoBtn, locationInput.nextSibling);

        geoBtn.addEventListener('click', () => {
            geoBtn.textContent = '📍 Detecting...';
            geoBtn.disabled = true;
            navigator.geolocation.getCurrentPosition(
                async (position) => {
                    const { latitude, longitude } = position.coords;
                    // Simple reverse geocoding mock - replace with real API if needed
                    const locationNames = {
                        '12.97,77.59': 'Bangalore',
                        '28.61,77.23': 'Delhi',
                        '19.07,72.87': 'Mumbai'
                    };
                    const key = `${Math.round(latitude * 100)},${Math.round(longitude * 100)}`;
                    const city = locationNames[key] || `${latitude.toFixed(2)}, ${longitude.toFixed(2)}`;
                    locationInput.value = city;
                    geoBtn.textContent = '📍 Location Set!';
                    setTimeout(() => {
                        geoBtn.textContent = '📍 Use My Location';
                        geoBtn.disabled = false;
                    }, 2000);
                },
                (error) => {
                    alert('Geolocation failed: ' + error.message);
                    geoBtn.textContent = '📍 Use My Location';
                    geoBtn.disabled = false;
                },
                { timeout: 10000, enableHighAccuracy: true }
            );
        });
    }

    document.getElementById('registerForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const formData = {
            name: document.getElementById('name').value.trim(),
            phone: document.getElementById('phone').value.trim(),
            location: document.getElementById('location').value.trim(),
            crop: document.getElementById('crop').value,
            language: document.getElementById('language').value
        };

        if (!formData.name || !formData.phone || !formData.location || !formData.crop) {
            alert(`Please fill all required fields: ${!formData.name ? 'Name ' : ''}${!formData.phone ? 'Phone ' : ''}${!formData.location ? 'Location ' : ''}${!formData.crop ? 'Crop' : ''}`);
            return;
        }

        try {
            const response = await fetch('/register', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });
            const result = await response.json();
            if (result.success) {
                window.location.href = `/dashboard?lang=${formData.language}`;
            } else {
                alert(result.error || 'Registration failed. Please try again.');
            }
        } catch (error) {
            console.error('Registration error:', error);
            alert('Network error. Please check your connection and try again.');
        }
    });
}

// New Features Initialization
function initFeatures() {
    // Voice Assistant
    const voiceBtn = document.getElementById('voiceBtn');
    const voiceOutput = document.getElementById('voiceOutput');
    if (voiceBtn && 'webkitSpeechRecognition' in window) {
        const recognition = new webkitSpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        recognition.lang = 'en-US'; // Extend for hi/kn if needed

        voiceBtn.addEventListener('click', () => {
            recognition.start();
            voiceBtn.textContent = '🎤 Listening...';
            voiceBtn.disabled = true;
        });

        recognition.onresult = (event) => {
            const command = event.results[0][0].transcript.toLowerCase();
            voiceOutput.textContent = `Heard: "${command}"`;
            handleVoiceCommand(command);
            voiceBtn.textContent = '🎤 Start Voice';
            voiceBtn.disabled = false;
        };

        recognition.onerror = () => {
            voiceOutput.textContent = 'Voice recognition error';
            voiceBtn.textContent = '🎤 Start Voice';
            voiceBtn.disabled = false;
        };
    } else if (voiceBtn) {
        voiceBtn.textContent = '🎤 Voice not supported';
        voiceBtn.disabled = true;
    }

    // Land Search
    const searchLandBtn = document.getElementById('searchLandBtn');
    const landSearchInput = document.getElementById('landSearch');
    if (searchLandBtn && window.google && window.google.maps) {
        searchLandBtn.addEventListener('click', async () => {
            const query = landSearchInput.value.trim();
            if (!query) return alert('Enter search query');
            
            try {
                const response = await fetch(`/api/map-search?query=${encodeURIComponent(query)}`);
                const data = await response.json();
                if (data.results && data.results[0]) {
                    const place = data.results[0];
                    const geocoder = new google.maps.Geocoder();
                    geocoder.geocode({address: place.formatted_address}, (results, status) => {
                        if (status === 'OK' && map) {
                            map.setCenter(results[0].geometry.location);
                            new google.maps.Marker({
                                position: results[0].geometry.location,
                                map: map,
                                title: place.name
                            });
                        }
                    });
                }
            } catch (e) {
                alert('Search error: ' + e.message);
            }
        });
    }

    // Google Search
    const googleSearchBtn = document.getElementById('googleSearchBtn');
    const googleQueryInput = document.getElementById('googleQuery');
    const searchResults = document.getElementById('searchResults');
    if (googleSearchBtn) {
        googleSearchBtn.addEventListener('click', async () => {
            const query = googleQueryInput.value.trim() || 'agriculture farming';
            try {
                const response = await fetch(`/api/google-search?query=${encodeURIComponent(query)}`);
                const data = await response.json();
                if (data.mock) {
                    searchResults.innerHTML = data.mock.map(m => `<div class="search-result">${m}</div>`).join('');
                } else if (data.items) {
                    searchResults.innerHTML = data.items.slice(0,5).map(item => 
                        `<div class="search-result"><a href="${item.link}" target="_blank">${item.title}</a><p>${item.snippet}</p></div>`
                    ).join('');
                } else {
                    searchResults.innerHTML = '<p>No results found</p>';
                }
            } catch (e) {
                searchResults.innerHTML = '<p>Search error</p>';
            }
        });
    }
}

function handleVoiceCommand(command) {
    const voiceOutput = document.getElementById('voiceOutput');
    if (command.includes('search land') || command.includes('map')) {
        const match = command.match(/near (.+)/);
        const query = match ? match[1] : document.getElementById('landSearch').value || 'farm';
        document.getElementById('landSearch').value = query;
        document.getElementById('searchLandBtn').click();
        voiceOutput.textContent += ' - Searching land on map';
    } else if (command.includes('search') || command.includes('google')) {
        const match = command.match(/search (.+)/);
        const query = match ? match[1] : 'agri tips';
        document.getElementById('googleQuery').value = query;
        document.getElementById('googleSearchBtn').click();
        voiceOutput.textContent += ' - Google search initiated';
    } else if (command.includes('store') || command.includes('shop')) {
        window.location.href = '/store?lang=' + document.body.className;
        voiceOutput.textContent += ' - Going to store';
    } else if (command.includes('weather')) {
        voiceOutput.textContent += ' - Weather already shown above';
    } else {
        voiceOutput.textContent += ' - Command not recognized. Try "search land near city", "google search query", or "store"';
    }
}

// Store cart functionality
function initStore() {
    // Add to cart buttons
    document.querySelectorAll('.add-to-cart-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const productId = btn.dataset.productId;
            try {
                const response = await fetch('/add_to_cart', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({product_id: productId})
                });
                const result = await response.json();
                if (result.success) {
                    btn.textContent = '✅ Added!';
                    btn.style.background = '#28a745';
                    setTimeout(() => {
                        location.reload(); // Refresh cart count
                    }, 1000);
                }
            } catch (e) {
                alert('Add to cart failed');
            }
        });
    });

    // Clear cart
    if (typeof clearCart === 'function') {
        window.clearCart = function() {
            fetch('/clear_cart', {method: 'POST'}).then(() => location.reload());
        };
    }
}

window.addEventListener('load', () => {
    if (document.querySelector('.store-grid')) {
        initStore();
    }
    // Existing initFeatures()...
});
