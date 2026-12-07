(function () {
    'use strict';

    function vIco(id, cls) {
        return '<svg class="v-ico' + (cls ? ' ' + cls : '') + '"><use href="#' + id + '"/></svg>';
    }

    /* ============ КОНФИГУРАЦИЯ ============ */
    var ORDERS_ENDPOINT = '/api/v1/orders';
    var SITE_CONFIG_ENDPOINT = '/api/v1/site-config';
    var MINIMUM_ORDER = 100;
    var METRIKA_COUNTER_ID = 114936332;

    /* ============ СПРАВОЧНИКИ КАЛЬКУЛЯТОРА ============ */
    var TABS = [
        { id: 'sofa', icon: 'c-sofa', name: 'Диван' },
        { id: 'chair', icon: 'c-chair', name: 'Кресло' },
        { id: 'stool', icon: 'c-stool', name: 'Стул' },
        { id: 'pouf', icon: 'c-pouf', name: 'Пуфик' },
        { id: 'mattress', icon: 'c-mattress', name: 'Матрас' },
        { id: 'pillow', icon: 'c-pillow', name: 'Подушка' }
    ];

    var SOFA_TYPES = [
        { id: 'direct', name: 'Прямой' },
        { id: 'corner', name: 'Угловой' },
        { id: 'accordion', name: 'Аккордеон' }
    ];
    var SOFA_METERS = [
        { id: 'm15', label: 'до 1,5 м' },
        { id: 'm2', label: 'до 2 м' },
        { id: 'm23', label: 'до 2,3 м' },
        { id: 'm27', label: 'до 2,7 м' },
        { id: 'm3', label: 'до 3 м' },
        { id: 'm3p', label: 'более 3 м' }
    ];
    var SOFA_PRICES = {
        direct: { m15: 100, m2: 130, m23: 150, m27: 180, m3: 200, m3p: 220 },
        corner: { m2: 120, m23: 150, m27: 160, m3: 180, m3p: 220 },
        accordion: { m15: 100, m2: 130, m23: 150, m27: 180, m3: 200, m3p: 220 }
    };

    var FABRICS = [
        { id: 'unknown', name: 'Не знаю — по фото', coef: 1 },
        { id: 'std', name: 'Гладкая ткань (без ворса)', coef: 1 },
        { id: 'velour', name: 'Короткий ворс (велюр)', coef: 1 },
        { id: 'flock', name: 'Флок', coef: 2 },
        { id: 'suede', name: 'Искусственная замша', coef: 1.5 }
    ];

    var CHAIR_KINDS = [
        { id: 'soft', name: 'Мягкое', price: 50 },
        { id: 'bed', name: 'Кресло-кровать', price: 80 },
        { id: 'office', name: 'Офисное', price: 30 }
    ];
    var STOOL_KINDS = [
        { id: 'back', name: 'Со спинкой', price: 20 },
        { id: 'noback', name: 'Без спинки', price: 15 }
    ];
    var POUF_KINDS = [
        { id: 'p40', name: '40×40 см', price: 15 },
        { id: 'p80', name: '80×80 см', price: 25 }
    ];
    var MATTRESS_SIZES = [
        { id: 'kids', name: 'Детский', price: 50 },
        { id: '90', name: '90×200', price: 50 },
        { id: '120', name: '120×200', price: 70 },
        { id: '140', name: '140×200', price: 90 },
        { id: '160', name: '160×200', price: 110 },
        { id: '180', name: '180×200', price: 130 },
        { id: '200', name: '200×200', price: 150 }
    ];
    var PILLOW_SIZES = [
        { id: '10', name: 'Маленькая', price: 10 },
        { id: '15', name: 'Средняя', price: 15 },
        { id: '20', name: 'Большая', price: 20 }
    ];

    var EXTRAS_DEF = {
        sofa: [
            { id: 'smell', name: 'Удаление запаха', price: 30, qtyRule: 'capped' },
            { id: 'pillows', name: 'Чистка подушек', price: 20, qtyRule: 'unlimited' }
        ],
        chair: [{ id: 'smell', name: 'Удаление запаха', price: 30, qtyRule: 'capped' }],
        stool: [{ id: 'smell', name: 'Удаление запаха', price: 10, qtyRule: 'capped' }],
        pouf: [{ id: 'smell', name: 'Удаление запаха', price: 10, qtyRule: 'capped' }],
        mattress: [
            { id: 'smell', name: 'Удаление запаха', price: 30, qtyRule: 'capped' },
            { id: 'bleach', name: 'Отбеливание ткани', price: 30, qtyRule: 'capped' }
        ],
        pillow: [{ id: 'smell', name: 'Удаление запаха', price: 10, qtyRule: 'capped' }]
    };
    var STANDALONE_SERVICES = [
        { id: 'pet_hair', name: 'Удаление шерсти', price: 20, price_prefix: 'от' },
        { id: 'tufting', name: 'Каретная стяжка', price: 1.5, price_suffix: 'коэф.' },
        { id: 'old_stain', name: 'Сложное застарелое пятно', price: 20, price_prefix: '+' }
    ];
    var QUICK_SETS = [
        { id: 'cat_sofa', name: 'Кот пометил диван', subtitle: 'Прямой 2 м + запах', icon: '🐱', price: 160 },
        { id: 'mattress', name: 'Матрас 160×200', subtitle: '1 сторона + сушка', icon: '🛏️', price: 110 },
        { id: 'corner_pillows', name: 'Угловой + 2 подушки', subtitle: 'Диван 2,7 м', icon: '🛋️', price: 200 },
        { id: 'chair_stools', name: 'Кресло + 4 стула', subtitle: 'Со спинкой', icon: '🪑', price: 130 },
        { id: 'wine_sofa', name: 'Вино или кофе', subtitle: 'Диван до 2,3 м, велюр', icon: '☕', price: 150 },
        { id: 'bu_sofa', name: 'Б/у угловой диван', subtitle: '2,7 м + запах + санитария', icon: '📦', price: 190 }
    ];

    function applyCalculatorConfig(config) {
        if (!config) return;
        if (Array.isArray(config.tabs)) TABS = config.tabs;
        if (Array.isArray(config.sofa_types)) SOFA_TYPES = config.sofa_types;
        if (Array.isArray(config.sofa_meters)) SOFA_METERS = config.sofa_meters;
        if (config.sofa_prices) SOFA_PRICES = config.sofa_prices;
        if (Array.isArray(config.fabrics)) FABRICS = config.fabrics;
        if (Array.isArray(config.chair_kinds)) CHAIR_KINDS = config.chair_kinds;
        if (Array.isArray(config.stool_kinds)) STOOL_KINDS = config.stool_kinds;
        if (Array.isArray(config.pouf_kinds)) POUF_KINDS = config.pouf_kinds;
        if (Array.isArray(config.mattress_sizes)) MATTRESS_SIZES = config.mattress_sizes;
        if (Array.isArray(config.pillow_sizes)) PILLOW_SIZES = config.pillow_sizes;
        if (config.extras) EXTRAS_DEF = config.extras;
        if (Array.isArray(config.standalone_services)) STANDALONE_SERVICES = config.standalone_services;
        if (Array.isArray(config.quick_sets)) QUICK_SETS = config.quick_sets;
        if (Number(config.minimum_order) > 0) MINIMUM_ORDER = Number(config.minimum_order);
    }

    function renderQuickSets() {
        var grid = document.getElementById('quickSetsGrid');
        if (!grid) return;
        var section = grid.closest('.hero-scenarios');
        if (section) section.style.display = QUICK_SETS.length ? '' : 'none';
        var html = '';
        for (var i = 0; i < QUICK_SETS.length; i++) {
            var item = QUICK_SETS[i];
            html += '<button type="button" class="hs-card" data-scenario="' + esc(item.id) + '">'
                + '<div class="hs-left"><span class="hs-ico">' + esc(item.icon || '⚡') + '</span><div>'
                + '<div class="hs-name">' + esc(item.name) + '</div>'
                + '<div class="hs-sub">' + esc(item.subtitle || '') + '</div></div></div>'
                + '<div class="hs-right"><span class="hs-price">' + fmt(Number(item.price)) + ' BYN</span>'
                + '<span class="hs-added-badge">✓ Добавлено</span></div></button>';
        }
        grid.innerHTML = html;
    }

    function priceRow(name, price) {
        return '<tr><td>' + esc(name) + '</td><td>' + price + '</td></tr>';
    }

    function renderPublicPriceTables() {
        var sofaTable = document.getElementById('sofaPriceTable');
        var mattressTable = document.getElementById('mattressPriceTable');
        var miscTable = document.getElementById('miscPriceTable');
        var minimumOrderText = document.getElementById('minimumOrderText');

        if (sofaTable) {
            var sofaHtml = '';
            for (var s = 0; s < SOFA_TYPES.length; s++) {
                var type = SOFA_TYPES[s];
                for (var m = 0; m < SOFA_METERS.length; m++) {
                    var meter = SOFA_METERS[m];
                    var price = SOFA_PRICES[type.id] && SOFA_PRICES[type.id][meter.id];
                    if (price) sofaHtml += priceRow('Диван ' + type.name.toLowerCase() + ' ' + meter.label, fmt(price) + ' BYN');
                }
            }
            for (var c = 0; c < CHAIR_KINDS.length; c++) {
                sofaHtml += priceRow('Кресло ' + CHAIR_KINDS[c].name.toLowerCase(), fmt(CHAIR_KINDS[c].price) + ' BYN');
            }
            sofaTable.innerHTML = sofaHtml;
        }

        if (mattressTable) {
            var mattressHtml = '';
            for (var i = 0; i < MATTRESS_SIZES.length; i++) {
                var mattress = MATTRESS_SIZES[i];
                mattressHtml += priceRow(
                    'Матрас ' + mattress.name.toLowerCase() + ' (1 / 2 стороны)',
                    fmt(mattress.price) + ' / ' + fmt(mattress.price * 2) + ' BYN'
                );
            }
            mattressTable.innerHTML = mattressHtml;
        }

        if (miscTable) {
            var miscHtml = '';
            var groups = [
                { prefix: 'Стул ', items: STOOL_KINDS },
                { prefix: 'Пуфик ', items: POUF_KINDS },
                { prefix: 'Подушка ', items: PILLOW_SIZES }
            ];
            for (var g = 0; g < groups.length; g++) {
                for (var n = 0; n < groups[g].items.length; n++) {
                    var item = groups[g].items[n];
                    miscHtml += priceRow(groups[g].prefix + item.name.toLowerCase(), fmt(item.price) + ' BYN');
                }
            }
            for (var x = 0; x < STANDALONE_SERVICES.length; x++) {
                var service = STANDALONE_SERVICES[x];
                var value = (service.price_prefix || '') + (service.price_prefix ? ' ' : '') + fmt(service.price) + ' ' + (service.price_suffix || 'BYN');
                miscHtml += priceRow(service.name, value);
            }
            miscTable.innerHTML = miscHtml;
        }

        if (minimumOrderText) minimumOrderText.textContent = 'Минимальный заказ — ' + fmt(MINIMUM_ORDER) + ' BYN. Сушка турбосушкой уже включена в стоимость.';
    }

    function applySiteImages(images) {
        (images || []).forEach(function (image) {
            var caseMatch = image.key.match(/^case_(\d+)_(before|after)$/);
            if (caseMatch && image.caption_title && image.caption_text) {
                var caption = document.querySelector('[data-case-caption="' + caseMatch[1] + '"]');
                if (caption) {
                    caption.querySelector('b').textContent = image.caption_title;
                    caption.querySelector('span').textContent = image.caption_text;
                }
            }
            if (image.media_type === 'video') {
                var videos = document.querySelectorAll('[data-site-video="' + image.key + '"]');
                for (var v = 0; v < videos.length; v++) {
                    var sources = videos[v].querySelectorAll('source');
                    for (var s = 0; s < sources.length; s++) sources[s].src = image.desktop_url;
                    videos[v].load();
                    var playResult = videos[v].play();
                    if (playResult && typeof playResult.catch === 'function') playResult.catch(function () {});
                }
                return;
            }
            var poster = document.querySelector('[data-site-image-poster="' + image.key + '"]');
            if (poster) poster.setAttribute('poster', image.desktop_url);

            var elements = document.querySelectorAll('[data-site-image="' + image.key + '"]');
            for (var i = 0; i < elements.length; i++) {
                var element = elements[i];
                element.src = image.desktop_url;
                element.srcset = image.mobile_url + ' ' + image.mobile_width + 'w, '
                    + image.tablet_url + ' ' + image.tablet_width + 'w, '
                    + image.desktop_url + ' ' + image.desktop_width + 'w';
                if (element.classList.contains('ba-img')) {
                    element.sizes = '(max-width: 600px) calc(100vw - 24px), (max-width: 900px) calc(50vw - 24px), 370px';
                }
                if (image.alt) element.alt = image.alt;
            }
        });
    }

    function applySiteContacts(contacts) {
        if (!contacts) return;
        var links = [
            ['a[href^="tel:"]', contacts.phone_url],
            ['a[href^="https://wa.me/"]', contacts.whatsapp_url],
            ['a[href^="viber://chat"]', contacts.viber_url],
            ['a[href^="https://t.me/"]', contacts.telegram_url]
        ];
        for (var i = 0; i < links.length; i++) {
            var elements = document.querySelectorAll(links[i][0]);
            for (var n = 0; n < elements.length; n++) {
                elements[n].setAttribute('href', links[i][1]);
            }
        }
        var instagramLinks = document.querySelectorAll('[data-contact-instagram-link]');
        for (var x = 0; x < instagramLinks.length; x++) {
            instagramLinks[x].setAttribute('href', contacts.instagram_url);
        }
        var yandexMapsLinks = document.querySelectorAll('[data-contact-yandex-maps]');
        for (var y = 0; y < yandexMapsLinks.length; y++) {
            yandexMapsLinks[y].setAttribute('href', contacts.yandex_maps_url);
        }
        var yandexReviewLinks = document.querySelectorAll('[data-contact-yandex-reviews]');
        for (var r = 0; r < yandexReviewLinks.length; r++) {
            yandexReviewLinks[r].setAttribute('href', contacts.yandex_reviews_url);
        }
        var phoneLabels = document.querySelectorAll('[data-contact-phone]');
        for (var p = 0; p < phoneLabels.length; p++) {
            phoneLabels[p].textContent = contacts.phone_display;
        }
        var instagramLabels = document.querySelectorAll('[data-contact-instagram]');
        for (var g = 0; g < instagramLabels.length; g++) {
            instagramLabels[g].textContent = '@' + contacts.instagram_username
                + ' · фото «до/после», видео процесса';
        }
    }

    function loadSiteConfig() {
        return fetch(SITE_CONFIG_ENDPOINT, {
            headers: { 'Accept': 'application/json' },
            credentials: 'same-origin',
            cache: 'no-store'
        }).then(function (response) {
            if (!response.ok) throw new Error('Site config request failed with status ' + response.status);
            return response.json();
        }).then(function (config) {
            applyCalculatorConfig(config.calculator);
            applySiteContacts(config.contacts);
            applySiteImages(config.images);
        });
    }

    function createEmptyDraft() {
        return {
            sofa: { kind: null, meter: null, fabric: 'unknown', qty: 1, extras: {} },
            chair: { kind: null, fabric: 'unknown', qty: 1, extras: {} },
            stool: { kind: null, fabric: 'unknown', qty: 1, extras: {} },
            pouf: { kind: null, fabric: 'unknown', qty: 1, extras: {} },
            mattress: { size: null, sides: null, qty: 1, extras: {} },
            pillow: { kind: null, fabric: 'unknown', qty: 1, extras: {} }
        };
    }

    /* ============ СОСТОЯНИЕ ============ */
    var state = {
        mode: 'calc',
        activeTab: 'sofa',
        activeMainId: null,
        photoBoxExpanded: false,
        isTotalVisible: true,
        cart: [],
        draft: createEmptyDraft()
    };

    var uidCounter = 1;
    function uid(prefix) { return (prefix || 'id') + '_' + Date.now() + '_' + (uidCounter++); }

    var calcFiles = [];
    var photoFiles = [];
    var pfFiles = [];
    var finalFiles = [];
    var qoFiles = [];
    var MAX_ORDER_PHOTOS = 10;

    /* ============ УТИЛИТЫ ============ */
    function fmt(n) { var r = Math.round(n * 100) / 100; return (r === Math.floor(r)) ? String(r) : r.toFixed(2).replace('.', ','); }
    function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
    function byId(list, id) { for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i]; return null; }

    function trackMetrikaGoal(target, payload) {
        if (typeof window.ym !== 'function') return;

        var params = { order_source: payload.source || 'unknown' };
        if (typeof payload.total === 'number') {
            params.order_price = payload.total;
            params.currency = payload.currency || 'BYN';
        }
        window.ym(METRIKA_COUNTER_ID, 'reachGoal', target, params);
    }

    window.closeMobileMenu = function () {
        var mm = document.getElementById('mmenu');
        if (mm) mm.classList.remove('open');
    };

    /* ============ ВАЛИДАЦИЯ И РАСЧЁТ ЦЕНЫ ============ */
    function isDraftComplete(cat, d) {
        if (!cat || !d) return false;
        if (cat === 'sofa') return !!(d.kind && d.meter && SOFA_PRICES[d.kind] && SOFA_PRICES[d.kind][d.meter]);
        if (cat === 'chair') return !!d.kind;
        if (cat === 'stool') return !!d.kind;
        if (cat === 'pouf') return !!d.kind;
        if (cat === 'mattress') return !!(d.size && d.sides);
        if (cat === 'pillow') return !!d.kind;
        return false;
    }

    function getValidationMessage(cat, d, cartIsEmpty) {
        if (!cat || isDraftComplete(cat, d)) return '';
        var tail = cartIsEmpty ? '' : ', чтобы добавить к расчёту';
        if (cat === 'sofa') return 'Укажите тип и размер дивана' + tail;
        if (cat === 'mattress') return (d.size && !d.sides) ? 'Укажите количество сторон (1 или 2)' + tail : 'Укажите размер матраса' + tail;
        if (cat === 'chair') return 'Выберите тип кресла' + tail;
        if (cat === 'stool') return 'Выберите тип стула' + tail;
        if (cat === 'pouf') return 'Выберите размер пуфика' + tail;
        if (cat === 'pillow') return 'Выберите размер подушки' + tail;
        return '';
    }

    function computeBasePrice(cat, d) {
        if (cat === 'sofa') return SOFA_PRICES[d.kind][d.meter];
        if (cat === 'chair') return byId(CHAIR_KINDS, d.kind).price;
        if (cat === 'stool') return byId(STOOL_KINDS, d.kind).price;
        if (cat === 'pouf') return byId(POUF_KINDS, d.kind).price;
        if (cat === 'mattress') return byId(MATTRESS_SIZES, d.size).price * (parseInt(d.sides, 10) === 2 ? 2 : 1);
        if (cat === 'pillow') return byId(PILLOW_SIZES, d.kind).price;
        return 0;
    }

    function computeMainUnitPrice(cat, d) {
        if (!isDraftComplete(cat, d)) return 0;
        var fab = (cat !== 'mattress' && d.fabric) ? byId(FABRICS, d.fabric) : null;
        var fabCoef = fab ? fab.coef : 1;
        return Math.round(computeBasePrice(cat, d) * fabCoef * 100) / 100;
    }

    function computeFormulaText(cat, d) {
        if (!isDraftComplete(cat, d)) return '';
        var base = computeBasePrice(cat, d);
        var fab = (cat !== 'mattress' && d.fabric) ? byId(FABRICS, d.fabric) : null;
        if (cat === 'mattress') {
            var sideP = byId(MATTRESS_SIZES, d.size).price;
            return (parseInt(d.sides, 10) === 2) ? (fmt(sideP) + ' BYN × 2 стороны') : '';
        }
        if (fab && fab.coef > 1) {
            return 'База ' + fmt(base) + ' BYN × ' + fab.coef + ' (' + fab.name.toLowerCase() + ')';
        }
        return '';
    }

    function computeMainName(cat, d) {
        var fabObj = (cat !== 'mattress' && d.fabric) ? byId(FABRICS, d.fabric) : null;
        var fab = fabObj ? ', ' + fabObj.name : '';
        if (cat === 'sofa') return 'Диван ' + byId(SOFA_TYPES, d.kind).name.toLowerCase() + ' ' + byId(SOFA_METERS, d.meter).label + fab;
        if (cat === 'chair') return 'Кресло ' + byId(CHAIR_KINDS, d.kind).name.toLowerCase() + fab;
        if (cat === 'stool') return 'Стул ' + byId(STOOL_KINDS, d.kind).name.toLowerCase() + fab;
        if (cat === 'pouf') return 'Пуфик ' + byId(POUF_KINDS, d.kind).name + fab;
        if (cat === 'mattress') return 'Матрас ' + byId(MATTRESS_SIZES, d.size).name.toLowerCase() + ', ' + (parseInt(d.sides, 10) === 2 ? '2 стороны' : '1 сторона');
        if (cat === 'pillow') return 'Подушка ' + byId(PILLOW_SIZES, d.kind).name.toLowerCase() + fab;
        return '';
    }

    function getCartSubtotal() {
        var sum = 0;
        for (var i = 0; i < state.cart.length; i++) {
            sum += state.cart[i].price * state.cart[i].qty;
        }
        return Math.round(sum * 100) / 100;
    }

    /* ============ ПУЛЬСАЦИЯ КОРЗИНЫ И УВЕДОМЛЕНИЕ ПРИ АВТОДОБАВЛЕНИИ ============ */
    function triggerCartFeedback(addedName) {
        var cartBox = document.getElementById('cartBox');
        if (cartBox) {
            cartBox.classList.remove('pulse-highlight');
            void cartBox.offsetWidth;
            cartBox.classList.add('pulse-highlight');
        }
        if (addedName) {
            showToast('✅ ' + addedName + ' добавлен в расчёт ниже');
        }
    }

    /* ============ СИНХРОНИЗАЦИЯ ЧЕРНОВИКА И КОРЗИНЫ ============ */
    function clampCappedAddonsForParent(parentItem) {
        var cat = parentItem.category;
        var d = (state.activeMainId === parentItem.id) ? state.draft[cat] : null;
        for (var i = 0; i < state.cart.length; i++) {
            var a = state.cart[i];
            if (a.type === 'addon' && a.parentId === parentItem.id) {
                var exDef = byId(EXTRAS_DEF[cat] || [], a.addonKey);
                if (exDef && exDef.qtyRule === 'capped' && a.qty > parentItem.qty) {
                    a.qty = parentItem.qty;
                    if (d && d.extras) d.extras[a.addonKey] = a.qty;
                }
            }
        }
    }

    function syncDraftToCart() {
        var cat = state.activeTab;
        var d = state.draft[cat];
        if (!isDraftComplete(cat, d)) return null;

        var unitPrice = computeMainUnitPrice(cat, d);
        var itemName = computeMainName(cat, d);
        var formula = computeFormulaText(cat, d);
        var mainQty = Math.max(1, parseInt(d.qty, 10) || 1);
        var mainItem = state.activeMainId ? byId(state.cart, state.activeMainId) : null;

        if (!mainItem) {
            var newMainId = uid('m');
            mainItem = {
                id: newMainId,
                name: itemName,
                formula: formula,
                price: unitPrice,
                qty: mainQty,
                type: 'main',
                parentId: null,
                category: cat,
                params: JSON.parse(JSON.stringify(d))
            };
            state.cart.push(mainItem);
            state.activeMainId = newMainId;

            var exList = EXTRAS_DEF[cat] || [];
            for (var i = 0; i < exList.length; i++) {
                var ex = exList[i];
                var exQty = d.extras && d.extras[ex.id] ? parseInt(d.extras[ex.id], 10) : 0;
                if (exQty > 0) {
                    if (ex.qtyRule === 'capped') exQty = Math.min(exQty, mainQty);
                    d.extras[ex.id] = exQty;
                    state.cart.push({
                        id: uid('a'),
                        name: ex.name,
                        price: ex.price,
                        qty: exQty,
                        qtyRule: ex.qtyRule,
                        type: 'addon',
                        parentId: newMainId,
                        addonKey: ex.id
                    });
                }
            }
            return itemName;
        } else {
            mainItem.name = itemName;
            mainItem.formula = formula;
            mainItem.price = unitPrice;
            mainItem.qty = mainQty;
            mainItem.category = cat;
            mainItem.params = JSON.parse(JSON.stringify(d));
            clampCappedAddonsForParent(mainItem);
            return null;
        }
    }

    function setDraftQty(newQty) {
        var cat = state.activeTab;
        var d = state.draft[cat];
        newQty = Math.max(1, parseInt(newQty, 10) || 1);
        d.qty = newQty;

        var exList = EXTRAS_DEF[cat] || [];
        for (var i = 0; i < exList.length; i++) {
            var ex = exList[i];
            if (ex.qtyRule === 'capped' && d.extras[ex.id] > newQty) {
                d.extras[ex.id] = newQty;
            }
        }

        if (state.activeMainId) {
            var mainItem = byId(state.cart, state.activeMainId);
            if (mainItem) {
                mainItem.qty = newQty;
                mainItem.params = JSON.parse(JSON.stringify(d));
                clampCappedAddonsForParent(mainItem);
            }
        }

        renderSubpanel();
        renderCart();
        renderTotal();
    }

    function toggleAddon(addonKey, checked) {
        var cat = state.activeTab;
        var d = state.draft[cat];
        if (!d.extras) d.extras = {};
        d.extras[addonKey] = checked ? 1 : 0;

        if (state.activeMainId) {
            var exDef = byId(EXTRAS_DEF[cat] || [], addonKey);
            if (exDef) {
                var existingIdx = -1;
                for (var i = 0; i < state.cart.length; i++) {
                    if (state.cart[i].type === 'addon' && state.cart[i].parentId === state.activeMainId && state.cart[i].addonKey === addonKey) {
                        existingIdx = i; break;
                    }
                }
                if (checked && existingIdx === -1) {
                    state.cart.push({
                        id: uid('a'),
                        name: exDef.name,
                        price: exDef.price,
                        qty: 1,
                        qtyRule: exDef.qtyRule,
                        type: 'addon',
                        parentId: state.activeMainId,
                        addonKey: addonKey
                    });
                } else if (!checked && existingIdx !== -1) {
                    state.cart.splice(existingIdx, 1);
                }
            }
        }
        renderSubpanel();
        renderCart();
        renderTotal();
    }

    function stepAddonInSubpanel(addonKey, delta) {
        var cat = state.activeTab;
        var d = state.draft[cat];
        var exDef = byId(EXTRAS_DEF[cat] || [], addonKey);
        if (!exDef) return;

        var cur = parseInt(d.extras[addonKey], 10) || 0;
        var next = cur + delta;

        if (next <= 0) {
            toggleAddon(addonKey, false);
            return;
        }

        var maxQty = d.qty || 1;
        if (exDef.qtyRule === 'capped' && next > maxQty) {
            showToast('Максимум ' + maxQty + ' (по количеству мебели)', true);
            return;
        }

        d.extras[addonKey] = next;

        if (state.activeMainId) {
            for (var i = 0; i < state.cart.length; i++) {
                var a = state.cart[i];
                if (a.type === 'addon' && a.parentId === state.activeMainId && a.addonKey === addonKey) {
                    a.qty = next;
                    break;
                }
            }
        }
        renderSubpanel();
        renderCart();
        renderTotal();
    }

    function changeCartItemQty(id, delta) {
        var item = byId(state.cart, id);
        if (!item) return;

        var nextQty = item.qty + delta;
        if (nextQty <= 0) {
            removeCartItem(id);
            return;
        }

        if (item.type === 'main') {
            item.qty = nextQty;
            clampCappedAddonsForParent(item);
            if (state.activeMainId === item.id) {
                var d = state.draft[item.category];
                d.qty = nextQty;
                var exList = EXTRAS_DEF[item.category] || [];
                for (var i = 0; i < exList.length; i++) {
                    var ex = exList[i];
                    if (ex.qtyRule === 'capped' && d.extras[ex.id] > nextQty) d.extras[ex.id] = nextQty;
                }
                renderSubpanel();
            }
        } else {
            var parent = byId(state.cart, item.parentId);
            if (parent && item.qtyRule === 'capped' && nextQty > parent.qty) {
                showToast('Максимум ' + parent.qty + ' (по количеству мебели)', true);
                return;
            }
            item.qty = nextQty;
            if (parent && state.activeMainId === parent.id) {
                state.draft[parent.category].extras[item.addonKey] = nextQty;
                renderSubpanel();
            }
        }

        renderCart();
        renderTotal();
        if (document.getElementById('orderModal').classList.contains('show')) renderOrderModal();
    }

    function removeCartItem(id) {
        var item = byId(state.cart, id);
        if (!item) return;

        if (item.type === 'main') {
            state.cart = state.cart.filter(function (el) { return el.id !== id && el.parentId !== id; });
            if (state.activeMainId === id) {
                state.activeMainId = null;
                state.draft[state.activeTab] = createEmptyDraft()[state.activeTab];
                renderSubpanel();
            }
        } else {
            state.cart = state.cart.filter(function (el) { return el.id !== id; });
            if (state.activeMainId && item.parentId === state.activeMainId) {
                var d = state.draft[state.activeTab];
                if (d && d.extras) d.extras[item.addonKey] = 0;
                renderSubpanel();
            }
        }

        renderScenarioBadges();
        renderCart();
        renderTotal();
        if (document.getElementById('orderModal').classList.contains('show')) renderOrderModal();
    }

    function editCartItem(mainId) {
        var mainItem = byId(state.cart, mainId);
        if (!mainItem || mainItem.type !== 'main') return;
        if (mainItem.isQuickSet) {
            showToast('Быстрый набор уже добавлен по готовой цене');
            return;
        }

        var cat = mainItem.category;
        state.activeTab = cat;
        state.activeMainId = mainItem.id;
        state.photoBoxExpanded = false;

        var restored = JSON.parse(JSON.stringify(mainItem.params || createEmptyDraft()[cat]));
        restored.qty = mainItem.qty;
        restored.extras = {};

        for (var i = 0; i < state.cart.length; i++) {
            var a = state.cart[i];
            if (a.type === 'addon' && a.parentId === mainItem.id) {
                restored.extras[a.addonKey] = a.qty;
            }
        }
        state.draft[cat] = restored;

        renderTabs();
        renderSubpanel();
        renderCart();
        renderTotal();
        showToast('Редактирование позиции');
        var tabsEl = document.getElementById('tabs');
        if (tabsEl) tabsEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    /* ============ РЕНДЕР ВКЛАДОК И ПОДПАНЕЛИ ============ */
    function renderTabs() {
        var h = '';
        for (var i = 0; i < TABS.length; i++) {
            var t = TABS[i];
            h += '<button type="button" class="tab' + (state.activeTab === t.id ? ' active' : '') + '" data-tab="' + t.id + '"><span class="ico">' + vIco(t.icon, 'v-lg') + '</span><span>' + t.name + '</span></button>';
        }
        document.getElementById('tabs').innerHTML = h;
    }

    function fabricSelectHTML(cat, current) {
        var selected = byId(FABRICS, current) || FABRICS[0];
        var h = '<div class="sp-row fabric-field"><div class="sp-lbl">' + vIco('c-fabric', 'v-sm') + ' Ткань</div>';
        h += '<details class="fabric-dropdown">';
        h += '<summary class="fabric-dropdown-trigger"><span class="fabric-current">' + esc(selected.name) + '</span><span class="fabric-change">Изменить <span class="fabric-chevron">⌄</span></span></summary>';
        h += '<div class="fabric-dropdown-menu" role="listbox" aria-label="Тип ткани">';
        for (var i = 0; i < FABRICS.length; i++) {
            var f = FABRICS[i];
            var isSelected = current === f.id;
            h += '<button type="button" class="fabric-dropdown-option' + (isSelected ? ' is-selected' : '') + '" data-fabric-option="' + esc(f.id) + '" role="option" aria-selected="' + (isSelected ? 'true' : 'false') + '">'
                + '<span>' + esc(f.name) + '</span>'
                + '<span class="fabric-option-check">' + (isSelected ? '✓' : '') + '</span>'
                + '</button>';
        }
        h += '</div></details>';
        if (current === 'unknown') {
            h += '<div class="fabric-unknown-warn">' + vIco('c-warn', 'v-sm') + ' <span>Не уверены? Прикрепите фото ниже — технолог уточнит ткань до начала работ.</span></div>';
        }
        h += '</div>';
        return h;
    }

    function qtyBlockHTML(cat, d) {
        var q = d.qty || 1;
        var showPresets = (cat === 'stool' || cat === 'pouf' || cat === 'pillow');
        var h = '<div class="sp-row"><label class="sp-lbl">' + vIco('c-hash', 'v-sm') + ' Количество</label><div class="qty-row">';
        h += '<div class="sub-stepper">'
            + '<button type="button" data-draft-qty="-1"' + (q <= 1 ? ' disabled' : '') + ' aria-label="Уменьшить">−</button>'
            + '<span>' + q + '</span>'
            + '<button type="button" data-draft-qty="1" aria-label="Увеличить">+</button>'
            + '</div>';
        if (showPresets) {
            var presets = [2, 4, 6];
            h += '<div class="qty-presets">';
            for (var i = 0; i < presets.length; i++) {
                var p = presets[i];
                h += '<button type="button" class="qty-preset' + (q === p ? ' active' : '') + '" data-draft-preset="' + p + '">' + p + ' шт.</button>';
            }
            h += '</div>';
        }
        h += '</div></div>';
        return h;
    }

    function photoUploadBlockHTML(cat, d) {
        var isUnknownFabric = (cat !== 'mattress' && d.fabric === 'unknown');
        var tab = byId(TABS, cat);
        var categoryName = tab ? tab.name.toLowerCase() : 'мебели';
        var cls = isUnknownFabric ? 'category-photo highlighted' : 'category-photo';
        return '<div class="' + cls + '">'
            + '<div class="category-photo-head"><span>' + vIco('c-camera', 'v-sm') + '</span><div><b>Фото ' + esc(categoryName) + '</b><small>Необязательно · поможет точнее оценить ткань и пятна</small></div></div>'
            + '<div class="file-btns">'
            + '<label class="file-btn">' + vIco('c-camera', 'v-sm') + ' Сделать фото<input type="file" accept="image/*" capture="environment" class="calc-file-input"></label>'
            + '<label class="file-btn">' + vIco('c-gallery', 'v-sm') + ' Из галереи<input type="file" accept="image/*" multiple class="calc-file-input"></label>'
            + '</div>'
            + '<div class="previews" id="calcPreviews"></div>'
            + '</div>';
    }

    function renderSubpanel() {
        var panel = document.getElementById('subpanel');
        var cat = state.activeTab;
        var d = state.draft[cat];
        var h = '';

        if (cat === 'sofa') {
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-sofa', 'v-sm') + ' Тип дивана</label><div class="chips">';
            for (var i = 0; i < SOFA_TYPES.length; i++) {
                var t = SOFA_TYPES[i];
                h += '<button type="button" class="chip' + (d.kind === t.id ? ' active' : '') + '" data-param="sofa-kind" data-val="' + t.id + '">' + t.name + '</button>';
            }
            h += '</div></div>';

            var meters = d.kind
                ? SOFA_METERS.filter(function (m) { return SOFA_PRICES[d.kind] && SOFA_PRICES[d.kind][m.id]; })
                : SOFA_METERS;
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-ruler', 'v-sm') + ' Размер (метраж)</label><div class="chips">';
            for (var m = 0; m < meters.length; m++) {
                var mt = meters[m];
                h += '<button type="button" class="chip' + (d.meter === mt.id ? ' active' : '') + '" data-param="meter" data-val="' + mt.id + '">' + mt.label + '</button>';
            }
            h += '</div></div>';
            h += fabricSelectHTML('sofa', d.fabric);

        } else if (cat === 'chair') {
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-chair', 'v-sm') + ' Тип кресла</label><div class="chips">';
            for (var c = 0; c < CHAIR_KINDS.length; c++) {
                var ck = CHAIR_KINDS[c];
                h += '<button type="button" class="chip' + (d.kind === ck.id ? ' active' : '') + '" data-param="kind" data-val="' + ck.id + '">' + ck.name + '</button>';
            }
            h += '</div></div>';
            h += fabricSelectHTML('chair', d.fabric);

        } else if (cat === 'stool') {
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-stool', 'v-sm') + ' Тип стула</label><div class="chips">';
            for (var s = 0; s < STOOL_KINDS.length; s++) {
                var sk = STOOL_KINDS[s];
                h += '<button type="button" class="chip' + (d.kind === sk.id ? ' active' : '') + '" data-param="kind" data-val="' + sk.id + '">' + sk.name + '</button>';
            }
            h += '</div></div>';
            h += fabricSelectHTML('stool', d.fabric);

        } else if (cat === 'pouf') {
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-pouf', 'v-sm') + ' Размер пуфика</label><div class="chips">';
            for (var pf = 0; pf < POUF_KINDS.length; pf++) {
                var pk = POUF_KINDS[pf];
                h += '<button type="button" class="chip' + (d.kind === pk.id ? ' active' : '') + '" data-param="kind" data-val="' + pk.id + '">' + pk.name + '</button>';
            }
            h += '</div></div>';
            h += fabricSelectHTML('pouf', d.fabric);

        } else if (cat === 'mattress') {
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-mattress', 'v-sm') + ' Размер матраса</label><div class="chips">';
            for (var k = 0; k < MATTRESS_SIZES.length; k++) {
                var ms = MATTRESS_SIZES[k];
                h += '<button type="button" class="chip' + (d.size === ms.id ? ' active' : '') + '" data-param="size" data-val="' + ms.id + '">' + ms.name + '</button>';
            }
            h += '</div></div>';
            var curSides = d.sides ? parseInt(d.sides, 10) : null;
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-flip', 'v-sm') + ' Стороны чистки</label><div class="chips chips-2col">'
                + '<button type="button" class="chip' + (curSides === 1 ? ' active' : '') + '" data-param="sides" data-val="1">1 сторона</button>'
                + '<button type="button" class="chip' + (curSides === 2 ? ' active' : '') + '" data-param="sides" data-val="2">2 стороны</button>'
                + '</div></div>';

        } else if (cat === 'pillow') {
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-pillow', 'v-sm') + ' Размер подушки</label><div class="chips">';
            for (var pl = 0; pl < PILLOW_SIZES.length; pl++) {
                var ps = PILLOW_SIZES[pl];
                h += '<button type="button" class="chip' + (d.kind === ps.id ? ' active' : '') + '" data-param="kind" data-val="' + ps.id + '">' + ps.name + '</button>';
            }
            h += '</div></div>';
            h += fabricSelectHTML('pillow', d.fabric);
        }

        h += qtyBlockHTML(cat, d);

        var exList = EXTRAS_DEF[cat] || [];
        if (exList.length) {
            h += '<div class="sp-row"><label class="sp-lbl">' + vIco('c-sparkle', 'v-sm') + ' Дополнительно</label><div class="extras-list">';
            var mainQty = d.qty || 1;
            for (var e = 0; e < exList.length; e++) {
                var ex = exList[e];
                var exQty = (d.extras && d.extras[ex.id]) ? parseInt(d.extras[ex.id], 10) : 0;
                var isChecked = exQty > 0;
                var showStepper = isChecked && (ex.qtyRule === 'unlimited' || mainQty > 1);
                var atMax = (ex.qtyRule === 'capped' && exQty >= mainQty);

                h += '<div class="extra-item' + (isChecked ? ' is-checked' : '') + '">'
                    + '<label class="extra-label">'
                    + '<input type="checkbox" data-addon="' + ex.id + '"' + (isChecked ? ' checked' : '') + '>'
                    + '<span>' + ex.name + '</span>'
                    + '<span class="ex-price">+' + ex.price + ' BYN/ед.</span>'
                    + '</label>';

                if (showStepper) {
                    h += '<div class="extra-stepper-wrap">';
                    if (ex.qtyRule === 'capped') {
                        h += '<span class="extra-cap-note">из ' + mainQty + '</span>';
                    }
                    h += '<div class="cart-stepper">'
                        + '<button type="button" data-addon-step="-1" data-addon="' + ex.id + '" aria-label="Уменьшить">−</button>'
                        + '<span>' + exQty + '</span>'
                        + '<button type="button" data-addon-step="1" data-addon="' + ex.id + '"' + (atMax ? ' disabled' : '') + ' aria-label="Увеличить">+</button>'
                        + '</div></div>';
                }
                h += '</div>';
            }
            h += '</div></div>';
        }

        if (state.cart.length > 0 && !isDraftComplete(cat, d)) {
            h += '<div class="subpanel-soft-hint">' + vIco('c-info', 'v-sm') + ' <span>' + getValidationMessage(cat, d, false) + '</span></div>';
        }

        h += photoUploadBlockHTML(cat, d);
        h += '<div class="dry-hint-big">'
            + '<div class="dh-title">Сушка мебели входит в стоимость</div>'
            + '<div class="dh-sub">Отдельно платить не нужно — диван сухой от 2 часов.</div>'
            + '</div>';

        panel.innerHTML = h;
        bindCalcFileInputs();
        renderFileList(calcFiles, 'calcPreviews', 'removeCalcFile');
    }

    /* ============ РЕНДЕР КОРЗИНЫ И ИТОГА ============ */
    function renderCart() {
        var cartBox = document.getElementById('cartBox');
        var cartList = document.getElementById('cartList');
        var cartCount = document.getElementById('cartCount');

        var mains = state.cart.filter(function (it) { return it.type === 'main'; });
        cartCount.textContent = mains.length;

        if (state.cart.length === 0) {
            cartList.innerHTML = '';
            cartBox.style.display = 'none';
            return;
        }

        cartBox.style.display = 'block';
        var html = '';

        for (var i = 0; i < mains.length; i++) {
            var m = mains[i];
            var isEditing = (state.activeMainId === m.id);
            var mTotal = m.price * m.qty;
            var mPriceStr = (m.qty > 1)
                ? fmt(m.price) + ' BYN × ' + m.qty + ' = ' + fmt(mTotal) + ' BYN'
                : fmt(mTotal) + ' BYN';

            html += '<div class="cart-group' + (isEditing ? ' is-editing' : '') + '">';
            html += '<div class="cart-item">'
                + '<div class="ci-body">'
                + '<div class="ci-label">' + esc(m.name) + '</div>'
                + (m.formula ? '<div class="ci-formula">' + esc(m.formula) + '</div>' : '')
                + '<div class="ci-price-line">' + mPriceStr + '</div>'
                + '</div>'
                + '<div class="ci-controls">'
                + '<div class="cart-stepper">'
                + '<button type="button" data-action="dec" data-id="' + m.id + '" aria-label="Уменьшить">−</button>'
                + '<span>' + m.qty + '</span>'
                + '<button type="button" data-action="inc" data-id="' + m.id + '" aria-label="Увеличить">+</button>'
                + '</div>'
                + (m.isQuickSet ? '' : '<button type="button" class="ci-btn edit" data-action="edit" data-id="' + m.id + '" title="Редактировать" aria-label="Редактировать">✎</button>')
                + '<button type="button" class="ci-btn remove" data-action="remove" data-id="' + m.id + '" title="Удалить" aria-label="Удалить">✕</button>'
                + '</div>'
                + '</div>';

            var addons = state.cart.filter(function (a) { return a.type === 'addon' && a.parentId === m.id; });
            for (var j = 0; j < addons.length; j++) {
                var a = addons[j];
                var aTotal = a.price * a.qty;
                var showAddonStepper = (a.qtyRule === 'unlimited' || m.qty > 1);
                var atMax = (a.qtyRule === 'capped' && a.qty >= m.qty);
                var aPriceStr = (a.qty > 1)
                    ? fmt(a.price) + ' BYN × ' + a.qty + ' = ' + fmt(aTotal) + ' BYN'
                    : fmt(aTotal) + ' BYN';

                html += '<div class="cart-item is-addon">'
                    + '<div class="ci-body">'
                    + '<div class="ci-label">↳ ' + esc(a.name) + (a.qtyRule === 'capped' && m.qty > 1 ? ' (' + a.qty + ' из ' + m.qty + ')' : '') + '</div>'
                    + '<div class="ci-price-line">' + aPriceStr + '</div>'
                    + '</div>'
                    + '<div class="ci-controls">';

                if (showAddonStepper) {
                    html += '<div class="cart-stepper">'
                        + '<button type="button" data-action="dec" data-id="' + a.id + '" aria-label="Уменьшить">−</button>'
                        + '<span>' + a.qty + '</span>'
                        + '<button type="button" data-action="inc" data-id="' + a.id + '"' + (atMax ? ' disabled' : '') + ' aria-label="Увеличить">+</button>'
                        + '</div>';
                }

                html += '<button type="button" class="ci-btn remove" data-action="remove" data-id="' + a.id + '" title="Удалить" aria-label="Удалить">✕</button>'
                    + '</div>'
                    + '</div>';
            }
            html += '</div>';
        }

        cartList.innerHTML = html;
    }

    function renderTotal() {
        var subtotal = getCartSubtotal();
        var priceEl = document.getElementById('totalPrice');
        var hintEl = document.getElementById('calcValidationHint');
        var minNote = document.getElementById('minNote');
        var ctaBtn = document.getElementById('ctaBtn');
        var mainsCount = state.cart.filter(function (it) { return it.type === 'main'; }).length;

        if (subtotal <= 0) {
            var valMsg = getValidationMessage(state.activeTab, state.draft[state.activeTab], true);
            if (valMsg) {
                hintEl.innerHTML = vIco('c-info', 'v-sm') + ' <span>' + esc(valMsg) + '</span>';
                hintEl.style.display = 'flex';
            } else {
                hintEl.style.display = 'none';
            }
            priceEl.textContent = '0 BYN';
            minNote.style.display = 'none';
            ctaBtn.classList.add('is-disabled');
            ctaBtn.innerHTML = vIco('c-lock', 'v-sm') + ' Оформить заявку';
            updateStickyCalcBar(0, 0);
            return;
        }

        hintEl.style.display = 'none';
        ctaBtn.classList.remove('is-disabled');

        var finalTotal = subtotal < MINIMUM_ORDER ? MINIMUM_ORDER : subtotal;

        if (subtotal < MINIMUM_ORDER) {
            var diff = Math.round((MINIMUM_ORDER - subtotal) * 100) / 100;
            priceEl.textContent = fmt(MINIMUM_ORDER) + ' BYN';
            minNote.innerHTML = '<b>' + vIco('c-warn', 'v-sm') + ' Внимание: минимальный заказ ' + fmt(MINIMUM_ORDER) + ' BYN. Итого к оплате: ' + fmt(MINIMUM_ORDER) + ' BYN.</b><br>Сейчас сумма позиций <b>' + fmt(subtotal) + ' BYN</b> — добавьте ещё на <b>' + fmt(diff) + ' BYN</b>, они войдут в эту же сумму.';
            minNote.style.display = 'block';
            ctaBtn.innerHTML = vIco('c-lock', 'v-sm') + ' Оформить заявку за ' + fmt(MINIMUM_ORDER) + ' BYN';
        } else {
            priceEl.textContent = fmt(subtotal) + ' BYN';
            minNote.style.display = 'none';
            ctaBtn.innerHTML = vIco('c-lock', 'v-sm') + ' Оформить заявку за ' + fmt(subtotal) + ' BYN';
        }

        updateStickyCalcBar(finalTotal, mainsCount);
    }

    function updateStickyCalcBar(finalTotal, mainsCount) {
        var bar = document.getElementById('stickyCalcBar');
        var info = document.getElementById('stickyCalcInfo');
        if (!bar || !info) return;

        var shouldShow = (mainsCount > 0 && finalTotal > 0 && state.mode === 'calc' && !state.isTotalVisible);
        if (shouldShow) {
            info.innerHTML = 'В расчёте: ' + fmt(finalTotal) + ' BYN <small>' + mainsCount + ' поз. · сушка включена</small>';
            bar.classList.add('visible');
            document.body.classList.add('has-sticky-calc');
        } else {
            bar.classList.remove('visible');
            document.body.classList.remove('has-sticky-calc');
        }
    }

    function renderScenarioBadges() {
        var cards = document.querySelectorAll('.hs-card[data-scenario]');
        for (var i = 0; i < cards.length; i++) {
            var key = cards[i].getAttribute('data-scenario');
            var exists = state.cart.some(function (it) { return it.scenarioKey === key; });
            cards[i].classList.toggle('active', exists);
        }
    }

    /* ============ МОДАЛЬНОЕ ОКНО ОФОРМЛЕНИЯ ЗАЯВКИ И БЛОК ФОТО ============ */
    function renderOrderModalPhotoBox() {
        var box = document.getElementById('orderModalPhotoBox');
        if (!box) return;

        if (calcFiles.length === 0) {
            box.className = 'modal-photo-box';
            box.innerHTML = '<div class="mpb-head">' + vIco('c-camera', 'v-sm') + ' Фото мебели (по желанию)</div>'
                + '<div class="mpb-sub">Поможет технологу заранее определить ткань и подтвердить расчёт ещё до выезда.</div>'
                + '<div class="file-btns">'
                + '<label class="file-btn">' + vIco('c-camera', 'v-sm') + ' Сделать фото<input type="file" accept="image/*" capture="environment" class="modal-calc-file-input"></label>'
                + '<label class="file-btn">' + vIco('c-gallery', 'v-sm') + ' Из галереи<input type="file" accept="image/*" multiple class="modal-calc-file-input"></label>'
                + '</div>';
        } else {
            box.className = 'modal-photo-box has-files';
            box.innerHTML = '<div class="mpb-head">' + vIco('c-check', 'v-sm') + ' Прикреплено фото: ' + calcFiles.length + ' шт.</div>'
                + '<div class="previews" id="orderModalPreviews"></div>'
                + '<div class="file-btns">'
                + '<label class="file-btn">' + vIco('c-camera', 'v-sm') + ' Добавить фото<input type="file" accept="image/*" capture="environment" class="modal-calc-file-input"></label>'
                + '<label class="file-btn">' + vIco('c-gallery', 'v-sm') + ' Из галереи<input type="file" accept="image/*" multiple class="modal-calc-file-input"></label>'
                + '</div>';
            renderFileList(calcFiles, 'orderModalPreviews', 'removeCalcFile');
        }

        var inputs = box.querySelectorAll('.modal-calc-file-input');
        for (var i = 0; i < inputs.length; i++) {
            inputs[i].addEventListener('change', function (e) {
                addUploadFiles(calcFiles, e.target.files, function () {
                    renderOrderModalPhotoBox();
                    renderFileList(calcFiles, 'calcPreviews', 'removeCalcFile');
                });
                renderOrderModalPhotoBox();
                renderFileList(calcFiles, 'calcPreviews', 'removeCalcFile');
                e.target.value = '';
            });
        }
    }

    function renderOrderModal() {
        var subtotal = getCartSubtotal();
        var summaryEl = document.getElementById('orderSummary');
        var priceEl = document.getElementById('orderPrice');
        var minEl = document.getElementById('orderMinApplied');

        if (subtotal <= 0) {
            closeOrderModal();
            showToast('Корзина пуста — выберите позицию для расчёта', true);
            return;
        }

        var isMinApplied = (subtotal < MINIMUM_ORDER);
        var finalTotal = isMinApplied ? MINIMUM_ORDER : subtotal;
        priceEl.textContent = fmt(finalTotal) + ' BYN';
        minEl.textContent = 'Внимание: минимальный заказ ' + fmt(MINIMUM_ORDER) + ' BYN. Итого к оплате: ' + fmt(MINIMUM_ORDER) + ' BYN';
        minEl.style.display = isMinApplied ? 'block' : 'none';

        var mains = state.cart.filter(function (it) { return it.type === 'main'; });
        var html = '';

        for (var i = 0; i < mains.length; i++) {
            var m = mains[i];
            var mTotal = m.price * m.qty;
            var mPriceStr = (m.qty > 1) ? fmt(m.price) + ' × ' + m.qty + ' = ' + fmt(mTotal) + ' BYN' : fmt(mTotal) + ' BYN';

            html += '<div class="os-group">';
            html += '<div class="os-row">'
                + '<span class="os-label">' + esc(m.name) + '</span>'
                + '<div class="os-right">'
                + '<span class="os-price">' + mPriceStr + '</span>'
                + '<button type="button" class="os-del-btn" data-action="modal-remove" data-id="' + m.id + '" title="Удалить">✕</button>'
                + '</div>'
                + '</div>';

            var addons = state.cart.filter(function (a) { return a.type === 'addon' && a.parentId === m.id; });
            for (var j = 0; j < addons.length; j++) {
                var a = addons[j];
                var aTotal = a.price * a.qty;
                var aPriceStr = (a.qty > 1) ? fmt(a.price) + ' × ' + a.qty + ' = ' + fmt(aTotal) + ' BYN' : fmt(aTotal) + ' BYN';

                html += '<div class="os-row is-addon">'
                    + '<span class="os-label">↳ ' + esc(a.name) + '</span>'
                    + '<div class="os-right">'
                    + '<span class="os-price">' + aPriceStr + '</span>'
                    + '<button type="button" class="os-del-btn" data-action="modal-remove" data-id="' + a.id + '" title="Удалить">✕</button>'
                    + '</div>'
                    + '</div>';
            }
            html += '</div>';
        }

        summaryEl.innerHTML = html;
        renderOrderModalPhotoBox();
    }

    window.closeOrderModal = function () {
        document.getElementById('orderModal').classList.remove('show');
    };

    /* ============ ДЕЛЕГИРОВАНИЕ СОБЫТИЙ КАЛЬКУЛЯТОРА ============ */
    function initCalculatorEvents() {
        document.getElementById('tabs').addEventListener('click', function (e) {
            var tabBtn = e.target.closest('.tab[data-tab]');
            if (!tabBtn) return;
            var nextTab = tabBtn.getAttribute('data-tab');
            state.activeTab = nextTab;
            state.activeMainId = null;
            state.photoBoxExpanded = false;
            state.draft[nextTab] = createEmptyDraft()[nextTab];
            renderTabs();
            renderSubpanel();
            renderCart();
            renderTotal();
        });

        document.getElementById('subpanel').addEventListener('click', function (e) {
            var togglePhoto = e.target.closest('[data-toggle-photo]');
            if (togglePhoto) {
                state.photoBoxExpanded = togglePhoto.getAttribute('data-toggle-photo') === '1';
                renderSubpanel();
                return;
            }

            var fabricOption = e.target.closest('[data-fabric-option]');
            if (fabricOption) {
                var fabricDraft = state.draft[state.activeTab];
                fabricDraft.fabric = fabricOption.getAttribute('data-fabric-option');
                var fabricAddedName = syncDraftToCart();
                renderSubpanel();
                renderCart();
                renderTotal();
                if (fabricAddedName) triggerCartFeedback(fabricAddedName);
                return;
            }

            var qtyStep = e.target.closest('[data-draft-qty]');
            if (qtyStep) {
                var delta = parseInt(qtyStep.getAttribute('data-draft-qty'), 10);
                setDraftQty((state.draft[state.activeTab].qty || 1) + delta);
                return;
            }
            var qtyPreset = e.target.closest('[data-draft-preset]');
            if (qtyPreset) {
                setDraftQty(parseInt(qtyPreset.getAttribute('data-draft-preset'), 10));
                return;
            }

            var addonStep = e.target.closest('[data-addon-step][data-addon]');
            if (addonStep) {
                stepAddonInSubpanel(
                    addonStep.getAttribute('data-addon'),
                    parseInt(addonStep.getAttribute('data-addon-step'), 10)
                );
                return;
            }

            var chip = e.target.closest('[data-param]');
            if (!chip) return;
            var param = chip.getAttribute('data-param');
            var val = chip.getAttribute('data-val');
            var cat = state.activeTab;
            var d = state.draft[cat];

            if (param === 'sofa-kind') {
                d.kind = val;
                if (d.meter && (!SOFA_PRICES[val] || !SOFA_PRICES[val][d.meter])) {
                    var validMeter = SOFA_METERS.find(function (m) { return SOFA_PRICES[val][m.id]; });
                    d.meter = validMeter ? validMeter.id : null;
                    if (validMeter) showToast('Размер обновлён на ближайший: ' + validMeter.label);
                }
            } else if (param === 'sides') {
                d.sides = parseInt(val, 10);
            } else {
                d[param] = val;
                if (param === 'fabric' && val !== 'unknown') state.photoBoxExpanded = false;
            }

            var addedName = syncDraftToCart();
            renderSubpanel();
            renderCart();
            renderTotal();
            if (addedName) triggerCartFeedback(addedName);
        });

        document.getElementById('subpanel').addEventListener('change', function (e) {
            var cb = e.target.closest('input[data-addon]');
            if (!cb) return;
            toggleAddon(cb.getAttribute('data-addon'), cb.checked);
        });

        document.getElementById('cartList').addEventListener('click', function (e) {
            var btn = e.target.closest('[data-action][data-id]');
            if (!btn) return;
            var action = btn.getAttribute('data-action');
            var id = btn.getAttribute('data-id');
            if (action === 'inc') changeCartItemQty(id, 1);
            if (action === 'dec') changeCartItemQty(id, -1);
            if (action === 'remove') removeCartItem(id);
            if (action === 'edit') editCartItem(id);
        });

        document.getElementById('addMoreBtn').addEventListener('click', function () {
            state.activeMainId = null;
            state.photoBoxExpanded = false;
            state.draft[state.activeTab] = createEmptyDraft()[state.activeTab];
            renderSubpanel();
            renderCart();
            renderTotal();
            showToast('Выберите следующую мебель выше');
            var tabsEl = document.getElementById('tabs');
            if (tabsEl) tabsEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
        });

        document.getElementById('clearCartBtn').addEventListener('click', function () {
            if (!confirm('Очистить весь расчёт?')) return;
            resetCalculator();
            showToast('Расчёт очищен');
        });

        document.getElementById('ctaBtn').addEventListener('click', function () {
            if (getCartSubtotal() <= 0) {
                showToast('Пожалуйста, выберите хотя бы одну позицию для расчета', true);
                var calcEl = document.getElementById('calculator');
                if (calcEl) calcEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
                return;
            }
            renderOrderModal();
            document.getElementById('orderModal').classList.add('show');
        });

        document.getElementById('stickyCalcBtn').addEventListener('click', function () {
            var totalEl = document.getElementById('totalBox');
            if (totalEl) totalEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
        });

        document.getElementById('orderSummary').addEventListener('click', function (e) {
            var btn = e.target.closest('[data-action="modal-remove"][data-id]');
            if (!btn) return;
            removeCartItem(btn.getAttribute('data-id'));
        });

        var scenarioCards = document.querySelectorAll('.hs-card[data-scenario]');
        for (var sc = 0; sc < scenarioCards.length; sc++) {
            scenarioCards[sc].addEventListener('click', function () {
                applyHeroScenario(this.getAttribute('data-scenario'));
            });
        }

        if ('IntersectionObserver' in window) {
            var observer = new IntersectionObserver(function (entries) {
                state.isTotalVisible = entries[0].isIntersecting;
                renderTotal();
            }, { threshold: 0.1 });
            var totalBoxEl = document.getElementById('totalBox');
            if (totalBoxEl) observer.observe(totalBoxEl);
        }
    }

    /* ============ УМНЫЕ БЫСТРЫЕ СЦЕНАРИИ ============ */
    function applyHeroScenario(key) {
        switchMode('calc');

        var alreadyAdded = state.cart.some(function (it) { return it.scenarioKey === key; });
        if (alreadyAdded) {
            showToast('Уже в расчёте — количество можно изменить в корзине');
            var cartBoxEl = document.getElementById('cartBox');
            if (cartBoxEl) {
                cartBoxEl.scrollIntoView({ behavior: 'smooth', block: 'center' });
                triggerCartFeedback(null);
            }
            return;
        }

        var quickSet = byId(QUICK_SETS, key);
        if (!quickSet) return;
        state.cart.push({
            id: uid('q'),
            scenarioKey: key,
            name: quickSet.name,
            formula: quickSet.subtitle || '',
            price: Number(quickSet.price),
            qty: 1,
            type: 'main',
            parentId: null,
            category: null,
            params: {},
            isQuickSet: true
        });
        state.activeMainId = null;
        renderScenarioBadges();
        renderTabs();
        renderSubpanel();
        renderCart();
        renderTotal();
        triggerCartFeedback(null);
        showToast('✅ Добавлено в расчёт ниже');

        var calcEl = document.getElementById('calculator');
        if (calcEl) calcEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }

    function resetCalculator() {
        state.cart = [];
        state.activeMainId = null;
        state.photoBoxExpanded = false;
        state.activeTab = 'sofa';
        state.draft = createEmptyDraft();
        renderScenarioBadges();
        renderTabs();
        renderSubpanel();
        renderCart();
        renderTotal();
    }

    /* ============ ФАЙЛЫ И ПРЕВЬЮ ============ */
    var photoPreparationQueue = [];
    var activePhotoPreparations = 0;

    function runPhotoPreparationQueue() {
        while (activePhotoPreparations < 2 && photoPreparationQueue.length > 0) {
            (function (task) {
                activePhotoPreparations += 1;
                compressPhoto(task.file).then(task.resolve, task.reject).then(function () {
                    activePhotoPreparations -= 1;
                    runPhotoPreparationQueue();
                });
            })(photoPreparationQueue.shift());
        }
    }

    function schedulePhotoPreparation(file) {
        return new Promise(function (resolve, reject) {
            photoPreparationQueue.push({ file: file, resolve: resolve, reject: reject });
            runPhotoPreparationQueue();
        });
    }

    function bindCalcFileInputs() {
        var fileInputs = document.querySelectorAll('#subpanel .calc-file-input');
        for (var f = 0; f < fileInputs.length; f++) {
            fileInputs[f].addEventListener('change', function (e) {
                addUploadFiles(calcFiles, e.target.files, function () {
                    renderFileList(calcFiles, 'calcPreviews', 'removeCalcFile');
                });
                renderFileList(calcFiles, 'calcPreviews', 'removeCalcFile');
                e.target.value = '';
            });
        }
    }

    function addUploadFiles(arr, files, onPrepared) {
        var availableSlots = Math.max(0, MAX_ORDER_PHOTOS - arr.length);
        var filesToAdd = Math.min(files.length, availableSlots);

        if (files.length > availableSlots) {
            showToast('К одной заявке можно прикрепить не более ' + MAX_ORDER_PHOTOS + ' фотографий', true);
        }

        for (var i = 0; i < filesToAdd; i++) {
            (function (file) {
                var item = {
                    file: file,
                    url: URL.createObjectURL(file),
                    preparedFile: null,
                    preparationError: false
                };
                item.preparation = schedulePhotoPreparation(file).then(function (preparedFile) {
                    item.preparedFile = preparedFile;
                    if (onPrepared) onPrepared();
                    return preparedFile;
                }, function (error) {
                    item.preparationError = true;
                    if (onPrepared) onPrepared();
                    throw error;
                });
                // Ошибка отображается сразу и повторно обрабатывается при отправке.
                item.preparation.catch(function () { });
                arr.push(item);
            })(files[i]);
        }
    }

    function renderFileList(arr, wrapId, removeFnName) {
        var wrap = document.getElementById(wrapId);
        if (!wrap) return;
        var h = '';
        for (var i = 0; i < arr.length; i++) {
            var status = '';
            if (arr[i].preparationError) status = '<span class="preview-status preview-status-error">Ошибка фото</span>';
            else if (!arr[i].preparedFile) status = '<span class="preview-status">Подготовка…</span>';
            h += '<div class="preview-item"><img src="' + arr[i].url + '" alt="">' + status + '<button type="button" class="p-remove" onclick="' + removeFnName + '(' + i + ')">✕</button></div>';
        }
        wrap.innerHTML = h;
    }
    function clearFileList(arr, wrapId, removeFnName) {
        for (var i = 0; i < arr.length; i++) if (arr[i] && arr[i].url) URL.revokeObjectURL(arr[i].url);
        arr.length = 0;
        renderFileList(arr, wrapId, removeFnName);
    }

    window.removeCalcFile = function (i) {
        if (calcFiles[i]) URL.revokeObjectURL(calcFiles[i].url);
        calcFiles.splice(i, 1);
        renderFileList(calcFiles, 'calcPreviews', 'removeCalcFile');
        if (document.getElementById('orderModal').classList.contains('show')) renderOrderModalPhotoBox();
    };
    window.removePhotoFile = function (i) { if (photoFiles[i]) URL.revokeObjectURL(photoFiles[i].url); photoFiles.splice(i, 1); renderFileList(photoFiles, 'previews', 'removePhotoFile'); };
    window.removePfFile = function (i) { if (pfFiles[i]) URL.revokeObjectURL(pfFiles[i].url); pfFiles.splice(i, 1); renderFileList(pfFiles, 'pfPreviews', 'removePfFile'); };
    window.removeFinalFile = function (i) { if (finalFiles[i]) URL.revokeObjectURL(finalFiles[i].url); finalFiles.splice(i, 1); renderFileList(finalFiles, 'finalPreviews', 'removeFinalFile'); };
    window.removeQoFile = function (i) { if (qoFiles[i]) URL.revokeObjectURL(qoFiles[i].url); qoFiles.splice(i, 1); renderFileList(qoFiles, 'qoPreviews', 'removeQoFile'); };

    /* ============ ОТПРАВКА ЗАЯВОК ============ */
    var orderRequestInFlight = false;

    function createIdempotencyKey() {
        if (window.crypto && typeof window.crypto.randomUUID === 'function') {
            return window.crypto.randomUUID();
        }
        return Date.now().toString(36) + '-' + Math.random().toString(36).slice(2)
            + '-' + Math.random().toString(36).slice(2);
    }

    function setOrderSubmitting(isSubmitting) {
        orderRequestInFlight = isSubmitting;
        var buttons = document.querySelectorAll('[data-order-submit]');
        for (var i = 0; i < buttons.length; i++) {
            buttons[i].disabled = isSubmitting;
            buttons[i].setAttribute('aria-busy', isSubmitting ? 'true' : 'false');
        }
    }

    function loadImageForCompression(file) {
        return new Promise(function (resolve, reject) {
            var image = new Image();
            var url = URL.createObjectURL(file);
            image.onload = function () {
                URL.revokeObjectURL(url);
                resolve(image);
            };
            image.onerror = function () {
                URL.revokeObjectURL(url);
                reject(new Error('Image decode failed'));
            };
            image.src = url;
        });
    }

    function compressPhoto(file) {
        if (!file || !/^image\//i.test(file.type)) return Promise.resolve(file);

        return loadImageForCompression(file).then(function (image) {
            var maxSide = 1920;
            var scale = Math.min(1, maxSide / Math.max(image.naturalWidth, image.naturalHeight));
            if (scale === 1 && file.type.toLowerCase() === 'image/webp' && file.size <= 2 * 1024 * 1024) {
                return file;
            }
            var canvas = document.createElement('canvas');
            canvas.width = Math.max(1, Math.round(image.naturalWidth * scale));
            canvas.height = Math.max(1, Math.round(image.naturalHeight * scale));
            var context = canvas.getContext('2d', { alpha: false });
            context.fillStyle = '#fff';
            context.fillRect(0, 0, canvas.width, canvas.height);
            context.drawImage(image, 0, 0, canvas.width, canvas.height);

            return new Promise(function (resolve, reject) {
                canvas.toBlob(function (blob) {
                    if (!blob) {
                        var error = new Error('Photo preparation failed');
                        error.photoPreparationFailed = true;
                        reject(error);
                        return;
                    }
                    var baseName = file.name.replace(/\.[^.]+$/, '') || 'photo';
                    resolve(new File([blob], baseName + '.webp', {
                        type: 'image/webp',
                        lastModified: file.lastModified || Date.now()
                    }));
                }, 'image/webp', 0.62);
            });
        }, function () {
            var error = new Error('Photo preparation failed');
            error.photoPreparationFailed = true;
            throw error;
        });
    }

    function sendOrderRequest(payload, fileArr, onDone) {
        if (orderRequestInFlight) {
            showToast('Заявка уже отправляется. Пожалуйста, подождите.');
            return Promise.resolve(null);
        }

        setOrderSubmitting(true);
        var files = (fileArr || []).filter(function (item) { return item && item.file; });
        return Promise.all(files.map(function (item) {
            return item.preparation || compressPhoto(item.file);
        })).then(function (preparedFiles) {
            var formData = new FormData();
            formData.append('payload', JSON.stringify(payload));
            preparedFiles.forEach(function (file) {
                formData.append('files', file, file.name);
            });
            return fetch(ORDERS_ENDPOINT, {
                method: 'POST',
                headers: {
                    'Accept': 'application/json',
                    'Idempotency-Key': createIdempotencyKey()
                },
                body: formData,
                credentials: 'same-origin'
            });
        }).then(function (response) {
            if (!response.ok) throw new Error('Order request failed with status ' + response.status);
            return response.json();
        }).then(function (order) {
            trackMetrikaGoal('generate_lead', payload);
            if (onDone) onDone(order);
            return order;
        }, function (error) {
            if (error && error.photoPreparationFailed) {
                showToast('Не удалось подготовить одно из фото. Удалите его или выберите другое.', true);
            } else {
                showToast('Не удалось отправить заявку. Попробуйте ещё раз или свяжитесь с нами по телефону.', true);
            }
            return null;
        }).finally(function () {
            setOrderSubmitting(false);
        });
    }

    /* ============ РЕЖИМЫ КАЛЬКУЛЯТОР / ФОТО ============ */
    window.switchMode = function (mode) {
        state.mode = mode;
        var btns = document.querySelectorAll('.mode-btn');
        for (var i = 0; i < btns.length; i++) btns[i].classList.toggle('active', btns[i].getAttribute('data-mode') === mode);
        document.getElementById('calcView').style.display = (mode === 'calc') ? 'block' : 'none';
        document.getElementById('photoView').classList.toggle('active', mode === 'photo');
        renderTotal();
        if (mode === 'photo') {
            window.requestAnimationFrame(function () {
                var photoForm = document.getElementById('photoView');
                if (photoForm) photoForm.scrollIntoView({ behavior: 'smooth', block: 'start' });
            });
        }
    };
    window.openTopPhotoForm = function () {
        switchMode('photo');
    };
    var modeBtns = document.querySelectorAll('.mode-btn');
    for (var mb = 0; mb < modeBtns.length; mb++) {
        modeBtns[mb].addEventListener('click', function () { switchMode(this.getAttribute('data-mode')); });
    }

    /* ============ ТОСТ ============ */
    var toastTimer = null;
    window.showToast = function (msg, isError) {
        var t = document.getElementById('toast');
        t.textContent = msg;
        t.classList.toggle('error', !!isError);
        t.classList.add('show');
        if (toastTimer) clearTimeout(toastTimer);
        toastTimer = setTimeout(function () { t.classList.remove('show'); }, 3300);
    };

    /* ============ ОТПРАВКА ЗАЯВКИ ИЗ МОДАЛКИ КАЛЬКУЛЯТОРА ============ */
    window.submitOrderForm = function () {
        var phone = document.getElementById('orderPhone').value.trim();
        var consent = document.getElementById('orderConsent').checked;

        if (getCartSubtotal() <= 0) { showToast('Пожалуйста, выберите хотя бы одну позицию для расчета', true); return; }
        if (phone.replace(/\D/g, '').length < 12) { showToast('Введите полный номер телефона', true); return; }
        if (!consent) {
            showToast('Поставьте согласие на обработку данных', true);
            document.getElementById('orderConsent').closest('.consent-line').classList.add('error');
            return;
        }

        var chEl = document.querySelector('input[name="orderChannel"]:checked');
        var channel = chEl ? chEl.value : 'viber';
        var comment = document.getElementById('orderComment').value.trim();

        var mains = state.cart.filter(function (it) { return it.type === 'main'; });
        var lines = [];
        for (var i = 0; i < mains.length; i++) {
            var m = mains[i];
            lines.push('• ' + m.name + (m.qty > 1 ? ' × ' + m.qty : '') + ' — ' + fmt(m.price * m.qty) + ' BYN');
            var addons = state.cart.filter(function (a) { return a.type === 'addon' && a.parentId === m.id; });
            for (var j = 0; j < addons.length; j++) {
                var a = addons[j];
                lines.push('  ↳ ' + a.name + (a.qty > 1 ? ' × ' + a.qty : '') + ' — ' + fmt(a.price * a.qty) + ' BYN');
            }
        }

        var subtotal = getCartSubtotal();
        var isMinApplied = (subtotal < MINIMUM_ORDER);
        var finalTotal = isMinApplied ? MINIMUM_ORDER : subtotal;

        var msg = '🔒 Заявка на химчистку\n' + lines.join('\n')
            + '\nИтого: ' + fmt(finalTotal) + ' BYN' + (isMinApplied ? ' (минимальный заказ ' + fmt(MINIMUM_ORDER) + ' BYN)' : '')
            + '\nТелефон: ' + phone;
        if (calcFiles.length > 0) msg += '\nПрикреплено фото: ' + calcFiles.length + ' шт.';
        if (comment) msg += '\nКомментарий: ' + comment;

        sendOrderRequest({
            source: 'calculator',
            reply_channel: channel,
            phone: phone,
            comment: comment || null,
            summary: msg,
            total: finalTotal,
            currency: 'BYN',
            items: state.cart,
            consent: true
        }, calcFiles, function () {
            closeOrderModal();
            showToast('✅ Спасибо за заказ! Цена зафиксирована, свяжемся в течение 15 минут.');

            resetCalculator();
            clearFileList(calcFiles, 'calcPreviews', 'removeCalcFile');
            document.getElementById('orderPhone').value = '';
            document.getElementById('orderComment').value = '';
            document.getElementById('orderConsent').checked = false;
        });
    };

    /* ============ ПРОЧИЕ ФОРМЫ ФОТО ============ */
    window.submitPhotoForm = function () {
        var phone = document.getElementById('pvPhone').value.trim();
        var consent = document.getElementById('pvConsent').checked;

        if (photoFiles.length === 0) { showToast('Прикрепите хотя бы одно фото', true); return; }
        if (phone.replace(/\D/g, '').length < 12) { showToast('Введите полный номер телефона', true); return; }
        if (!consent) {
            showToast('Поставьте согласие на обработку данных', true);
            document.getElementById('pvConsent').closest('.consent-line').classList.add('error');
            return;
        }

        var chEl = document.querySelector('input[name="pvChannel"]:checked');
        var channel = chEl ? chEl.value : 'viber';
        var comment = document.getElementById('pvComment').value.trim();

        var msg = '📷 Запрос расчёта по фото\nТелефон: ' + phone + '\nФото: ' + photoFiles.length + ' шт.';
        if (comment) msg += '\nКомментарий: ' + comment;

        sendOrderRequest({
            source: 'photo_calculation',
            reply_channel: channel,
            phone: phone,
            comment: comment || null,
            summary: msg,
            consent: true
        }, photoFiles, function () {
            showToast('✅ Спасибо за заказ! Технолог ответит в течение 15 минут.');
            clearFileList(photoFiles, 'previews', 'removePhotoFile');
            document.getElementById('pvPhone').value = '';
            document.getElementById('pvComment').value = '';
            document.getElementById('pvConsent').checked = false;
        });
    };

    (function initPhotoUpload() {
        var zone = document.getElementById('uploadZone');
        var input = document.getElementById('fileInput');
        if (!zone || !input) return;
        zone.addEventListener('click', function () { input.click(); });
        input.addEventListener('change', function (e) {
            addUploadFiles(photoFiles, e.target.files, function () {
                renderFileList(photoFiles, 'previews', 'removePhotoFile');
            });
            renderFileList(photoFiles, 'previews', 'removePhotoFile');
            e.target.value = '';
        });
    })();

    window.submitPhoneBlock = function (channel) {
        var phone = document.getElementById('pfPhone').value.trim();
        var c = document.getElementById('phoneConsent');
        if (phone.replace(/\D/g, '').length < 12) { showToast('Введите полный номер телефона', true); return; }
        if (!c.checked) {
            showToast('Необходимо согласие на обработку данных', true);
            c.closest('.consent-line').classList.add('error');
            return;
        }
        var msg = '📷 Запрос оценки по фото\nТелефон: ' + phone;
        if (pfFiles.length > 0) msg += '\nФото: ' + pfFiles.length + ' шт.';

        sendOrderRequest({
            source: 'phone_photo_estimate',
            reply_channel: channel,
            phone: phone,
            summary: msg,
            consent: true
        }, pfFiles, function () {
            showToast('✅ Спасибо за заказ! Технолог ответит за 5–15 минут.');
            clearFileList(pfFiles, 'pfPreviews', 'removePfFile');
            document.getElementById('pfPhone').value = '';
            c.checked = false;
        });
    };

    window.submitFinalForm = function () {
        var name = document.getElementById('finalName').value.trim();
        var phone = document.getElementById('finalPhone').value.trim();
        var consent = document.getElementById('finalConsent');

        if (!name) { showToast('Введите ваше имя', true); return; }
        if (phone.replace(/\D/g, '').length < 12) { showToast('Введите полный номер телефона', true); return; }
        if (!consent.checked) {
            showToast('Поставьте согласие на обработку данных', true);
            consent.closest('.consent-line').classList.add('error');
            return;
        }
        var chEl = document.querySelector('input[name="finalMsg"]:checked');
        var channel = chEl ? chEl.value : 'viber';

        var msg = '📷 Расчёт стоимости по фото\nИмя: ' + name + '\nТелефон: ' + phone;
        if (finalFiles.length > 0) msg += '\nФото: ' + finalFiles.length + ' шт.';

        sendOrderRequest({
            source: 'final_photo_form',
            reply_channel: channel,
            name: name,
            phone: phone,
            summary: msg,
            consent: true
        }, finalFiles, function () {
            showToast('✅ Спасибо за заказ! Технолог ответит в течение 15 минут.');
            clearFileList(finalFiles, 'finalPreviews', 'removeFinalFile');
            document.getElementById('finalForm').reset();
        });
    };

    window.scrollReviews = function (dir) {
        var el = document.getElementById('reviewsScroll');
        if (el) el.scrollBy({ left: dir * 320, behavior: 'smooth' });
    };
    window.openQuickOrderFromPrice = function () { document.getElementById('quickOrderModal').classList.add('show'); };
    window.closeQuickOrder = function () { document.getElementById('quickOrderModal').classList.remove('show'); };
    window.openPrivacyModal = function () { document.getElementById('privacyModal').classList.add('show'); };
    window.closePrivacyModal = function () { document.getElementById('privacyModal').classList.remove('show'); };

    window.submitQuickOrder = function (channel) {
        var name = document.getElementById('qoName').value.trim();
        var phone = document.getElementById('qoPhone').value.trim();
        var consent = document.getElementById('qoConsent').checked;
        if (phone.replace(/\D/g, '').length < 12) { showToast('Введите полный номер телефона', true); return; }
        if (!consent) {
            showToast('Поставьте согласие на обработку данных', true);
            document.getElementById('qoConsent').closest('.consent-line').classList.add('error');
            return;
        }
        var comment = document.getElementById('qoComment').value.trim();

        var msg = '📷 Расчёт по фото' + (name ? '\nИмя: ' + name : '') + '\nТелефон: ' + phone;
        if (qoFiles.length > 0) msg += '\nФото: ' + qoFiles.length + ' шт.';
        if (comment) msg += '\nКомментарий: ' + comment;

        sendOrderRequest({
            source: 'quick_order',
            reply_channel: channel,
            name: name || null,
            phone: phone,
            comment: comment || null,
            summary: msg,
            consent: true
        }, qoFiles, function () {
            closeQuickOrder();
            showToast('✅ Спасибо за заказ! Технолог свяжется с вами.');
            clearFileList(qoFiles, 'qoPreviews', 'removeQoFile');
            document.getElementById('qoName').value = '';
            document.getElementById('qoPhone').value = '';
            document.getElementById('qoComment').value = '';
            document.getElementById('qoConsent').checked = false;
        });
    };

    window.revealMoreCases = function () {
        var hidden = document.querySelectorAll('#casesGrid .hidden-case:not(.revealed)');
        for (var i = 0; i < hidden.length; i++) hidden[i].classList.add('revealed');
        var btn = document.getElementById('loadMoreCasesBtn');
        if (btn) btn.style.display = 'none';
    };

    function applyPhoneMask(input) {
        if (!input) return;
        input.setAttribute('maxlength', '19');
        input.addEventListener('input', function () {
            var d = this.value.replace(/\D/g, '');
            if (d.indexOf('375') === 0) d = d.slice(3);
            else if (d.indexOf('80') === 0) d = d.slice(2);
            else if (d[0] === '0') d = d.slice(1);
            d = d.slice(0, 9);

            var out = '+375';
            if (d.length > 0) out += ' (' + d.slice(0, 2);
            if (d.length >= 3) out += ') ' + d.slice(2, 5);
            if (d.length >= 6) out += '-' + d.slice(5, 7);
            if (d.length >= 8) out += '-' + d.slice(7, 9);
            this.value = out;
        });
        input.addEventListener('focus', function () { if (!this.value) this.value = '+375 ('; });
        input.addEventListener('blur', function () { if (this.value === '+375 (' || this.value === '+375') this.value = ''; });
        input.addEventListener('keydown', function (e) {
            if (e.key === 'Backspace' && this.value === '+375 (') { e.preventDefault(); this.value = ''; }
        });
    }
    function initPhoneMasks() {
        var list = document.querySelectorAll('input[type="tel"]');
        for (var i = 0; i < list.length; i++) applyPhoneMask(list[i]);
    }

    function initConsentClear() {
        var inputs = document.querySelectorAll('.consent-line input[type="checkbox"]');
        for (var i = 0; i < inputs.length; i++) {
            inputs[i].addEventListener('change', function () {
                if (this.checked) {
                    var wrap = this.closest('.consent-line');
                    if (wrap) wrap.classList.remove('error');
                }
            });
        }
    }

    function initChannelSelectors() {
        var rows = document.querySelectorAll('.radio-row');
        function sync(row) {
            var labels = row.querySelectorAll('label');
            for (var i = 0; i < labels.length; i++) {
                var input = labels[i].querySelector('input[type="radio"]');
                var selected = !!(input && input.checked);
                if (input) labels[i].classList.add('channel-' + input.value);
                labels[i].classList.toggle('is-selected', selected);
                labels[i].setAttribute('data-selected', selected ? 'true' : 'false');
            }
        }
        for (var r = 0; r < rows.length; r++) {
            (function (row) {
                sync(row);
                row.addEventListener('change', function (event) {
                    if (event.target.matches('input[type="radio"]')) sync(row);
                });
            })(rows[r]);
        }
    }

    function initBASliders() {
        var sliders = document.querySelectorAll('.ba-slider[data-slider]');
        for (var s = 0; s < sliders.length; s++) {
            (function (slider) {
                var active = false;
                var tracking = false;
                var startX = 0;
                var startY = 0;
                var pointerId = null;
                function setPos(clientX) {
                    var rect = slider.getBoundingClientRect();
                    var pos = (clientX - rect.left) / rect.width * 100;
                    pos = Math.max(0, Math.min(100, pos));
                    slider.style.setProperty('--pos', pos + '%');
                }
                function stopTracking() {
                    active = false;
                    tracking = false;
                    pointerId = null;
                }
                slider.addEventListener('pointerdown', function (e) {
                    tracking = true;
                    startX = e.clientX;
                    startY = e.clientY;
                    pointerId = e.pointerId;
                    if (e.pointerType === 'mouse') {
                        active = true;
                        try { slider.setPointerCapture(e.pointerId); } catch (x) { }
                        setPos(e.clientX);
                    }
                });
                slider.addEventListener('pointermove', function (e) {
                    if (!tracking || e.pointerId !== pointerId) return;
                    if (!active) {
                        var deltaX = Math.abs(e.clientX - startX);
                        var deltaY = Math.abs(e.clientY - startY);
                        if (deltaY > deltaX || deltaX < 8) return;
                        active = true;
                        try { slider.setPointerCapture(e.pointerId); } catch (x) { }
                    }
                    setPos(e.clientX);
                });
                slider.addEventListener('pointerup', stopTracking);
                slider.addEventListener('pointercancel', stopTracking);
                slider.addEventListener('pointerleave', function (e) {
                    if (e.pointerType === 'mouse' && !slider.hasPointerCapture(e.pointerId)) stopTracking();
                });
            })(sliders[s]);
        }
    }

    function initMiscForms() {
        function bindFiles(ids, arr, wrapId, removeFnName) {
            ids.forEach(function (id) {
                var el = document.getElementById(id);
                if (!el) return;
                el.addEventListener('change', function (e) {
                    addUploadFiles(arr, e.target.files, function () {
                        renderFileList(arr, wrapId, removeFnName);
                    });
                    renderFileList(arr, wrapId, removeFnName);
                    e.target.value = '';
                });
            });
        }
        bindFiles(['pfCam', 'pfGal'], pfFiles, 'pfPreviews', 'removePfFile');
        bindFiles(['finalCam', 'finalGal'], finalFiles, 'finalPreviews', 'removeFinalFile');
        bindFiles(['qoCam', 'qoGal'], qoFiles, 'qoPreviews', 'removeQoFile');
    }

    document.addEventListener('click', function (e) {
        var dropdowns = document.querySelectorAll('.fabric-dropdown[open]');
        for (var d = 0; d < dropdowns.length; d++) {
            if (!dropdowns[d].contains(e.target)) dropdowns[d].removeAttribute('open');
        }
        if (e.target.classList.contains('modal')) e.target.classList.remove('show');
    });
    document.addEventListener('keydown', function (e) {
        if (e.key === 'Escape') {
            var fabricDropdowns = document.querySelectorAll('.fabric-dropdown[open]');
            for (var f = 0; f < fabricDropdowns.length; f++) {
                fabricDropdowns[f].removeAttribute('open');
                var summary = fabricDropdowns[f].querySelector('summary');
                if (summary) summary.focus();
            }
            var modals = document.querySelectorAll('.modal.show');
            for (var i = 0; i < modals.length; i++) modals[i].classList.remove('show');
        }
    });

    /* ============ ЗАПУСК ============ */
    function init() {
        renderQuickSets();
        renderPublicPriceTables();
        renderTabs();
        renderSubpanel();
        renderCart();
        renderTotal();
        initCalculatorEvents();
        initPhoneMasks();
        initConsentClear();
        initChannelSelectors();
        initBASliders();
        initMiscForms();
    }

    function start() {
        loadSiteConfig().then(init).catch(function () {
            init();
        });
    }

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
    else start();

})();
