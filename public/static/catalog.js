/* Catálogo: carga, filtros, paginación y comparación por pares. */
const wideCatalog = matchMedia('(min-width: 1200px)');
const phoneCatalog = matchMedia('(max-width: 759px)');
const catalog = { page: 1, size: 0, items: [], ready: null };

const ICON_PREV = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m15 5-7 7 7 7"/></svg>';
const ICON_NEXT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m9 5 7 7-7 7"/></svg>';

// Doce llenan filas de dos o tres tarjetas. En teléfono, ocho evitan un scroll excesivo.
function pageSize() {
    return phoneCatalog.matches ? 8 : 12;
}

function loadCatalog() {
    catalog.ready = fetchCatalog();
    return catalog.ready;
}

async function fetchCatalog() {
    const list = document.getElementById('catalog-list');
    list.setAttribute('aria-busy', 'true');
    list.innerHTML = `<div class="skeleton-list" aria-hidden="true">${'<div class="skeleton"></div>'.repeat(6)}</div>`;
    try {
        const resp = await fetch('/api/catalog');
        if (!resp.ok) throw new Error('HTTP ' + resp.status);
        STATE.catalogData = await resp.json();
    } catch (err) {
        console.error(err);
        list.setAttribute('aria-busy', 'false');
        document.getElementById('cat-count-label').textContent = 'Catálogo no disponible';
        list.innerHTML = `
            <div class="empty-state">
                <h2 class="panel-title">No se pudo cargar el catálogo</h2>
                <p>Revisa tu conexión y vuelve a intentarlo.</p>
                <button type="button" class="btn btn-secondary" onclick="loadCatalog()">Reintentar</button>
            </div>`;
        return false;
    }
    list.setAttribute('aria-busy', 'false');
    bindCatalog();
    filterCatalog();
    populateCompatibilitySelects(STATE.catalogData.tecnologias);
    return true;
}

function bindCatalog() {
    const list = document.getElementById('catalog-list');
    if (list.dataset.bound) return;
    list.dataset.bound = '1';
    // Sin esto, la entrada se repetiría cada vez que se vuelve a la vista.
    list.addEventListener('animationend', () => list.classList.remove('is-paging'));
    document.getElementById('cat-search').addEventListener('input', () => filterCatalog());
    document.getElementById('cat-group-filter').addEventListener('change', () => filterCatalog());
    document.getElementById('cat-sort').addEventListener('change', () => filterCatalog());
    list.addEventListener('click', event => {
        const row = event.target.closest('[data-tec]');
        if (!row) return;
        // El foco vuelve al botón aunque se pulse otra zona de la fila.
        row.querySelector('button').focus({ preventScroll: true });
        openTechInspector(...row.dataset.tec.split(':'));
    });
    document.getElementById('catalog-pages').addEventListener('click', event => {
        const btn = event.target.closest('[data-page]');
        if (btn && btn.getAttribute('aria-disabled') !== 'true') goToCatalogPage(Number(btn.dataset.page), btn.dataset.key);
    });
    // Al girar el dispositivo se conserva el primer elemento visible.
    [wideCatalog, phoneCatalog].forEach(query => query.addEventListener('change', () => {
        catalog.page = Math.floor((catalog.page - 1) * catalog.size / pageSize()) + 1;
        renderCatalogPage();
    }));
}

function filterCatalog() {
    const query = normalizeText(document.getElementById('cat-search').value);
    const group = document.getElementById('cat-group-filter').value;
    const sortBy = document.getElementById('cat-sort').value;
    const memory = t => t.ram_idle_mb + t.heap_idle_kb / 1024;

    catalog.items = STATE.catalogData.tecnologias
        .filter(t => (group === 'ALL' || t.grupo === group)
            && normalizeText(`${t.nombre} ${t.categoria} ${t.lenguaje} ${t.ecosistema} ${t.fuente_datos}`).includes(query))
        .sort((a, b) => sortBy === 'ram_asc' ? memory(a) - memory(b) : (b[sortBy] || 0) - (a[sortBy] || 0));
    catalog.page = 1;
    document.getElementById('btn-reset-catalog').hidden = !query && group === 'ALL';
    renderCatalogPage();
}

function resetCatalogFilters() {
    const search = document.getElementById('cat-search');
    const group = document.getElementById('cat-group-filter');
    search.value = '';
    group.value = 'ALL';
    group.dispatchEvent(new Event('sync'));
    filterCatalog();
    search.focus();
}

function goToCatalogPage(page, key) {
    catalog.page = page;
    renderCatalogPage(true);
    const nav = document.getElementById('catalog-pages');
    (nav.querySelector(`[data-key="${key}"]`) || nav.querySelector('[aria-current]'))?.focus({ preventScroll: true });
    const status = document.querySelector('.catalog-status');
    const header = document.querySelector('.mast').offsetHeight + 12;
    window.scrollTo({ top: status.getBoundingClientRect().top + scrollY - header });
}

function renderCatalogPage(paging = false) {
    const list = document.getElementById('catalog-list');
    const status = document.getElementById('cat-count-label');
    const size = catalog.size = pageSize();
    const total = catalog.items.length;
    const pages = Math.max(1, Math.ceil(total / size));
    catalog.page = Math.min(pages, Math.max(1, catalog.page));
    const start = (catalog.page - 1) * size;
    const items = catalog.items.slice(start, start + size);

    list.classList.toggle('is-paging', paging);
    renderPagination(pages);

    if (!total) {
        status.textContent = 'Sin resultados';
        const query = document.getElementById('cat-search').value.trim();
        list.innerHTML = `
            <div class="empty-state">
                <h2 class="panel-title">${query ? `Nada coincide con «${escapeHtml(query)}»` : 'No hay tecnologías en esta capa'}</h2>
                <p>Prueba con un término más corto o busca en todas las capas.</p>
                <button type="button" class="btn btn-secondary" onclick="resetCatalogFilters()">Limpiar filtros</button>
            </div>`;
        return;
    }
    status.textContent = `Mostrando ${start + 1} a ${start + items.length} de ${total}`;
    list.innerHTML = wideCatalog.matches ? catalogTable(items) : catalogCards(items);
}

function techMemory(t) {
    if (t.ram_idle_mb > 0) return [`${t.ram_idle_mb} MB`, 'en el servidor'];
    if (t.heap_idle_kb > 0) return [`${t.heap_idle_kb} KB`, 'en el navegador'];
    return ['Sin dato', ''];
}

// La fuente completa está en la ficha. Aquí basta con el dato principal y su apoyo.
function techEvidence(t) {
    const stars = t.estrellas_github > 0 && `★ ${t.estrellas_github.toLocaleString('es-MX')}`;
    const users = t.so_usada > 0 && `${t.so_usada.toLocaleString('es-MX')} en Stack Overflow`;
    if (stars) return [stars, users || 'en GitHub'];
    return users ? [users, ''] : ['Sin dato', ''];
}

function twoLines([main, detail]) {
    return main + (detail ? `<small>${detail}</small>` : '');
}

const CATALOG_SCORES = [['Popularidad', 'popularidad'], ['Mantenimiento', 'mantenimiento'], ['Talento', 'talento'], ['Tendencia', 'tendencia']];

function catalogTable(items) {
    return `
        <table class="data-table catalog-table">
            <thead><tr>
                <th scope="col">Tecnología</th><th scope="col">Categoría</th>
                ${CATALOG_SCORES.map(([label]) => `<th scope="col">${label}</th>`).join('')}
                <th scope="col">Evidencia</th><th scope="col">Memoria base</th>
            </tr></thead>
            <tbody>
                ${items.map(t => `
                <tr data-tec="${t.categoria_idx}:${t.id_gen}">
                    <td>
                        <button type="button" class="tech-inline-cell" aria-haspopup="dialog">
                            ${renderTechLogoHtml(t, 'sm')}
                            <span><strong>${escapeHtml(t.nombre)}</strong><small>${escapeHtml(t.lenguaje)}</small></span>
                        </button>
                    </td>
                    <td>${escapeHtml(t.categoria)}<small>${escapeHtml(t.grupo)}</small></td>
                    ${CATALOG_SCORES.map(([, key]) => `<td>${formatScorePill(t[key])}</td>`).join('')}
                    <td class="mono">${twoLines(techEvidence(t))}</td>
                    <td class="mono">${twoLines(techMemory(t))}</td>
                </tr>`).join('')}
            </tbody>
        </table>`;
}

function catalogCards(items) {
    return `
        <ul class="tech-cards">
            ${items.map(t => `
            <li class="tech-card" data-tec="${t.categoria_idx}:${t.id_gen}">
                <div class="tech-card-head">
                    ${renderTechLogoHtml(t)}
                    <div>
                        <button type="button" aria-haspopup="dialog">${escapeHtml(t.nombre)}</button>
                        <p>${escapeHtml(t.categoria)} · ${escapeHtml(t.lenguaje)}</p>
                    </div>
                </div>
                <dl class="tech-card-scores">
                    ${CATALOG_SCORES.map(([label, key]) => `<div><dt>${label}</dt><dd>${formatScorePill(t[key])}</dd></div>`).join('')}
                </dl>
                <p class="tech-card-foot mono"><span>${techMemory(t).join(' ')}</span><span>${techEvidence(t)[0]}</span></p>
            </li>`).join('')}
        </ul>`;
}

function renderPagination(pages) {
    const nav = document.getElementById('catalog-pages');
    const page = catalog.page;
    nav.hidden = pages < 2;
    if (pages < 2) return;
    // Primera, última y las vecinas de la actual. El resto se resume.
    const near = page <= 3 ? [1, 2, 3, 4] : page >= pages - 2 ? [pages - 3, pages - 2, pages - 1, pages] : [page - 1, page, page + 1];
    const shown = [...new Set([1, ...near, pages])].filter(n => n >= 1 && n <= pages);
    let numbers = '';
    shown.forEach((n, i) => {
        const gap = n - (shown[i - 1] ?? 0);
        if (gap === 2) numbers += pageButton(n - 1, page);
        else if (gap > 2) numbers += '<li class="page-gap" aria-hidden="true">…</li>';
        numbers += pageButton(n, page);
    });
    nav.innerHTML = `
        <button type="button" class="btn btn-secondary btn-sm" data-key="prev" data-page="${page - 1}" aria-disabled="${page === 1}">${ICON_PREV}Anterior</button>
        <ol>${numbers}</ol>
        <span class="page-summary"><span>Página </span>${page} de ${pages}</span>
        <button type="button" class="btn btn-secondary btn-sm" data-key="next" data-page="${page + 1}" aria-disabled="${page === pages}">Siguiente${ICON_NEXT}</button>`;
}

function pageButton(n, current) {
    return `<li><button type="button" class="page-btn" data-key="p${n}" data-page="${n}" aria-label="Página ${n}"${n === current ? ' aria-current="page"' : ''}>${n}</button></li>`;
}

/* ---------- Comparación por pares ---------- */
function populateCompatibilitySelects(tecs) {
    const selects = ['compat-sel-a', 'compat-sel-b'].map(id => document.getElementById(id));
    const options = tecs.map(t =>
        `<option value="${t.categoria_idx}:${t.id_gen}">${escapeHtml(t.nombre)} · ${escapeHtml(t.categoria)}</option>`).join('');
    selects.forEach(select => { select.innerHTML = options; });
    if (tecs.length > 13) selects[1].selectedIndex = 12;
    selects.forEach(select => {
        enhanceSelect(select);
        select.onchange = evaluatePairCompatibility;
    });
    evaluatePairCompatibility();
}

const COMPAT_NOTES = [
    [0.90, 'pill-emerald', 'Se integran de forma natural. Puedes elegirlas juntas sin trabajo extra.'],
    [0.70, 'pill-cyan', 'Funcionan bien juntas con una configuración habitual.'],
    [0.35, 'pill-amber', 'Se pueden combinar, pero necesitarás adaptadores o código de integración.'],
    [0, 'pill-danger', 'Pertenecen a ecosistemas distintos. Busca una alternativa para una de las dos.'],
];

let compatRequest = 0;
async function evaluatePairCompatibility() {
    const [a, b] = ['compat-sel-a', 'compat-sel-b'].map(id => document.getElementById(id).value);
    const out = document.getElementById('compat-result');
    if (!a || !b) return;
    // Solo cuenta la última selección: una respuesta lenta no pisa a la actual.
    const request = ++compatRequest;
    if (a === b) {
        out.innerHTML = '<p>Has elegido la misma tecnología dos veces. Cambia una para comparar.</p>';
        return;
    }
    out.setAttribute('aria-busy', 'true');
    const [catA, idA] = a.split(':');
    const [catB, idB] = b.split(':');
    try {
        const resp = await fetch(`/api/compatibility?cat_a=${catA}&id_a=${idA}&cat_b=${catB}&id_b=${idB}`);
        if (!resp.ok) throw new Error('HTTP ' + resp.status);
        const data = await resp.json();
        if (request !== compatRequest) return;
        const [, cls, note] = COMPAT_NOTES.find(([min]) => data.score >= min);
        const tech = side => `<span class="compat-tech">${renderTechLogoHtml({ nombre: data['tec_' + side], icono_url: data['icono_' + side], color_marca: data['color_' + side] })}<strong>${escapeHtml(data['tec_' + side])}</strong></span>`;
        out.innerHTML = `
            <div class="compat-pair">${tech('a')}<span class="compat-join">con</span>${tech('b')}</div>
            <div class="compat-score"><strong class="mono">${Math.round(data.score * 100)}%</strong><span class="pill ${cls}">${escapeHtml(data.nivel)}</span></div>
            <p>${note}</p>`;
    } catch (err) {
        if (request !== compatRequest) return;
        console.error(err);
        out.innerHTML = '<p>No se pudo consultar la compatibilidad.</p><button type="button" class="btn btn-secondary btn-sm" onclick="evaluatePairCompatibility()">Reintentar</button>';
    } finally {
        if (request === compatRequest) out.removeAttribute('aria-busy');
    }
}

function goToCompat() {
    const title = document.getElementById('compat-title');
    title.focus({ preventScroll: true });
    title.closest('.panel-card').scrollIntoView();
}

async function jumpToCompatSimulator(catIdx, idGen) {
    closeTechInspector();
    await switchView('catalog');
    const select = document.getElementById('compat-sel-a');
    select.value = `${catIdx}:${idGen}`;
    select.dispatchEvent(new Event('sync'));
    evaluatePairCompatibility();
    goToCompat();
}
