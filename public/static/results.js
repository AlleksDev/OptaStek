/* Resultados: selector de propuesta, pestañas, comparativa e indicadores. */
const PROPOSAL_NAMES = ['Recomendada', 'Segunda opción', 'Tercera opción'];
const LAYER_GROUPS = [
    ['Frontend', 'Frontend'],
    ['Backend', 'Backend'],
    ['Infraestructura', 'Datos e infraestructura'],
    ['Módulos Opcionales', 'Módulos opcionales'],
];
const FIT_METRICS = [
    ['Compatibilidad', 'compatibilidad'], ['Requisitos cubiertos', 'coincidencia_req'], ['Mantenimiento', 'mantenimiento'], ['Talento disponible', 'talento'],
    ['Ahorro de memoria', 'memoria'], ['Popularidad', 'popularidad'], ['Tendencia', 'tendencia'], ['Seguridad', 'seguridad'],
];
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');

// Cambia un dato con un fundido breve, y solo si es distinto.
function swapText(id, text) {
    const el = $id(id);
    if (el.textContent === text) return;
    const first = !el.textContent;
    el.textContent = text;
    if (!first && !reducedMotion.matches) el.animate([{ opacity: .15 }, { opacity: 1 }], { duration: 180, easing: 'ease' });
}

function techButton(tech, id, content) {
    return `<button type="button" class="${content.cls}" aria-haspopup="dialog" data-open-tec="${tech.categoria_idx}:${id}"${content.style || ''}>${content.html}</button>`;
}

document.addEventListener('click', event => {
    const btn = event.target.closest('[data-open-tec]');
    if (btn) openTechInspector(...btn.dataset.openTec.split(':'));
});

/* ---------- Pestañas ---------- */
const resultTabs = [...document.querySelectorAll('[data-result-tab]')];

function selectResultTab(id, focus = false) {
    resultTabs.forEach(tab => {
        const active = tab.dataset.resultTab === id;
        tab.setAttribute('aria-selected', active);
        tab.tabIndex = active ? 0 : -1;
        $id(tab.getAttribute('aria-controls')).hidden = !active;
        if (active && focus) tab.focus();
    });
    // Los lienzos necesitan ser visibles para medir su tamaño.
    if (id === 'charts' && STATE.currentResult) renderCharts(STATE.currentResult);
}

resultTabs.forEach((tab, i) => {
    tab.addEventListener('click', () => selectResultTab(tab.dataset.resultTab));
    tab.addEventListener('keydown', event => {
        const last = resultTabs.length - 1;
        const next = { ArrowRight: i === last ? 0 : i + 1, ArrowLeft: i === 0 ? last : i - 1, Home: 0, End: last }[event.key];
        if (next === undefined) return;
        event.preventDefault();
        selectResultTab(resultTabs[next].dataset.resultTab, true);
    });
});

$id('only-diff').addEventListener('change', event => {
    $id('comparative-tbody').classList.toggle('only-diff', event.target.checked);
});

$id('winner-blueprint').addEventListener('animationend', event => event.currentTarget.classList.remove('is-swapping'));

$id('podium').addEventListener('click', event => {
    const btn = event.target.closest('[data-podium-idx]');
    if (btn) selectProposal(Number(btn.dataset.podiumIdx), true);
});

/* ---------- Render ---------- */
function renderResults(res) {
    if (!res?.top_3?.length) return;
    updateResultLink();
    const cfg = res.config || {};
    $id('res-title').textContent = res.nombre_proyecto || 'Resultados de la optimización';
    $id('res-subtitle').textContent = [
        systemName(cfg.tipo_sistema),
        `${(cfg.usuarios_concurrentes || 0).toLocaleString('es-MX')} usuarios a la vez`,
        `${cfg.generaciones} generaciones de ${cfg.poblacion}`,
        res.fecha,
    ].filter(Boolean).join(' · ');
    $id('res-reqs').innerHTML = REQ_KEYS.filter(key => cfg.requerimientos?.[key])
        .map(key => `<li class="pill pill-muted">${formatReqName(key)}</li>`).join('');

    $id('podium').innerHTML = res.top_3.map((entry, i) => {
        const names = [0, 5, 10].map(cat => entry.librerias.find(l => l.categoria_idx === cat && l.activa)?.nombre).filter(Boolean);
        return `
            <button type="button" class="podium-btn" data-podium-idx="${i}" aria-pressed="false">
                <span class="podium-top"><strong>${PROPOSAL_NAMES[i]}</strong><span class="mono">${entry.metrics.aptitud.toFixed(4)}</span></span>
                <span class="podium-techs">${names.map(escapeHtml).join(', ')}</span>
            </button>`;
    }).join('');
    $id('winner-metric-bars').replaceChildren();

    swapText('kpi-conv', `Gen. ${res.gen_convergencia || cfg.generaciones}`);
    $id('kpi-time').textContent = `Calculado en ${(res.tiempo_ejecucion_ms / 1000).toLocaleString('es-MX', { maximumFractionDigits: 1 })} s`;

    renderChartTables(res);
    renderComparative(res);
    selectProposal(STATE.selectedPodiumIdx);
    selectResultTab('stack');
}

function selectProposal(idx, swapping = false) {
    const res = STATE.currentResult;
    const entry = res?.top_3[idx] || res?.top_3[0];
    if (!entry) return;
    STATE.selectedPodiumIdx = res.top_3.indexOf(entry);
    const m = entry.metrics;
    document.querySelectorAll('[data-podium-idx]').forEach((btn, i) => btn.setAttribute('aria-pressed', i === STATE.selectedPodiumIdx));

    swapText('kpi-ram', `${Math.round(m.ram_servidor_mb).toLocaleString('es-MX')} MB`);
    $id('kpi-ram-sub').textContent = `Con ${(res.config?.usuarios_concurrentes || 0).toLocaleString('es-MX')} usuarios, base de datos incluida`;
    swapText('kpi-heap', `${Math.round(m.heap_cliente_kb).toLocaleString('es-MX')} KB`);
    swapText('kpi-conflicts', m.conflictos_criticos ? String(m.conflictos_criticos) : 'Ninguno');
    $id('kpi-conflicts').style.color = m.conflictos_criticos ? 'var(--amber)' : 'var(--emerald)';
    $id('kpi-conflicts-sub').textContent = m.conflictos_criticos ? 'Pares que cuesta integrar' : 'Todas las piezas encajan';

    // Al cambiar de propuesta se funden las capas. En la primera carga ya se funde la vista.
    $id('winner-blueprint').classList.toggle('is-swapping', swapping);
    renderBlueprint(entry);
    renderMetricBars(m);
    renderPerLibraryTable(entry);
    $id('docker-compose-code').textContent = entry.artefactos?.docker_compose || '# Sin manifiesto disponible';
}

function renderBlueprint(entry) {
    $id('winner-blueprint').innerHTML = LAYER_GROUPS.map(([key, title]) => {
        const items = entry.librerias.filter(l => l.grupo === key && l.activa);
        if (!items.length) return '';
        return `
            <section class="layer-group">
                <h3>${title} <span>${items.length} ${items.length === 1 ? 'tecnología' : 'tecnologías'}</span></h3>
                <div class="blueprint-grid">
                    ${items.map(item => techButton(item, entry.cromosoma[item.categoria_idx], {
                        cls: 'bp-node',
                        html: `<span class="bp-node-head">${renderTechLogoHtml(item)}<span><span class="bp-cat">${escapeHtml(item.categoria)}</span><span class="bp-name">${escapeHtml(item.nombre)}</span></span></span>
                               <span class="bp-tags"><span>${escapeHtml(item.lenguaje)}</span><span class="pill ${scoreClass(item.compatibilidad)} mono">Encaja ${(item.compatibilidad * 100).toFixed(0)}%</span></span>`,
                    })).join('')}
                </div>
            </section>`;
    }).join('');
}

// Las barras se crean una vez y después solo se desplazan hasta su nuevo valor.
function renderMetricBars(metrics) {
    const box = $id('winner-metric-bars');
    if (!box.children.length) {
        box.innerHTML = FIT_METRICS.map(([label]) => `
            <div class="mbar-item">
                <div class="mbar-top"><span>${label}</span><span class="mono"></span></div>
                <div class="mbar-track"><div class="mbar-fill"></div></div>
            </div>`).join('');
        box.offsetWidth; // Fija el estado inicial para que la primera carga también se anime.
    }
    FIT_METRICS.forEach(([, key], i) => {
        const value = Math.max(0, Math.min(1, metrics[key] || 0)) * 100;
        const item = box.children[i];
        item.querySelector('.mono').textContent = value.toFixed(1) + '%';
        item.querySelector('.mbar-fill').style.transform = `translateX(${value - 100}%)`;
    });
}

function renderComparative(res) {
    const rows = res.tabla_comparativa || [];
    const cell = (row, n) => {
        const name = row['lugar_' + n];
        if (!name || name === '-') return '<span class="is-muted">No disponible</span>';
        if (name.startsWith('No requerida')) return '<span class="is-muted">No hace falta</span>';
        const tech = { nombre: name, icono_url: row['icono_' + n], color_marca: row['color_' + n], categoria_idx: row.categoria_idx };
        return techButton(tech, row['id_' + n], {
            cls: 'tech-inline-cell' + (n > 1 && name !== row.lugar_1 ? ' is-different' : ''),
            html: `${renderTechLogoHtml(tech, 'sm')}<strong>${escapeHtml(name)}</strong>`,
        });
    };
    let different = 0;
    const body = rows.map(row => {
        const same = [2, 3].every(n => row['lugar_' + n] === '-' || row['lugar_' + n] === row.lugar_1);
        if (!same) different++;
        return `
            <tr role="row"${same ? ' class="is-same"' : ''}>
                <th role="rowheader" scope="row">${escapeHtml(row.categoria)}<small>${escapeHtml(row.grupo)}</small></th>
                ${[1, 2, 3].map(n => `<td role="cell" data-label="${same ? 'Las tres' : 'Propuesta ' + n}">${cell(row, n)}</td>`).join('')}
            </tr>`;
    }).join('');
    const memory = [0, 1, 2].map(i => {
        const m = res.top_3[i]?.metrics;
        return `<td role="cell" class="mono" data-label="Propuesta ${i + 1}">${m ? `${Math.round(m.ram_servidor_mb).toLocaleString('es-MX')} MB y ${Math.round(m.heap_cliente_kb).toLocaleString('es-MX')} KB` : '-'}</td>`;
    }).join('');
    $id('comparative-tbody').innerHTML = body + `<tr role="row"><th role="rowheader" scope="row">Memoria estimada<small>Servidor y navegador</small></th>${memory}</tr>`;
    $id('compare-note').textContent = different
        ? `Cambian ${different} de ${rows.length} capas. Las que difieren de la recomendada aparecen en azul.`
        : 'Las tres propuestas usan las mismas tecnologías.';
}

function renderPerLibraryTable(entry) {
    const active = entry.librerias.filter(lib => lib.activa);
    const omitted = entry.librerias.filter(lib => !lib.activa);
    $id('per-lib-tbody').innerHTML = active.map(lib => {
        const stats = [
            lib.estrellas_github > 0 && `★ ${lib.estrellas_github.toLocaleString('es-MX')}`,
            lib.so_usada > 0 && `${lib.so_usada.toLocaleString('es-MX')} usuarios SO`,
        ].filter(Boolean).join(' · ') || lib.lenguaje;
        const cves = lib.vulnerabilidades;
        return `
            <tr role="row">
                <th role="rowheader" scope="row">
                    ${techButton(lib, entry.cromosoma[lib.categoria_idx], {
                        cls: 'tech-inline-cell',
                        html: `${renderTechLogoHtml(lib, 'sm')}<span><strong>${escapeHtml(lib.nombre)}</strong><small>${escapeHtml(lib.categoria)} · ${escapeHtml(stats)}</small></span>`,
                    })}
                </th>
                <td role="cell" data-label="Compatibilidad">${formatScorePill(lib.compatibilidad)}</td>
                <td role="cell" data-label="Popularidad">${formatScorePill(lib.popularidad)}</td>
                <td role="cell" data-label="Mantenimiento">${formatScorePill(lib.mantenimiento)}</td>
                <td role="cell" data-label="Tendencia">${formatScorePill(lib.tendencia)}</td>
                <td role="cell" data-label="Vulnerabilidades"><span class="pill ${cves ? 'pill-amber' : 'pill-emerald'} mono">${cves ? `${cves} conocida${cves > 1 ? 's' : ''}` : 'Ninguna'}</span></td>
            </tr>`;
    }).join('');
    $id('omitted-libs').textContent = omitted.length
        ? `El algoritmo dejó fuera ${omitted.map(lib => lib.categoria).join(', ')} porque no aportaban lo suficiente a este proyecto.` : '';
}

function scoreClass(value) {
    return value >= 0.82 ? 'pill-emerald' : value >= 0.62 ? 'pill-cyan' : 'pill-amber';
}

function formatScorePill(value) {
    return `<span class="pill ${scoreClass(value)} mono">${(value * 100).toFixed(0)}%</span>`;
}

function compareCurrentResult() {
    const id = STATE.currentResult?.id;
    if (!id) return;
    STATE.compareIds = [id];
    switchView('history');
    showToast(STATE.history.length > 1
        ? 'Este proyecto ya está elegido. Pulsa «Comparar» en otro.'
        : 'Necesitas otro proyecto en el historial para comparar.');
}
