(function () {
    'use strict';

    var COOKIE_NAME = 'cleaner_cookie_choice';
    var COOKIE_MAX_AGE = 365 * 24 * 60 * 60;

    function getChoice() {
        var prefix = COOKIE_NAME + '=';
        var cookies = document.cookie ? document.cookie.split(';') : [];
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.indexOf(prefix) === 0) return decodeURIComponent(cookie.slice(prefix.length));
        }
        return null;
    }

    function saveChoice(choice) {
        var secure = window.location.protocol === 'https:' ? '; Secure' : '';
        document.cookie = COOKIE_NAME + '=' + encodeURIComponent(choice)
            + '; Path=/; Max-Age=' + COOKIE_MAX_AGE + '; SameSite=Lax' + secure;
    }

    function bannerHTML() {
        return '<div class="cookie-banner" id="cookieBanner" role="dialog" aria-modal="false" aria-labelledby="cookieTitle">'
            + '<div class="cookie-banner-copy">'
            + '<b id="cookieTitle">Использование cookie</b>'
            + '<p>Используем только технический cookie для сохранения выбора. <a href="cookies.html">Подробнее</a></p>'
            + '</div>'
            + '<div class="cookie-banner-actions">'
            + '<button type="button" class="cookie-btn cookie-btn-primary" data-cookie-choice="all">Принять все</button>'
            + '<button type="button" class="cookie-btn cookie-btn-reject" data-cookie-choice="rejected">Отклонить</button>'
            + '<button type="button" class="cookie-btn cookie-btn-secondary" data-cookie-choice="necessary">Только необходимые</button>'
            + '</div>'
            + '</div>';
    }

    function ensureBanner() {
        var banner = document.getElementById('cookieBanner');
        if (banner) return banner;
        document.body.insertAdjacentHTML('beforeend', bannerHTML());
        banner = document.getElementById('cookieBanner');
        banner.addEventListener('click', function (event) {
            var button = event.target.closest('[data-cookie-choice]');
            if (!button) return;
            saveChoice(button.getAttribute('data-cookie-choice'));
            banner.classList.remove('show');
        });
        return banner;
    }

    function showBanner() {
        var banner = ensureBanner();
        banner.classList.add('show');
        var firstButton = banner.querySelector('[data-cookie-choice]');
        if (firstButton) firstButton.focus();
    }

    window.openCookieSettings = showBanner;
    window.cookieConsent = {
        getChoice: getChoice,
        hasOptionalConsent: function () { return getChoice() === 'all'; }
    };

    function init() {
        ensureBanner();
        if (!getChoice()) showBanner();
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
