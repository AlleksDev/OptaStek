const routes = { landing: 'inicio', optimizer: 'optimizador', results: 'resultados', catalog: 'catalogo', history: 'historial' };
const menu = document.querySelector('#menu');
const theme = document.querySelector('#theme');

function setMenu(open) {
    menu.setAttribute('aria-expanded', String(open));
}

let historyReady;
let pendingNavigation = 0;

function initNavigation(ready) {
    historyReady = ready;
    const restore = () => {
        const view = Object.keys(routes).find(key => '#' + routes[key] === location.hash);
        switchView(view || 'landing');
    };
    document.querySelectorAll('[data-nav]').forEach(link => {
        link.addEventListener('click', event => {
            if (event.ctrlKey || event.metaKey || event.shiftKey) return;
            event.preventDefault();
            switchView(link.dataset.nav);
        });
    });
    window.addEventListener('hashchange', restore);
    menu.onclick = () => setMenu(menu.getAttribute('aria-expanded') !== 'true');
    for (const type of ['click', 'focusin']) {
        document.addEventListener(type, event => {
            if (!event.target.closest('#menu, #navigation')) setMenu(false);
        });
    }
    restore();
    ready.then(() => {
        if (STATE.currentView === 'history') renderHistoryView();
    });
}

function showRoute(view) {
    setMenu(false);
    const initial = !location.hash && view === 'landing';
    const hash = '#' + routes[view];
    if (hash !== location.hash) {
        if (!location.hash && view === 'landing' || location.hash === '#resultados' && !STATE.currentResult) {
            history.replaceState(null, '', hash);
        } else {
            history.pushState(null, '', hash);
        }
    }
    document.title = VIEW_TITLES[view] + ' · OptaStek';
    const heading = document.querySelector('#view-' + view + ' :is(h1,h2)');
    heading.tabIndex = -1;
    if (!initial) heading.focus({preventScroll:true});
    window.scrollTo({top:0, behavior:'instant'});
}

function setTheme(light) {
    document.documentElement.dataset.theme = light ? 'light' : 'dark';
    theme.setAttribute('aria-pressed', String(light));
    theme.title = light ? 'Cambiar a modo oscuro' : 'Cambiar a modo claro';
    document.querySelector('[name=theme-color]').content = light ? '#faf9f6' : '#111112';
}
try { setTheme(localStorage.getItem('optastek.theme') === 'light'); }
catch { setTheme(false); }
theme.onclick = () => {
    setTheme(theme.getAttribute('aria-pressed') !== 'true');
    try { localStorage.setItem('optastek.theme', document.documentElement.dataset.theme); }
    catch { showToast('El tema solo se aplicará durante esta sesión.'); }
};

// Los diálogos se abren desde la paleta, las tablas o la metodología.
document.addEventListener('keydown', event => {
    const dialog = document.querySelector('[role=dialog].open');
    if (!dialog && event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
        setMenu(false);
        menu.focus();
    }
    if (!dialog) return;
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k' && dialog.id !== 'cmdk-modal') {
        event.preventDefault();
        event.stopPropagation();
    }
    if (event.key !== 'Tab') return;
    const items = [...dialog.querySelectorAll('button, input, a[href]')].filter(el => !el.disabled && el.getClientRects().length);
    const first = items[0], last = items.at(-1);
    if (!dialog.contains(document.activeElement) || document.activeElement === (event.shiftKey ? first : last)) {
        event.preventDefault();
        (event.shiftKey ? last : first)?.focus();
    }
}, true);

const advanced = document.getElementById('advanced');
advanced.addEventListener('invalid', () => { advanced.open = true; }, true);
new ResizeObserver(([entry]) => {
    if (entry.target.offsetHeight) {
        document.documentElement.style.setProperty('--bar-height', entry.target.offsetHeight + 'px');
    }
}).observe(document.querySelector('.submit-bar'));
