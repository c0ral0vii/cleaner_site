(function () {
    'use strict';

    var COOKIE_NAME = 'cleaner_cookie_choice';
    var COOKIE_MAX_AGE = 365 * 24 * 60 * 60;
    var METRIKA_SCRIPT_ID = 'yandexMetrikaScript';
    var lastFocusedElement = null;

    function getChoice() {
        var prefix = COOKIE_NAME + '=';
        var cookies = document.cookie ? document.cookie.split(';') : [];
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.indexOf(prefix) === 0) return decodeURIComponent(cookie.slice(prefix.length));
        }
        return null;
    }

    function hasAnalyticsConsent() {
        return getChoice() === 'all';
    }

    function saveChoice(choice) {
        var secure = window.location.protocol === 'https:' ? '; Secure' : '';
        document.cookie = COOKIE_NAME + '=' + encodeURIComponent(choice)
            + '; Path=/; Max-Age=' + COOKIE_MAX_AGE + '; SameSite=Lax' + secure;
    }

    function getMetrikaId() {
        var meta = document.querySelector('meta[name="yandex-metrika-id"]');
        var value = meta ? meta.getAttribute('content') : '';
        return /^\d+$/.test(value || '') ? Number(value) : null;
    }

    function loadMetrika() {
        var counterId = getMetrikaId();
        if (!counterId || !hasAnalyticsConsent() || document.getElementById(METRIKA_SCRIPT_ID)) return;

        window.ym = window.ym || function () { (window.ym.a = window.ym.a || []).push(arguments); };
        window.ym.l = Date.now();
        var script = document.createElement('script');
        script.id = METRIKA_SCRIPT_ID;
        script.async = true;
        script.src = 'https://mc.yandex.ru/metrika/tag.js';
        script.onload = function () {
            if (!hasAnalyticsConsent()) return;
            window.ym(counterId, 'init', {
                clickmap: true,
                trackLinks: true,
                accurateTrackBounce: true,
                webvisor: false
            });
        };
        document.head.appendChild(script);
    }

    function disableMetrika() {
        var counterId = getMetrikaId();
        if (counterId && typeof window.ym === 'function') window.ym(counterId, 'destruct');
        var script = document.getElementById(METRIKA_SCRIPT_ID);
        if (script) script.remove();
        var cookies = document.cookie ? document.cookie.split(';') : [];
        for (var i = 0; i < cookies.length; i++) {
            var name = cookies[i].split('=')[0].trim();
            if (name.indexOf('_ym_') === 0 || name === '_ym_d' || name === '_ym_uid') {
                document.cookie = name + '=; Path=/; Max-Age=0; SameSite=Lax';
            }
        }
    }

    function bannerHTML() {
        return '<div class="cookie-banner" id="cookieBanner" role="dialog" aria-modal="false" aria-labelledby="cookieTitle">'
            + '<div class="cookie-banner-copy">'
            + '<b id="cookieTitle">Мы используем cookie</b>'
            + '<p>Технические cookie нужны для работы сайта, а аналитику включим только с вашего разрешения. '
            + '<a href="cookies.html">Подробнее в Политике cookie</a></p>'
            + '</div>'
            + '<div class="cookie-banner-actions">'
            + '<button type="button" class="cookie-btn cookie-btn-primary" data-cookie-choice="all">Принять все</button>'
            + '<button type="button" class="cookie-btn cookie-btn-reject" data-cookie-choice="rejected">Отклонить все</button>'
            + '<button type="button" class="cookie-btn cookie-btn-secondary" data-cookie-settings>Настроить</button>'
            + '</div>'
            + '</div>';
    }

    function settingsHTML() {
        return '<div class="cookie-settings" id="cookieSettings" aria-hidden="true">'
            + '<div class="cookie-settings-backdrop" data-cookie-close></div>'
            + '<section class="cookie-settings-dialog" role="dialog" aria-modal="true" aria-labelledby="cookieSettingsTitle">'
            + '<button type="button" class="cookie-settings-close" data-cookie-close aria-label="Закрыть настройки">×</button>'
            + '<h2 id="cookieSettingsTitle">Настройки cookie</h2>'
            + '<p class="cookie-settings-intro">Выберите, какие cookie можно использовать. Технические cookie необходимы для работы сайта и не отключаются.</p>'
            + '<div class="cookie-category">'
            + '<div class="cookie-category-head"><h3>Технические cookie</h3><span class="cookie-always">Всегда включены</span></div>'
            + '<p>Сохраняют ваш выбор cookie и обеспечивают основные функции сайта. Формы заявок и обратной связи работают без аналитических cookie: данные отправляются только после нажатия кнопки отправки.</p>'
            + '</div>'
            + '<div class="cookie-category">'
            + '<div class="cookie-category-head"><div><h3>Аналитические cookie</h3><span class="cookie-service">Яндекс.Метрика</span></div>'
            + '<label class="cookie-switch"><input type="checkbox" id="cookieAnalytics"><span aria-hidden="true"></span><span class="sr-only">Разрешить Яндекс.Метрику</span></label></div>'
            + '<p>Помогают понять, какие страницы посещают пользователи и как улучшается сайт. Яндекс.Метрика загружается только после вашего согласия.</p>'
            + '</div>'
            + '<div class="cookie-settings-actions">'
            + '<button type="button" class="cookie-btn cookie-btn-primary" data-cookie-save>Сохранить настройки</button>'
            + '<button type="button" class="cookie-btn cookie-btn-secondary" data-cookie-choice="all">Принять все</button>'
            + '</div>'
            + '</section></div>';
    }

    function hideBanner() {
        var banner = document.getElementById('cookieBanner');
        if (banner) banner.classList.remove('show');
    }

    function closeSettings() {
        var settings = document.getElementById('cookieSettings');
        if (!settings) return;
        settings.classList.remove('show');
        settings.setAttribute('aria-hidden', 'true');
        document.body.classList.remove('cookie-settings-open');
        if (lastFocusedElement) lastFocusedElement.focus();
    }

    function acceptChoice(choice) {
        if (choice !== 'all') disableMetrika();
        saveChoice(choice);
        hideBanner();
        closeSettings();
        if (choice === 'all') loadMetrika();
    }

    function openSettings() {
        var settings = ensureSettings();
        var analytics = document.getElementById('cookieAnalytics');
        lastFocusedElement = document.activeElement;
        analytics.checked = hasAnalyticsConsent();
        settings.classList.add('show');
        settings.setAttribute('aria-hidden', 'false');
        document.body.classList.add('cookie-settings-open');
        settings.querySelector('.cookie-settings-close').focus();
    }

    function ensureBanner() {
        var banner = document.getElementById('cookieBanner');
        if (banner) return banner;
        document.body.insertAdjacentHTML('beforeend', bannerHTML());
        banner = document.getElementById('cookieBanner');
        banner.addEventListener('click', function (event) {
            var choiceButton = event.target.closest('[data-cookie-choice]');
            if (choiceButton) acceptChoice(choiceButton.getAttribute('data-cookie-choice'));
            if (event.target.closest('[data-cookie-settings]')) openSettings();
        });
        return banner;
    }

    function ensureSettings() {
        var settings = document.getElementById('cookieSettings');
        if (settings) return settings;
        document.body.insertAdjacentHTML('beforeend', settingsHTML());
        settings = document.getElementById('cookieSettings');
        settings.addEventListener('click', function (event) {
            if (event.target.closest('[data-cookie-close]')) closeSettings();
            var choiceButton = event.target.closest('[data-cookie-choice]');
            if (choiceButton) acceptChoice(choiceButton.getAttribute('data-cookie-choice'));
            if (event.target.closest('[data-cookie-save]')) {
                acceptChoice(document.getElementById('cookieAnalytics').checked ? 'all' : 'necessary');
            }
        });
        return settings;
    }

    function showBanner() {
        closeSettings();
        var banner = ensureBanner();
        banner.classList.add('show');
        var firstButton = banner.querySelector('[data-cookie-choice]');
        if (firstButton) firstButton.focus();
    }

    window.openCookieSettings = openSettings;
    window.cookieConsent = {
        getChoice: getChoice,
        hasOptionalConsent: hasAnalyticsConsent
    };

    function init() {
        ensureBanner();
        ensureSettings();
        if (!getChoice()) showBanner();
        else loadMetrika();

        document.addEventListener('keydown', function (event) {
            if (event.key === 'Escape') closeSettings();
        });
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
