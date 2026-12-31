/* Historial local: tarjetas, comparación de proyectos, respaldo e importación. */
const ICON_TRASH = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 7h16M9 7V4h6v3m-9 0 1 13h10l1-13M10 11v5m4-5v5"/></svg>';
const ICON_CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 12.5 4.5 4.5L19 7.5"/></svg>';

// El historial puede venir de un archivo editado a mano. Se descarta lo que no se puede mostrar.
function isValidProject(project) {
    const entries = project?.top_3;
    return Boolean(project?.id && project.config && Array.isArray(entries) && entries.length
        && entries.every(e => Number.isFinite(e?.metrics?.aptitud) && Array.isArray(e.librerias) && Array.isArray(e.cromosoma)));
}

async function initHistory() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY) || localStorage.getItem(LEGACY_STORAGE_KEY);
        const saved = raw ? JSON.parse(raw) : [];
        STATE.history = Array.isArray(saved) ? saved.filter(isValidProject) : [];
    } catch {
        STATE.history = [];
    }
    updateHistoryBadge();
    if (STATE.history.length) return;

    try { if (localStorage.getItem(SEEDED_KEY)) return; } catch { return; }
    try {
        const resp = await fetch('/api/examples');
        if (!resp.ok) return;
        const examples = await resp.json();
        if (!STATE.history.length && Array.isArray(examples) && examples.length) {
            STATE.history = examples;
            persistHistory();
        }
    } catch (err) {
        console.warn('No se pudieron cargar los ejemplos:', err);
    }
}

function persistHistory() {
    STATE.history = STATE.history.slice(0, MAX_HISTORY);
    updateHistoryBadge();
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(STATE.history));
        localStorage.setItem(SEEDED_KEY, '1');
        return true;
    } catch (err) {
        console.error(err);
        showToast('El navegador no dejó guardar el historial. Exporta una copia antes de cerrar.');
        return false;
    }
}

function saveProjectToHistory(result) {
    STATE.history = [result, ...STATE.history.filter(p => p.id !== result.id)];
    persistHistory();
}

function updateResultLink() {
    const project = STATE.currentResult || STATE.history[0];
    const link = document.querySelector('#navigation [data-nav="results"]');
    const fitness = project?.top_3?.[0]?.metrics?.aptitud;
    link.title = fitness != null ? `${project.nombre_proyecto} · Puntuación ${fitness.toFixed(3)}` : 'Resultados';
}

function updateHistoryBadge() {
    updateResultLink();
    const badge = $id('history-count-badge');
    badge.textContent = STATE.history.length;
    badge.hidden = !STATE.history.length;
}

const findProject = id => STATE.history.find(p => p.id === id);

/* ---------- Tarjetas ---------- */
function renderHistoryView() {
    const box = $id('history-cards-container');
    STATE.compareIds = STATE.compareIds.filter(findProject);
    $id('compare-panel').hidden = !STATE.history.length;

    if (!STATE.history.length) {
        box.innerHTML = `
            <div class="panel-card empty-state">
                <h2 class="panel-title">Todavía no hay proyectos</h2>
                <p>Cada optimización se guarda aquí con sus tres propuestas. Crea la primera o importa una copia desde «Gestionar historial».</p>
                <button type="button" class="btn btn-primary" data-nav-to="optimizer">Optimizar mi primer stack</button>
            </div>`;
        return;
    }

    box.innerHTML = STATE.history.map(project => {
        const best = project.top_3[0];
        const cfg = project.config;
        const libs = [0, 5, 10, 11].map(cat => best.librerias.find(l => l.categoria_idx === cat)).filter(Boolean);
        const name = escapeHtml(project.nombre_proyecto);
        return `
            <article class="history-card" data-project="${escapeHtml(project.id)}">
                <div class="history-head">
                    <span class="preset-icon">${DOMAIN_SVGS[cfg.tipo_sistema] || DOMAIN_SVGS.saas}</span>
                    <div>
                        <h2 class="panel-title">${name}</h2>
                        <p>${escapeHtml(systemName(cfg.tipo_sistema))} · ${escapeHtml(project.fecha || 'Sin fecha')}</p>
                    </div>
                    <span class="pill pill-emerald mono" title="Puntuación de la propuesta recomendada">${best.metrics.aptitud.toFixed(4)}</span>
                </div>
                <div class="history-stack-preview">
                    ${libs.map(lib => `<span class="history-tech-chip">${renderTechLogoHtml(lib, 'sm')}<span>${escapeHtml(lib.nombre)}</span></span>`).join('')}
                </div>
                <dl class="history-facts">
                    <div><dt>Usuarios</dt><dd>${Number(cfg.usuarios_concurrentes || 0).toLocaleString('es-MX')}</dd></div>
                    <div><dt>Servidor</dt><dd>${Math.round(best.metrics.ram_servidor_mb).toLocaleString('es-MX')} MB</dd></div>
                    <div><dt>Navegador</dt><dd>${Math.round(best.metrics.heap_cliente_kb).toLocaleString('es-MX')} KB</dd></div>
                </dl>
                <div class="history-actions">
                    <button type="button" class="btn btn-primary btn-sm" data-act="open" aria-label="Abrir ${name}">Abrir</button>
                    <button type="button" class="btn btn-secondary btn-sm" data-act="edit" aria-label="Editar ${name}">Editar</button>
                    <button type="button" class="btn btn-ghost btn-sm" data-act="compare" aria-pressed="false" aria-label="Comparar ${name}">${ICON_CHECK}Comparar</button>
                    <button type="button" class="btn btn-danger btn-sm" data-act="delete" aria-label="Eliminar ${name}">${ICON_TRASH}</button>
                </div>
            </article>`;
    }).join('');
    syncComparison();
}

$id('history-cards-container').addEventListener('click', event => {
    const go = event.target.closest('[data-nav-to]');
    if (go) return switchView(go.dataset.navTo);
    const btn = event.target.closest('[data-act]');
    if (!btn) return;
    const project = findProject(btn.closest('[data-project]').dataset.project);
    if (!project) return;
    ({ open: openSavedProject, edit: editConfig, compare: toggleCompareProject, delete: deleteSavedProject })[btn.dataset.act](project);
});

function openSavedProject(project) {
    STATE.currentResult = project;
    STATE.selectedPodiumIdx = 0;
    renderResults(project);
    switchView('results');
}

async function deleteSavedProject(project) {
    const card = document.querySelector(`[data-project="${CSS.escape(project.id)}"]`);
    const index = STATE.history.indexOf(project);
    if (index < 0) return;
    STATE.history.splice(index, 1);
    if (STATE.currentResult === project) STATE.currentResult = null;
    persistHistory();
    showToast(`«${project.nombre_proyecto}» eliminado.`, {
        label: 'Deshacer',
        run: () => {
            STATE.history.splice(index, 0, project);
            persistHistory();
            renderHistoryView();
        },
    });
    // Primero sale la tarjeta y después se recolocan las demás.
    if (card && !reducedMotion.matches) {
        await card.animate([{ opacity: 1 }, { opacity: 0, transform: 'scale(.96)' }], { duration: 180, easing: 'cubic-bezier(.23,1,.32,1)', fill: 'forwards' }).finished;
    }
    const before = cardPositions();
    card?.remove();
    if (!STATE.history.length || STATE.compareIds.includes(project.id)) renderHistoryView();
    slideCards(before);
    const cards = document.querySelectorAll('[data-project] [data-act=open]');
    (cards[Math.min(index, cards.length - 1)] || $id('hist-heading')).focus({ preventScroll: true });
}

function cardPositions() {
    return new Map([...document.querySelectorAll('[data-project]')].map(el => [el.dataset.project, el.getBoundingClientRect()]));
}

function slideCards(before) {
    if (reducedMotion.matches) return;
    document.querySelectorAll('[data-project]').forEach(el => {
        const old = before.get(el.dataset.project);
        const now = el.getBoundingClientRect();
        if (!old || (old.left === now.left && old.top === now.top)) return;
        el.animate([{ transform: `translate(${old.left - now.left}px, ${old.top - now.top}px)` }, { transform: 'none' }], { duration: 260, easing: 'cubic-bezier(.77,0,.175,1)' });
    });
}

function clearAllHistory() {
    if (!STATE.history.length) return showToast('El historial ya está vacío.');
    askConfirmation({
        title: '¿Vaciar el historial?',
        text: `Se eliminarán ${STATE.history.length} ${STATE.history.length === 1 ? 'proyecto' : 'proyectos'} de este navegador y no se podrán recuperar. Si quieres conservarlos, exporta antes una copia.`,
        action: 'Vaciar historial',
        run: () => {
            STATE.history = [];
            STATE.compareIds = [];
            STATE.currentResult = null;
            persistHistory();
            renderHistoryView();
            showToast('Historial vaciado.');
        },
    });
}

function askConfirmation({ title, text, action, run }) {
    const modal = $id('confirm-modal');
    const opener = document.activeElement;
    $id('confirm-title').textContent = title;
    $id('confirm-text').textContent = text;
    const ok = $id('confirm-ok');
    ok.textContent = action;
    const close = () => {
        modal.classList.remove('open');
        (opener?.offsetParent ? opener : $id('hist-heading')).focus({ preventScroll: true });
    };
    ok.onclick = () => { close(); run(); };
    $id('confirm-cancel').onclick = close;
    modal.onclick = event => { if (event.target === modal) close(); };
    modal.onkeydown = event => { if (event.key === 'Escape') { event.stopPropagation(); close(); } };
    modal.classList.add('open');
    $id('confirm-cancel').focus();
}

/* ---------- Comparación ---------- */
function toggleCompareProject(project) {
    const ids = STATE.compareIds;
    if (ids.includes(project.id)) STATE.compareIds = ids.filter(id => id !== project.id);
    else STATE.compareIds = [...ids, project.id].slice(-2);
    syncComparison();
    if (STATE.compareIds.length === 2) $id('compare-panel').scrollIntoView();
}

function syncComparison() {
    document.querySelectorAll('[data-project]').forEach(card => {
        const on = STATE.compareIds.includes(card.dataset.project);
        card.classList.toggle('selected-compare', on);
        card.querySelector('[data-act=compare]').setAttribute('aria-pressed', on);
    });
    renderComparisonPanel();
}

function renderComparisonPanel() {
    const box = $id('scenario-comparator-box');
    const [a, b] = STATE.compareIds.map(findProject);
    if (!a || !b) {
        const enough = STATE.history.length > 1;
        box.innerHTML = `
            <p class="step-lead">${a
                ? `Elegiste «${escapeHtml(a.nombre_proyecto)}». ${enough ? 'Pulsa «Comparar» en otro proyecto.' : 'Necesitas al menos otro proyecto para compararlo.'}`
                : 'Pulsa «Comparar» en dos proyectos para ver sus diferencias capa por capa.'}</p>
            ${enough ? '' : '<button type="button" class="btn btn-secondary btn-sm" onclick="switchView(\'optimizer\')">Crear otro proyecto</button>'}`;
        return;
    }

    const [wa, wb] = [a.top_3[0], b.top_3[0]];
    const names = [a, b].map(p => escapeHtml(p.nombre_proyecto));
    const row = (title, va, vb, same) => `
        <tr role="row"${same ? ' class="is-same"' : ''}><th role="rowheader" scope="row">${title}</th>
            <td role="cell" class="mono" data-label="${same ? 'En ambos' : names[0]}">${va}</td><td role="cell" class="mono" data-label="${names[1]}">${vb}</td></tr>`;
    const cell = (entry, cat, different) => {
        const lib = entry.librerias.find(l => l.categoria_idx === cat);
        if (!lib?.activa) return '<span class="is-muted">No hace falta</span>';
        return techButton(lib, entry.cromosoma[cat], {
            cls: 'tech-inline-cell' + (different ? ' is-different' : ''),
            html: `${renderTechLogoHtml(lib, 'sm')}<strong>${escapeHtml(lib.nombre)}</strong>`,
        });
    };
    const cats = [...new Set([...wa.librerias, ...wb.librerias].map(l => l.categoria_idx))].sort((x, y) => x - y);
    const nameOf = (entry, cat) => entry.librerias.find(l => l.categoria_idx === cat)?.nombre;
    const different = cats.filter(cat => nameOf(wa, cat) !== nameOf(wb, cat));
    const users = p => Number(p.config.usuarios_concurrentes || 0).toLocaleString('es-MX');
    const memory = m => `${Math.round(m.ram_servidor_mb).toLocaleString('es-MX')} MB y ${Math.round(m.heap_cliente_kb).toLocaleString('es-MX')} KB`;

    box.innerHTML = `
        <div class="compare-head">
            <p class="step-lead">Cambian ${different.length} de ${cats.length} capas. Las diferencias aparecen en azul.</p>
            <button type="button" class="btn btn-ghost btn-sm" id="clear-compare">Quitar selección</button>
        </div>
        <table class="data-table stack-table stack-pair" role="table">
            <thead role="rowgroup"><tr role="row">
                <th role="columnheader" scope="col">Dato</th><th role="columnheader" scope="col">${names[0]}</th><th role="columnheader" scope="col">${names[1]}</th>
            </tr></thead>
            <tbody role="rowgroup">
                ${row('Puntuación', wa.metrics.aptitud.toFixed(4), wb.metrics.aptitud.toFixed(4))}
                ${row('Usuarios a la vez', users(a), users(b))}
                ${row('Memoria estimada<small>Servidor y navegador</small>', memory(wa.metrics), memory(wb.metrics))}
                ${cats.map(cat => row(escapeHtml(layerName(wa, wb, cat)), cell(wa, cat, different.includes(cat)), cell(wb, cat, different.includes(cat)), !different.includes(cat))).join('')}
            </tbody>
        </table>`;
    $id('clear-compare').onclick = () => {
        STATE.compareIds = [];
        syncComparison();
        $id('compare-title').focus();
    };
}

function layerName(a, b, cat) {
    return [...a.librerias, ...b.librerias].find(l => l.categoria_idx === cat).categoria;
}

/* ---------- Respaldo ---------- */
function exportHistoryJson() {
    if (!STATE.history.length) return showToast('No hay proyectos que exportar.');
    downloadBlob(JSON.stringify(STATE.history, null, 2), 'optastek-historial.json', 'application/json');
    showToast('Copia descargada como optastek-historial.json.');
}

async function importHistoryJson(event) {
    const input = event.target;
    const file = input.files?.[0];
    input.value = ''; // Permite volver a elegir el mismo archivo.
    if (!file) return;
    let list;
    try { list = JSON.parse(await file.text()); } catch { list = null; }
    // También acepta el JSON de un solo resultado.
    if (list && !Array.isArray(list)) list = [list];
    const valid = (list || []).filter(isValidProject);
    if (!valid.length) return showToast('Ese archivo no contiene proyectos de OptaStek. Usa uno creado con «Exportar JSON».');

    const known = new Set(STATE.history.map(p => p.id));
    const fresh = valid.filter(p => !known.has(p.id) && known.add(p.id));
    const room = Math.max(0, MAX_HISTORY - STATE.history.length);
    const added = fresh.slice(0, room);
    if (!fresh.length) return showToast('Todos los proyectos del archivo ya estaban en tu historial.');
    if (!added.length) return showToast(`El historial está lleno (${MAX_HISTORY} proyectos). Elimina alguno e inténtalo de nuevo.`);
    STATE.history.push(...added);
    if (!persistHistory()) return;
    renderHistoryView();
    const left = fresh.length - added.length;
    showToast(`${added.length} ${added.length === 1 ? 'proyecto importado' : 'proyectos importados'}.${left ? ` ${left} no cabían en el límite de ${MAX_HISTORY}.` : ''}`);
}
