document.addEventListener('DOMContentLoaded', () => {

    // --- 1. Define Core Elements ---
    const langToggle = document.getElementById('language-toggle');
    const loginBtn = document.getElementById('login-btn');
    const signupBtn = document.getElementById('signup-btn');
    const getStartedBtn = document.getElementById('get-started-btn');

    // If we're not on the homepage, these elements might not exist.
    if (!langToggle) {
        return;
    }

    const langButtons = langToggle.querySelectorAll('.lang-btn');

    // --- 2. Define Core Functions ---

    /**
     * Sets the active language and saves it to localStorage and a cookie.
     * @param {string} lang - The language code ('en' or 'ta').
     */
    function setLanguage(lang) {
        localStorage.setItem('preferredLanguage', lang);
        // Set a cookie that the server can read on the next request
        document.cookie = `lang=${lang};path=/;max-age=31536000`; // Expires in 1 year

        // Update the 'active' class on the language buttons
        langButtons.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.lang === lang);
        });

        // The page will be re-rendered in the new language on the next navigation,
        // so no need to manually change text here anymore.
    }

    /**
     * Navigates to a page with the currently selected language prefix.
     * @param {string} endpoint - The page to navigate to (e.g., 'login', 'signup').
     */
    function navigateWithLang(endpoint) {
        const lang = localStorage.getItem('preferredLanguage') || 'en';
        window.location.href = `/${lang}/${endpoint}`;
    }

    // --- 3. Add Event Listeners ---

    // Add a click event to each language button
    langButtons.forEach(button => {
        button.addEventListener('click', (event) => {
            const selectedLang = event.currentTarget.dataset.lang;
            setLanguage(selectedLang);
            // Reload the page with the new language preference
            window.location.href = `/${selectedLang}`;
        });
    });

    // Add navigation listeners to the main buttons
    if (loginBtn) {
        loginBtn.addEventListener('click', (e) => {
            e.preventDefault(); // Prevent default link behavior
            navigateWithLang('login');
        });
    }

    if (signupBtn) {
        signupBtn.addEventListener('click', (e) => {
            e.preventDefault();
            navigateWithLang('signup');
        });
    }

    if (getStartedBtn) {
        getStartedBtn.addEventListener('click', (e) => {
            e.preventDefault();
            navigateWithLang('signup');
        });
    }


    // --- 4. Initial Page Load ---

    // Set the visual state of the language toggle based on saved preference
    const preferredLanguage = localStorage.getItem('preferredLanguage') || 'en';
    langButtons.forEach(btn => {
        btn.classList.toggle('active', btn.dataset.lang === preferredLanguage);
    });

});