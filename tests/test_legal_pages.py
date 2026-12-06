from pathlib import Path

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"


def test_legal_pages_and_cookie_controls_are_available() -> None:
    index = (FRONTEND_DIR / "index.html").read_text()
    privacy = (FRONTEND_DIR / "privacy.html").read_text()
    cookies = (FRONTEND_DIR / "cookies.html").read_text()
    cookie_script = (FRONTEND_DIR / "cookie-consent.js").read_text()

    assert 'href="privacy.html"' in index
    assert 'href="cookies.html"' in index
    assert "№ 99-З" in privacy
    assert "cleaner_cookie_choice" in cookies
    assert 'data-cookie-choice="all"' in cookie_script
    assert 'data-cookie-choice="rejected"' in cookie_script
    assert "data-cookie-settings" in cookie_script
    assert "cookieAnalytics" in cookie_script
    assert "Яндекс.Метрика" in cookie_script
    assert "Тихевич Игорь Валентинович" in privacy
    assert "АВ3764466" in privacy
    assert "Igor-director@yandex.ru" in privacy
    assert "Тихевич И. В." in index
    assert "Тихевич Игорь Валентинович" not in index
    assert "Igor-director@yandex.ru" not in index


def test_cookie_banner_loads_metrika_only_after_consent() -> None:
    cookie_script = (FRONTEND_DIR / "cookie-consent.js").read_text().lower()

    assert "google-analytics" not in cookie_script
    assert "facebook pixel" not in cookie_script
    assert "mc.yandex.ru/metrika/tag.js" in cookie_script
    assert "hasanalyticsconsent()" in cookie_script
    assert "if (!counterid || !hasanalyticsconsent()" in cookie_script


def test_order_buttons_and_requests_have_duplicate_protection() -> None:
    index = (FRONTEND_DIR / "index.html").read_text()
    scripts = (FRONTEND_DIR / "scripts.js").read_text()

    assert index.count("data-order-submit") == 8
    assert "orderRequestInFlight" in scripts
    assert "Idempotency-Key" in scripts
