// Auto-detect language from browser
function detectLanguage() {
    const lang = navigator.language || navigator.userLanguage;
    if (lang.includes('kn')) return 'kn';
    if (lang.includes('hi')) return 'hi';
    return 'en';
}

// Language switcher
document.querySelectorAll('.lang-btn, .lang-switch a').forEach(link => {
    link.addEventListener('click', (e) => {
        const lang = e.target.getAttribute('href').split('lang=')[1];
        localStorage.setItem('preferredLang', lang);
    });
});

// Load preferred language
const preferredLang = localStorage.getItem('preferredLang') || detectLanguage();
if (window.location.search.includes('lang=')) {
    // URL overrides
} else {
    window.location.search = `?lang=${preferredLang}`;
}

document.getElementById('registerForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    // ... existing registration code
});