/**
 * OptaStek Frontend Application
 * Gestiona navegación multi-vista, optimización AG asíncrona, gráficas interactivas HiDPI Canvas,
 * explorador del dataset real, simulador de compatibilidad e historial persistente en localStorage.
 */

const STORAGE_KEY = 'optastek_projects_v1';
const SEEDED_KEY = 'optastek_seeded_v1';
const MAX_HISTORY = 25;

const STATE = {
    currentView: 'landing',
    currentResult: null,
    selectedLibTab: 0,
    catalogData: null,
    history: [],
    compareIds: [],
    evolutionPoints: [],
    radarData: null,
};

const WEIGHT_PROFILES = {
    balanced: { compatibilidad: 22, coincidencia_req: 18, mantenimiento: 14, talento: 14, memoria: 12, popularidad: 7, tendencia: 6, seguridad: 7 },
    low_ram: { compatibilidad: 20, coincidencia_req: 16, mantenimiento: 12, talento: 10, memoria: 28, popularidad: 4, tendencia: 5, seguridad: 5 },
    talent: { compatibilidad: 20, coincidencia_req: 15, mantenimiento: 12, talento: 26, memoria: 8, popularidad: 10, tendencia: 5, seguridad: 4 },
    security: { compatibilidad: 22, coincidencia_req: 18, mantenimiento: 18, talento: 10, memoria: 8, popularidad: 5, tendencia: 3, seguridad: 16 },
};

document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initFormControls();
    initHistory();
    window.addEventListener('resize', () => {
        if (STATE.currentView === 'results' && STATE.currentResult) {
            renderCharts(STATE.currentResult);
        }
    });
});

/* ---------------- NAVEGACIÓN MULTI-VISTA ---------------- */
function initNavigation() {
    document.querySelectorAll('[data-nav]').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.preventDefault();
            const target = btn.getAttribute('data-nav');
            switchView(target);
        });
    });

    const hash = window.location.hash.replace('#', '');
    const mapHash = { inicio: 'landing', optimizador: 'optimizer', resultados: 'results', catalogo: 'catalog', historial: 'history' };
    if (mapHash[hash]) {
        switchView(mapHash[hash]);
    }
}

function switchView(viewName) {
    if (viewName === 'results' && !STATE.currentResult) {
        if (STATE.history.length > 0) {
            STATE.currentResult = STATE.history[0];
            renderResults(STATE.currentResult);
        } else {
            showToast('Ejecuta primero una optimización o elige un proyecto del historial.');
            viewName = 'optimizer';
        }
    }

    STATE.currentView = viewName;
    document.querySelectorAll('.view-section').forEach(sec => {
        sec.classList.toggle('active', sec.id === `view-${viewName}`);
    });
    document.querySelectorAll('.nav-btn[data-nav]').forEach(btn => {
        btn.classList.toggle('active', btn.getAttribute('data-nav') === viewName);
    });

    const revHash = { landing: 'inicio', optimizer: 'optimizador', results: 'resultados', catalog: 'catalogo', history: 'historial' };
    if (revHash[viewName]) {
        history.replaceState(null, '', `#${revHash[viewName]}`);
    }

    window.scrollTo({ top: 0, behavior: 'smooth' });

    if (viewName === 'catalog' && !STATE.catalogData) {
        loadCatalog();
    }
    if (viewName === 'results' && STATE.currentResult) {
        requestAnimationFrame(() => renderCharts(STATE.currentResult));
    }
    if (viewName === 'history') {
        renderHistoryView();
    }
}

/* ---------------- CONTROLES DEL FORMULARIO Y PRESETS ---------------- */
function initFormControls() {
    const usrInput = document.getElementById('usuarios_concurrentes');
    const usrRange = document.getElementById('usuarios_range');
    const scaleBadge = document.getElementById('escala_badge');

    const updateScaleLabel = (val) => {
        const n = parseInt(val, 10) || 100;
        if (n < 1000) scaleBadge.textContent = 'Escala MVP / Interna';
        else if (n < 10000) scaleBadge.textContent = 'Crecimiento Comercial';
        else if (n < 50000) scaleBadge.textContent = 'Alta Concurrencia';
        else scaleBadge.textContent = 'Escala Masiva Enterprise';
    };

    if (usrRange && usrInput) {
        // Escala logarítmica cómoda en slider 0..100 -> 100..250,000
        usrRange.addEventListener('input', () => {
            const t = parseFloat(usrRange.value) / 100;
            const mapped = Math.round(100 * Math.pow(2500, t) / 50) * 50 || 100;
            usrInput.value = mapped;
            updateScaleLabel(mapped);
        });
        usrInput.addEventListener('input', () => {
            const v = Math.max(10, parseInt(usrInput.value, 10) || 100);
            const t = Math.log(Math.max(1, v / 100)) / Math.log(2500);
            usrRange.value = Math.max(0, Math.min(100, Math.round(t * 100)));
            updateScaleLabel(v);
        });
    }

    // Sliders de pesos
    document.querySelectorAll('.weight-slider').forEach(slider => {
        slider.addEventListener('input', () => {
            const disp = document.getElementById(`val_${slider.id}`);
            if (disp) disp.textContent = slider.value;
        });
    });

    // Botones de perfil de pesos
    document.querySelectorAll('[data-weight-profile]').forEach(btn => {
        btn.addEventListener('click', () => {
            const prof = WEIGHT_PROFILES[btn.getAttribute('data-weight-profile')];
            if (!prof) return;
            Object.entries(prof).forEach(([k, val]) => {
                const el = document.getElementById(`w_${k}`);
                const disp = document.getElementById(`val_w_${k}`);
                if (el) el.value = val;
                if (disp) disp.textContent = val;
            });
            showToast(`Perfil de pesos aplicado: ${btn.textContent.trim()}`);
        });
    });

    // Tarjetas de Presets
    document.querySelectorAll('[data-preset]').forEach(card => {
        card.addEventListener('click', () => {
            try {
                const preset = JSON.parse(card.getAttribute('data-preset'));
                const runNow = card.getAttribute('data-autorun') === 'true';
                applyPresetToForm(preset);
                if (runNow) {
                    switchView('optimizer');
                    submitOptimization();
                } else {
                    switchView('optimizer');
                    showToast(`Plantilla cargada: ${preset.nombre}`);
                }
            } catch (err) {
                console.error(err);
            }
        });
    });

    const form = document.getElementById('ag-optimizer-form');
    if (form) {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
            submitOptimization();
        });
    }
}

function applyPresetToForm(cfg) {
    const setVal = (id, val) => {
        const el = document.getElementById(id);
        if (el && val !== undefined) el.value = val;
    };

    setVal('nombre_proyecto', cfg.nombre_proyecto || cfg.nombre || 'Proyecto OptaStek');
    setVal('tipo_sistema', cfg.tipo_sistema || 'e-commerce');
    setVal('usuarios_concurrentes', cfg.usuarios_concurrentes || 1000);
    document.getElementById('usuarios_concurrentes')?.dispatchEvent(new Event('input'));

    setVal('generaciones', cfg.generaciones || 50);
    setVal('poblacion', cfg.poblacion || 100);
    if (cfg.prob_cruza !== undefined) setVal('prob_cruza', cfg.prob_cruza);
    if (cfg.prob_mut_ind !== undefined) setVal('prob_mut_ind', cfg.prob_mut_ind);
    if (cfg.prob_mut_gen !== undefined) setVal('prob_mut_gen', cfg.prob_mut_gen);

    const optCheck = document.getElementById('incluir_opcionales');
    if (optCheck && cfg.incluir_opcionales !== undefined) {
        optCheck.checked = Boolean(cfg.incluir_opcionales);
    }

    const reqs = cfg.requerimientos || {};
    ['alta_disponibilidad', 'tiempo_real', 'soporte_offline', 'ssr', 'graphql', 'multitenant', 'typescript', 'autenticacion_oauth'].forEach(k => {
        const cb = document.getElementById(`req_${k}`);
        if (cb) cb.checked = Boolean(reqs[k]);
    });
}

/* ---------------- EJECUCIÓN DEL ALGORITMO GENÉTICO ---------------- */
async function submitOptimization() {
    const overlay = document.getElementById('loading-overlay');
    overlay?.classList.add('active');

    const reqs = {};
    ['alta_disponibilidad', 'tiempo_real', 'soporte_offline', 'ssr', 'graphql', 'multitenant', 'typescript', 'autenticacion_oauth'].forEach(k => {
        reqs[k] = document.getElementById(`req_${k}`)?.checked ? 1 : 0;
    });

    const pesos = {};
    ['compatibilidad', 'coincidencia_req', 'mantenimiento', 'talento', 'memoria', 'popularidad', 'tendencia', 'seguridad'].forEach(k => {
        const el = document.getElementById(`w_${k}`);
        if (el) pesos[k] = parseFloat(el.value) || 0;
    });

    const payload = {
        nombre_proyecto: document.getElementById('nombre_proyecto')?.value.trim() || 'Proyecto OptaStek',
        tipo_sistema: document.getElementById('tipo_sistema')?.value || 'e-commerce',
        usuarios_concurrentes: parseInt(document.getElementById('usuarios_concurrentes')?.value, 10) || 1000,
        generaciones: parseInt(document.getElementById('generaciones')?.value, 10) || 50,
        poblacion: parseInt(document.getElementById('poblacion')?.value, 10) || 100,
        prob_cruza: parseFloat(document.getElementById('prob_cruza')?.value) || 0.75,
        prob_mut_ind: parseFloat(document.getElementById('prob_mut_ind')?.value) || 0.30,
        prob_mut_gen: parseFloat(document.getElementById('prob_mut_gen')?.value) || 0.12,
        incluir_opcionales: document.getElementById('incluir_opcionales')?.checked ?? true,
        requerimientos: reqs,
        pesos: pesos,
    };

    try {
        const resp = await fetch('/api/optimize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
        });
        if (!resp.ok) throw new Error('Error al ejecutar el motor evolutivo');
        const result = await resp.json();

        STATE.currentResult = result;
        STATE.selectedLibTab = 0;
        saveProjectToHistory(result);
        renderResults(result);
        switchView('results');
        showToast(`Stack óptimo generado y guardado en historial (${result.tiempo_ejecucion_ms} ms)`);
    } catch (err) {
        console.error(err);
        showToast('Ocurrió un error al optimizar el proyecto.');
    } finally {
        overlay?.classList.remove('active');
    }
}

/* ---------------- RENDERIZADO DEL DASHBOARD DE RESULTADOS ---------------- */
function renderResults(res) {
    if (!res || !res.top_3 || !res.top_3.length) return;
    const winner = res.top_3[0];
    const m = winner.metrics;
    const cfg = res.config || {};

    document.getElementById('res-title').textContent = res.nombre_proyecto || 'Resultados de Optimización';
    const activeReqs = Object.entries(cfg.requerimientos || {}).filter(([, v]) => v === 1).map(([k]) => formatReqName(k));
    document.getElementById('res-subtitle').textContent =
        `Sistema: ${(cfg.tipo_sistema || '').toUpperCase()} • ${(cfg.usuarios_concurrentes || 0).toLocaleString()} usuarios concurrentes • ` +
        `${cfg.generaciones || 50} generaciones (Población ${cfg.poblacion || 100})` +
        (activeReqs.length ? ` • Reqs: ${activeReqs.join(', ')}` : '');

    // KPIs
    document.getElementById('kpi-fitness').textContent = m.aptitud.toFixed(4);
    document.getElementById('kpi-ram').textContent = `${Math.round(m.ram_servidor_mb).toLocaleString()} MB`;
    document.getElementById('kpi-ram-sub').textContent = `Servidor + BD @ ${(cfg.usuarios_concurrentes || 0).toLocaleString()} usrs`;
    document.getElementById('kpi-heap').textContent = `${Math.round(m.heap_cliente_kb).toLocaleString()} KB`;
    document.getElementById('kpi-conflicts').textContent = m.conflictos_criticos === 0 ? '0 Conflictos' : `${m.conflictos_criticos} Alertas`;
    document.getElementById('kpi-conflicts').style.color = m.conflictos_criticos === 0 ? 'var(--emerald)' : 'var(--amber)';
    document.getElementById('kpi-conv').textContent = `Gen ${res.gen_convergencia || cfg.generaciones}`;
    document.getElementById('kpi-time').textContent = `Tiempo motor: ${res.tiempo_ejecucion_ms} ms`;

    // Blueprint agrupado por capas arquitectónicas
    const blueprintContainer = document.getElementById('winner-blueprint');
    const grupos = ['Frontend', 'Backend', 'Infraestructura', 'Módulos Opcionales'];
    let bpHtml = '';
    grupos.forEach(gName => {
        const items = winner.librerias.filter(l => l.grupo === gName && l.activa);
        if (!items.length) return;
        bpHtml += `
            <div class="layer-group">
                <div class="layer-group-title">${gName} (${items.length})</div>
                <div class="blueprint-grid">
                    ${items.map(item => `
                        <div class="bp-node">
                            <div class="bp-cat">${escapeHtml(item.categoria)}</div>
                            <div class="bp-name">${escapeHtml(item.nombre)}</div>
                            <div class="bp-tags">
                                <span class="pill pill-muted">${escapeHtml(item.lenguaje)}</span>
                                <span class="pill ${item.compatibilidad >= 0.88 ? 'pill-emerald' : 'pill-amber'}">
                                    Compat ${(item.compatibilidad * 100).toFixed(0)}%
                                </span>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
    });
    blueprintContainer.innerHTML = bpHtml;

    // 8 Barras de métricas del ganador
    const metricDefs = [
        ['Compatibilidad', m.compatibilidad],
        ['Match Requerimientos', m.coincidencia_req],
        ['Mantenimiento Activo', m.mantenimiento],
        ['Oferta de Talento', m.talento],
        ['Eficiencia Memoria', m.memoria],
        ['Popularidad', m.popularidad],
        ['Tendencia Futura', m.tendencia],
        ['Índice Seguridad', m.seguridad],
    ];
    document.getElementById('winner-metric-bars').innerHTML = metricDefs.map(([label, val]) => `
        <div class="mbar-item">
            <div class="mbar-top">
                <span>${label}</span>
                <span style="color: var(--primary)">${(val * 100).toFixed(1)}%</span>
            </div>
            <div class="mbar-track">
                <div class="mbar-fill" style="width: ${Math.round(val * 100)}%"></div>
            </div>
        </div>
    `).join('');

    // Tabla Comparativa Top 3
    const t1 = res.top_3[0];
    const t2 = res.top_3[1];
    const t3 = res.top_3[2];
    document.getElementById('th-top1').innerHTML = `1er Lugar <span class="pill pill-emerald">${t1.metrics.aptitud.toFixed(4)}</span>`;
    document.getElementById('th-top2').innerHTML = t2 ? `2do Lugar <span class="pill pill-cyan">${t2.metrics.aptitud.toFixed(4)}</span>` : '2do Lugar';
    document.getElementById('th-top3').innerHTML = t3 ? `3er Lugar <span class="pill pill-coral">${t3.metrics.aptitud.toFixed(4)}</span>` : '3er Lugar';

    let compRows = (res.tabla_comparativa || []).map(row => `
        <tr>
            <td>
                <strong>${escapeHtml(row.categoria)}</strong>
                <div style="font-size:0.73rem; color:var(--text-muted)">${escapeHtml(row.grupo)}</div>
            </td>
            <td style="color:#34d399; font-weight:600">${escapeHtml(row.lugar_1)}</td>
            <td style="color:${row.lugar_2 !== row.lugar_1 ? '#7dd3fc' : 'var(--text-secondary)'}">${escapeHtml(row.lugar_2)}</td>
            <td style="color:${row.lugar_3 !== row.lugar_1 ? '#ff9478' : 'var(--text-secondary)'}">${escapeHtml(row.lugar_3)}</td>
        </tr>
    `).join('');

    // Fila extra de recursos físicos comparados
    compRows += `
        <tr style="background: rgba(255,255,255,0.03)">
            <td><strong>Recursos Estimados (RAM / Cliente)</strong></td>
            <td><span class="pill pill-emerald">${Math.round(t1.metrics.ram_servidor_mb)} MB / ${Math.round(t1.metrics.heap_cliente_kb)} KB</span></td>
            <td>${t2 ? `<span class="pill pill-cyan">${Math.round(t2.metrics.ram_servidor_mb)} MB / ${Math.round(t2.metrics.heap_cliente_kb)} KB</span>` : '-'}</td>
            <td>${t3 ? `<span class="pill pill-coral">${Math.round(t3.metrics.ram_servidor_mb)} MB / ${Math.round(t3.metrics.heap_cliente_kb)} KB</span>` : '-'}</td>
        </tr>
    `;
    document.getElementById('comparative-tbody').innerHTML = compRows;

    // Reporte por librería (con tabs Top 1 / Top 2 / Top 3)
    renderPerLibraryTable(res, STATE.selectedLibTab);

    // Artefacto docker-compose.yml
    const dc = (winner.artefactos && winner.artefactos.docker_compose) || '# Sin artefacto disponible';
    document.getElementById('docker-compose-code').textContent = dc;

    renderCharts(res);
}

function selectLibReportTab(idx) {
    STATE.selectedLibTab = idx;
    document.querySelectorAll('[data-lib-tab]').forEach(btn => {
        btn.classList.toggle('active', parseInt(btn.getAttribute('data-lib-tab'), 10) === idx);
    });
    if (STATE.currentResult) {
        renderPerLibraryTable(STATE.currentResult, idx);
    }
}

function renderPerLibraryTable(res, idx) {
    const target = res.top_3[idx] || res.top_3[0];
    const tbody = document.getElementById('per-lib-tbody');
    if (!target || !tbody) return;

    tbody.innerHTML = target.librerias.map(lib => {
        if (!lib.activa) {
            return `
                <tr style="opacity: 0.55">
                    <td>${escapeHtml(lib.categoria)}</td>
                    <td><em>${escapeHtml(lib.nombre)}</em></td>
                    <td colspan="6"><span class="pill pill-muted">Omitida por parsimonia (ahorro de memoria y complejidad)</span></td>
                </tr>
            `;
        }
        const nameCell = lib.url
            ? `<a href="${escapeHtml(lib.url)}" target="_blank" rel="noopener" style="color:#fff; font-weight:600; text-decoration:underline; text-decoration-color:rgba(255,94,58,0.6)">${escapeHtml(lib.nombre)}</a>`
            : `<strong>${escapeHtml(lib.nombre)}</strong>`;
        const rawStats = [];
        if (lib.estrellas_github > 0) rawStats.push(`★ ${(lib.estrellas_github / 1000).toFixed(1)}k`);
        if (lib.so_usada > 0) rawStats.push(`SO: ${lib.so_usada.toLocaleString()}`);

        return `
            <tr>
                <td>
                    <span style="font-weight:600">${escapeHtml(lib.categoria)}</span>
                    <div style="font-size:0.72rem; color:var(--text-muted)">${escapeHtml(lib.grupo)}</div>
                </td>
                <td>
                    ${nameCell}
                    <div style="font-size:0.73rem; color:var(--text-muted)">${rawStats.join(' • ') || escapeHtml(lib.lenguaje)}</div>
                </td>
                <td>${formatScorePill(lib.popularidad)}</td>
                <td>
                    ${formatScorePill(lib.mantenimiento)}
                    <div style="font-size:0.7rem; color:var(--text-muted); margin-top:2px">Commit: ${escapeHtml(lib.ultimo_commit)}</div>
                </td>
                <td>${formatScorePill(lib.compatibilidad)}</td>
                <td>
                    <span class="pill ${lib.vulnerabilidades === 0 ? 'pill-emerald' : 'pill-amber'}">
                        ${lib.vulnerabilidades === 0 ? '0 CVEs' : `${lib.vulnerabilidades} alerta`}
                    </span>
                </td>
                <td>${formatScorePill(lib.tendencia)}</td>
                <td><span class="pill pill-muted">${escapeHtml(lib.fuente_datos)}</span></td>
            </tr>
        `;
    }).join('');
}

function formatScorePill(val) {
    const pct = (val * 100).toFixed(0) + '%';
    const cls = val >= 0.82 ? 'pill-emerald' : (val >= 0.62 ? 'pill-cyan' : 'pill-amber');
    return `<span class="pill ${cls}">${pct}</span>`;
}

/* ---------------- GRÁFICAS INTERACTIVAS HIDPI CANVAS ---------------- */
function renderCharts(res) {
    drawEvolutionCanvas(document.getElementById('canvas-evolution'), res.historial || [], res.gen_convergencia);
    drawRadarCanvas(document.getElementById('canvas-radar'), res.top_3 || []);
}

function setupHiDPICanvas(canvas) {
    if (!canvas) return null;
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(300, rect.width || 560);
    const h = Math.max(260, rect.height || 340);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
}

function drawEvolutionCanvas(canvas, historial, genConv) {
    const setup = setupHiDPICanvas(canvas);
    if (!setup || !historial.length) return;
    const { ctx, w, h } = setup;

    ctx.clearRect(0, 0, w, h);
    const pad = { top: 28, right: 24, bottom: 42, left: 52 };
    const pw = w - pad.left - pad.right;
    const ph = h - pad.top - pad.bottom;

    const allVals = historial.flatMap(d => [d.mejor_aptitud, d.promedio]);
    const minY = Math.max(0, Math.floor((Math.min(...allVals) - 0.04) * 20) / 20);
    const maxY = Math.min(1.0, Math.ceil((Math.max(...allVals) + 0.03) * 20) / 20);
    const spanY = Math.max(0.05, maxY - minY);

    const xOf = (i) => pad.left + (historial.length <= 1 ? pw / 2 : (i / (historial.length - 1)) * pw);
    const yOf = (v) => pad.top + ph - ((v - minY) / spanY) * ph;

    // Rejilla horizontal
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.14)';
    ctx.lineWidth = 1;
    ctx.font = '11px Inter, sans-serif';
    ctx.fillStyle = '#94a3b8';
    for (let s = 0; s <= 5; s++) {
        const val = minY + (spanY * s) / 5;
        const y = yOf(val);
        ctx.beginPath();
        ctx.moveTo(pad.left, y);
        ctx.lineTo(w - pad.right, y);
        ctx.stroke();
        ctx.fillText(val.toFixed(2), 10, y + 4);
    }

    // Etiquetas eje X
    const stepX = Math.max(1, Math.floor(historial.length / 6));
    historial.forEach((d, idx) => {
        if (idx === 0 || idx === historial.length - 1 || (idx + 1) % stepX === 0) {
            const x = xOf(idx);
            ctx.fillText(`G${d.generacion}`, x - 10, h - 14);
        }
    });

    // Línea de convergencia
    if (genConv && genConv <= historial.length) {
        const cx = xOf(genConv - 1);
        ctx.save();
        ctx.setLineDash([4, 4]);
        ctx.strokeStyle = 'rgba(16, 185, 129, 0.65)';
        ctx.beginPath();
        ctx.moveTo(cx, pad.top);
        ctx.lineTo(cx, h - pad.bottom);
        ctx.stroke();
        ctx.fillStyle = '#34d399';
        ctx.font = '600 10.5px Inter, sans-serif';
        ctx.fillText(`Convergencia G${genConv}`, Math.min(w - 115, cx + 6), pad.top + 12);
        ctx.restore();
    }

    // Área bajo Mejor Aptitud
    const grad = ctx.createLinearGradient(0, pad.top, 0, h - pad.bottom);
    grad.addColorStop(0, 'rgba(255, 94, 58, 0.28)');
    grad.addColorStop(1, 'rgba(255, 94, 58, 0.01)');
    ctx.beginPath();
    ctx.moveTo(xOf(0), h - pad.bottom);
    historial.forEach((d, i) => ctx.lineTo(xOf(i), yOf(d.mejor_aptitud)));
    ctx.lineTo(xOf(historial.length - 1), h - pad.bottom);
    ctx.closePath();
    ctx.fillStyle = grad;
    ctx.fill();

    // Curva Promedio Población
    ctx.save();
    ctx.setLineDash([6, 4]);
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    historial.forEach((d, i) => {
        const x = xOf(i), y = yOf(d.promedio);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.restore();

    // Curva Mejor Aptitud
    ctx.strokeStyle = '#ff5e3a';
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    const pts = [];
    historial.forEach((d, i) => {
        const x = xOf(i), y = yOf(d.mejor_aptitud);
        pts.push({ x, y, d });
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();

    // Leyenda superior
    ctx.font = '600 11.5px Inter, sans-serif';
    ctx.fillStyle = '#ff5e3a';
    ctx.fillRect(pad.left, 8, 12, 4);
    ctx.fillStyle = '#e2e8f0';
    ctx.fillText('Mejor Aptitud', pad.left + 18, 14);

    ctx.fillStyle = '#38bdf8';
    ctx.fillRect(pad.left + 115, 8, 12, 4);
    ctx.fillStyle = '#e2e8f0';
    ctx.fillText('Promedio Población', pad.left + 133, 14);

    // Tooltip interactivo
    const tooltip = document.getElementById('chart-tooltip');
    canvas.onmousemove = (ev) => {
        const r = canvas.getBoundingClientRect();
        const mx = ev.clientX - r.left;
        let closest = null, bestDist = 999;
        pts.forEach(p => {
            const dist = Math.abs(p.x - mx);
            if (dist < bestDist) { bestDist = dist; closest = p; }
        });
        if (closest && bestDist < 28 && tooltip) {
            tooltip.style.display = 'block';
            tooltip.style.left = `${ev.clientX + 14}px`;
            tooltip.style.top = `${ev.clientY - 28}px`;
            tooltip.innerHTML =
                `<strong>Generación ${closest.d.generacion}</strong><br>` +
                `Mejor: <span style="color:#ff7b54">${closest.d.mejor_aptitud.toFixed(4)}</span><br>` +
                `Promedio: <span style="color:#38bdf8">${closest.d.promedio.toFixed(4)}</span>`;
        } else if (tooltip) {
            tooltip.style.display = 'none';
        }
    };
    canvas.onmouseleave = () => { if (tooltip) tooltip.style.display = 'none'; };
}

function drawRadarCanvas(canvas, top3) {
    const setup = setupHiDPICanvas(canvas);
    if (!setup || !top3.length) return;
    const { ctx, w, h } = setup;
    ctx.clearRect(0, 0, w, h);

    const axes = [
        { key: 'compatibilidad', label: 'Compatibilidad' },
        { key: 'popularidad', label: 'Popularidad' },
        { key: 'mantenimiento', label: 'Mantenimiento' },
        { key: 'tendencia', label: 'Tendencia' },
        { key: 'talento', label: 'Talento' },
        { key: 'coincidencia_req', label: 'Requerimientos' },
        { key: 'seguridad', label: 'Seguridad' },
    ];

    const cx = w / 2;
    const cy = h / 2 + 12;
    const radius = Math.min(w, h) * 0.34;
    const n = axes.length;
    const angleOf = (i) => -Math.PI / 2 + (i * 2 * Math.PI) / n;

    // Anillos concéntricos
    ctx.strokeStyle = 'rgba(148, 163, 184, 0.16)';
    ctx.lineWidth = 1;
    for (let ring = 1; ring <= 5; ring++) {
        const rr = (radius * ring) / 5;
        ctx.beginPath();
        for (let i = 0; i < n; i++) {
            const a = angleOf(i);
            const x = cx + rr * Math.cos(a);
            const y = cy + rr * Math.sin(a);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.closePath();
        ctx.stroke();
    }

    // Rayos y etiquetas
    ctx.font = '600 11px Inter, sans-serif';
    ctx.fillStyle = '#cbd5e1';
    axes.forEach((ax, i) => {
        const a = angleOf(i);
        const x = cx + radius * Math.cos(a);
        const y = cy + radius * Math.sin(a);
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(x, y);
        ctx.stroke();

        const lx = cx + (radius + 22) * Math.cos(a);
        const ly = cy + (radius + 18) * Math.sin(a);
        ctx.textAlign = Math.abs(Math.cos(a)) < 0.2 ? 'center' : (Math.cos(a) > 0 ? 'left' : 'right');
        ctx.fillText(ax.label, lx, ly + 4);
    });
    ctx.textAlign = 'left';

    const colors = [
        { stroke: '#ff5e3a', fill: 'rgba(255, 94, 58, 0.20)' },
        { stroke: '#38bdf8', fill: 'rgba(56, 189, 248, 0.14)' },
        { stroke: '#10b981', fill: 'rgba(16, 185, 129, 0.12)' },
    ];

    // Dibujar del 3ro al 1ro para que el 1er lugar quede arriba
    [...top3].reverse().forEach((entry) => {
        const idx = entry.lugar - 1;
        const col = colors[idx % colors.length];
        ctx.beginPath();
        axes.forEach((ax, i) => {
            const val = Math.max(0, Math.min(1, entry.metrics[ax.key] || 0));
            const a = angleOf(i);
            const x = cx + radius * val * Math.cos(a);
            const y = cy + radius * val * Math.sin(a);
            if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.closePath();
        ctx.fillStyle = col.fill;
        ctx.fill();
        ctx.strokeStyle = col.stroke;
        ctx.lineWidth = idx === 0 ? 2.6 : 1.9;
        ctx.stroke();
    });

    // Leyenda superior
    top3.forEach((entry, idx) => {
        const col = colors[idx % colors.length];
        const lx = 14 + idx * 128;
        ctx.fillStyle = col.stroke;
        ctx.fillRect(lx, 8, 11, 11);
        ctx.fillStyle = '#e2e8f0';
        ctx.font = '600 11px Inter, sans-serif';
        ctx.fillText(`Top ${entry.lugar} (${entry.metrics.aptitud.toFixed(3)})`, lx + 16, 18);
    });
}

function downloadCanvasPng(canvasId, filename) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    const link = document.createElement('a');
    link.download = filename;
    link.href = canvas.toDataURL('image/png');
    link.click();
}

/* ---------------- EXPLORADOR DEL CATÁLOGO Y DATASET ---------------- */
async function loadCatalog() {
    try {
        const resp = await fetch('/api/catalog');
        if (!resp.ok) return;
        STATE.catalogData = await resp.json();
        populateCompatibilitySelects(STATE.catalogData.tecnologias);
        renderCatalogTable();

        ['cat-search', 'cat-group-filter', 'cat-sort'].forEach(id => {
            document.getElementById(id)?.addEventListener('input', renderCatalogTable);
        });
    } catch (err) {
        console.error(err);
    }
}

function populateCompatibilitySelects(tecs) {
    const selA = document.getElementById('compat-sel-a');
    const selB = document.getElementById('compat-sel-b');
    if (!selA || !selB) return;

    const optsHtml = tecs.map(t =>
        `<option value="${t.categoria_idx}:${t.id_gen}">[${escapeHtml(t.categoria)}] ${escapeHtml(t.nombre)}</option>`
    ).join('');
    selA.innerHTML = optsHtml;
    selB.innerHTML = optsHtml;

    // Seleccionar por defecto React y Zustand o Backend para demostración inmediata
    if (tecs.length > 20) selB.selectedIndex = 12;

    const triggerTest = () => evaluatePairCompatibility();
    selA.addEventListener('change', triggerTest);
    selB.addEventListener('change', triggerTest);
    document.getElementById('btn-test-compat')?.addEventListener('click', triggerTest);
    triggerTest();
}

async function evaluatePairCompatibility() {
    const selA = document.getElementById('compat-sel-a');
    const selB = document.getElementById('compat-sel-b');
    const out = document.getElementById('compat-result');
    if (!selA || !selB || !out) return;

    const [catA, idA] = selA.value.split(':');
    const [catB, idB] = selB.value.split(':');
    try {
        const resp = await fetch(`/api/compatibility?cat_a=${catA}&id_a=${idA}&cat_b=${catB}&id_b=${idB}`);
        const data = await resp.json();
        const pct = Math.round(data.score * 100);
        const cls = data.score >= 0.88 ? 'pill-emerald' : (data.score >= 0.65 ? 'pill-cyan' : 'pill-danger');
        out.innerHTML = `
            <div>
                <div style="font-size:0.82rem; color:var(--text-muted)">Diagnóstico de Interoperabilidad</div>
                <div style="font-size:1.05rem; font-weight:700; margin-top:2px">
                    ${escapeHtml(data.tec_a)} <span style="color:var(--primary)">↔</span> ${escapeHtml(data.tec_b)}
                </div>
            </div>
            <div style="display:flex; align-items:center; gap:0.8rem">
                <span class="pill ${cls}" style="font-size:0.86rem; padding:0.3rem 0.8rem">${escapeHtml(data.nivel)}</span>
                <span style="font-size:1.5rem; font-weight:800; color:#fff">${pct}%</span>
            </div>
        `;
    } catch (e) {
        console.error(e);
    }
}

function renderCatalogTable() {
    if (!STATE.catalogData) return;
    const q = (document.getElementById('cat-search')?.value || '').toLowerCase().trim();
    const grp = document.getElementById('cat-group-filter')?.value || 'ALL';
    const sortBy = document.getElementById('cat-sort')?.value || 'popularidad';

    let items = STATE.catalogData.tecnologias.filter(t => {
        if (grp !== 'ALL' && t.grupo !== grp) return false;
        if (q && !(t.nombre.toLowerCase().includes(q) || t.categoria.toLowerCase().includes(q) || t.lenguaje.toLowerCase().includes(q))) {
            return false;
        }
        return true;
    });

    items.sort((a, b) => {
        if (sortBy === 'ram_asc') return (a.ram_idle_mb + a.heap_idle_kb / 10) - (b.ram_idle_mb + b.heap_idle_kb / 10);
        return (b[sortBy] || 0) - (a[sortBy] || 0);
    });

    document.getElementById('cat-count-label').textContent = `${items.length} tecnologías mostradas`;
    document.getElementById('catalog-tbody').innerHTML = items.map(t => `
        <tr>
            <td>
                <strong>${escapeHtml(t.nombre)}</strong>
                <div style="font-size:0.74rem; color:var(--text-muted)">${escapeHtml(t.lenguaje)}</div>
            </td>
            <td>
                <span>${escapeHtml(t.categoria)}</span>
                <div style="font-size:0.72rem; color:var(--secondary)">${escapeHtml(t.grupo)}</div>
            </td>
            <td>${formatScorePill(t.popularidad)}</td>
            <td>${formatScorePill(t.mantenimiento)}</td>
            <td>${formatScorePill(t.talento)}</td>
            <td>${formatScorePill(t.tendencia)}</td>
            <td style="font-size:0.8rem; color:var(--text-secondary)">
                ${t.estrellas_github > 0 ? `★ ${t.estrellas_github.toLocaleString()}` : ''}
                ${t.estrellas_github > 0 && t.so_usada > 0 ? ' • ' : ''}
                ${t.so_usada > 0 ? `SO: ${t.so_usada.toLocaleString()}` : (t.estrellas_github === 0 ? '-' : '')}
            </td>
            <td style="font-size:0.8rem; color:var(--text-muted)">
                ${t.ram_idle_mb > 0 ? `${t.ram_idle_mb} MB RAM` : `${t.heap_idle_kb} KB Heap`}
            </td>
            <td><span class="pill pill-muted">${escapeHtml(t.fuente_datos)}</span></td>
        </tr>
    `).join('');
}

/* ---------------- HISTORIAL PERSISTENTE EN LOCALSTORAGE & COMPARADOR ---------------- */
async function initHistory() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        STATE.history = raw ? JSON.parse(raw) : [];
    } catch (e) {
        STATE.history = [];
    }

    updateHistoryBadge();

    // Si es la primera sesión y no hay proyectos guardados, precargar 2 proyectos reales de demostración
    if (STATE.history.length === 0 && !localStorage.getItem(SEEDED_KEY)) {
        try {
            const resp = await fetch('/api/examples');
            if (resp.ok) {
                const examples = await resp.json();
                if (Array.isArray(examples) && examples.length > 0) {
                    STATE.history = examples;
                    persistHistory();
                    localStorage.setItem(SEEDED_KEY, '1');
                }
            }
        } catch (err) {
            console.warn('No se pudieron precargar ejemplos iniciales:', err);
        }
    }
}

function persistHistory() {
    try {
        if (STATE.history.length > MAX_HISTORY) {
            STATE.history = STATE.history.slice(0, MAX_HISTORY);
        }
        localStorage.setItem(STORAGE_KEY, JSON.stringify(STATE.history));
        localStorage.setItem(SEEDED_KEY, '1');
    } catch (err) {
        console.error('Error guardando en localStorage:', err);
    }
    updateHistoryBadge();
}

function saveProjectToHistory(result) {
    STATE.history = [result, ...STATE.history.filter(p => p.id !== result.id)];
    persistHistory();
}

function updateHistoryBadge() {
    const badge = document.getElementById('history-count-badge');
    if (badge) badge.textContent = STATE.history.length;
}

function renderHistoryView() {
    const container = document.getElementById('history-cards-container');
    if (!container) return;

    if (STATE.history.length === 0) {
        container.innerHTML = `
            <div class="panel-card" style="grid-column: 1 / -1; text-align:center; padding:3rem">
                <h3>No hay proyectos guardados en el historial</h3>
                <p style="margin: 0.6rem 0 1.4rem">Cada vez que ejecutes el optimizador, tus arquitecturas quedarán guardadas automáticamente en tu navegador (localStorage).</p>
                <button class="btn btn-primary" onclick="switchView('optimizer')">Crear Primer Proyecto</button>
            </div>
        `;
        renderComparisonPanel();
        return;
    }

    container.innerHTML = STATE.history.map(proj => {
        const w = proj.top_3 && proj.top_3[0];
        const m = w ? w.metrics : { aptitud: 0, ram_servidor_mb: 0, heap_cliente_kb: 0 };
        const cfg = proj.config || {};
        const corePreview = w
            ? [0, 5, 10, 11].map(ci => {
                const found = w.librerias.find(l => l.categoria_idx === ci);
                return found ? found.nombre : null;
            }).filter(Boolean)
            : [];
        const isSelected = STATE.compareIds.includes(proj.id);

        return `
            <div class="history-card ${isSelected ? 'selected-compare' : ''}">
                <div>
                    <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.5rem">
                        <div>
                            <h3 style="margin-bottom:0.15rem">${escapeHtml(proj.nombre_proyecto)}</h3>
                            <span style="font-size:0.76rem; color:var(--text-muted)">
                                ${escapeHtml(proj.fecha || '')} • ${(cfg.tipo_sistema || '').toUpperCase()} • ${(cfg.usuarios_concurrentes || 0).toLocaleString()} usrs
                            </span>
                        </div>
                        <span class="pill pill-emerald" style="font-size:0.84rem">${m.aptitud.toFixed(4)}</span>
                    </div>

                    <div class="history-stack-preview">
                        ${corePreview.map(name => `<span class="pill pill-muted">${escapeHtml(name)}</span>`).join('')}
                    </div>

                    <div style="font-size:0.78rem; color:var(--text-muted); margin-top:0.75rem">
                        RAM Est.: <strong style="color:var(--text-secondary)">${Math.round(m.ram_servidor_mb)} MB</strong> •
                        Heap Cliente: <strong style="color:var(--text-secondary)">${Math.round(m.heap_cliente_kb)} KB</strong>
                    </div>
                </div>

                <div style="display:flex; gap:0.45rem; flex-wrap:wrap; padding-top:0.75rem; border-top:1px solid var(--border)">
                    <button class="btn btn-primary btn-sm" onclick="openSavedProject('${proj.id}')">Ver Dashboard</button>
                    <button class="btn btn-secondary btn-sm" onclick="cloneSavedProjectToForm('${proj.id}')">Reconfigurar</button>
                    <button class="btn btn-ghost btn-sm" onclick="toggleCompareProject('${proj.id}')">
                        ${isSelected ? '✓ Comparando' : 'Comparar'}
                    </button>
                    <button class="btn btn-danger btn-sm" onclick="deleteSavedProject('${proj.id}')">✕</button>
                </div>
            </div>
        `;
    }).join('');

    renderComparisonPanel();
}

function openSavedProject(id) {
    const found = STATE.history.find(p => p.id === id);
    if (!found) return;
    STATE.currentResult = found;
    STATE.selectedLibTab = 0;
    renderResults(found);
    switchView('results');
}

function cloneSavedProjectToForm(id) {
    const found = STATE.history.find(p => p.id === id);
    if (!found || !found.config) return;
    applyPresetToForm(found.config);
    switchView('optimizer');
    showToast(`Configuración cargada desde "${found.nombre_proyecto}"`);
}

function deleteSavedProject(id) {
    STATE.history = STATE.history.filter(p => p.id !== id);
    STATE.compareIds = STATE.compareIds.filter(cid => cid !== id);
    persistHistory();
    renderHistoryView();
    showToast('Proyecto eliminado del historial');
}

function clearAllHistory() {
    STATE.history = [];
    STATE.compareIds = [];
    persistHistory();
    renderHistoryView();
    showToast('Historial local vaciado');
}

function toggleCompareProject(id) {
    if (STATE.compareIds.includes(id)) {
        STATE.compareIds = STATE.compareIds.filter(x => x !== id);
    } else {
        if (STATE.compareIds.length >= 2) {
            STATE.compareIds.shift();
        }
        STATE.compareIds.push(id);
    }
    renderHistoryView();
}

function renderComparisonPanel() {
    const box = document.getElementById('scenario-comparator-box');
    if (!box) return;

    if (STATE.compareIds.length < 2) {
        box.innerHTML = `
            <p style="color:var(--text-muted); font-size:0.9rem">
                Selecciona <strong>2 proyectos</strong> de las tarjetas superiores con el botón <em>"Comparar"</em>
                para contrastar cómo cambian las decisiones arquitectónicas, la aptitud y el consumo de recursos entre escenarios.
            </p>
        `;
        return;
    }

    const pA = STATE.history.find(p => p.id === STATE.compareIds[0]);
    const pB = STATE.history.find(p => p.id === STATE.compareIds[1]);
    if (!pA || !pB) return;

    const wA = pA.top_3[0], wB = pB.top_3[0];
    const maxLen = Math.max(wA.librerias.length, wB.librerias.length);
    let rows = '';
    for (let i = 0; i < maxLen; i++) {
        const lA = wA.librerias[i];
        const lB = wB.librerias[i];
        if (!lA && !lB) continue;
        const cat = (lA || lB).categoria;
        const nA = lA ? lA.nombre : '-';
        const nB = lB ? lB.nombre : '-';
        const diff = nA !== nB;
        rows += `
            <tr>
                <td><strong>${escapeHtml(cat)}</strong></td>
                <td style="color:${diff ? '#7dd3fc' : 'var(--text-secondary)'}">${escapeHtml(nA)}</td>
                <td style="color:${diff ? '#ff9478' : 'var(--text-secondary)'}">${escapeHtml(nB)}</td>
            </tr>
        `;
    }

    box.innerHTML = `
        <div class="table-scroll">
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Dimensión / Capa</th>
                        <th>${escapeHtml(pA.nombre_proyecto)} (${(pA.config?.tipo_sistema || '').toUpperCase()})</th>
                        <th>${escapeHtml(pB.nombre_proyecto)} (${(pB.config?.tipo_sistema || '').toUpperCase()})</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>Aptitud Global</strong></td>
                        <td><span class="pill pill-cyan">${wA.metrics.aptitud.toFixed(4)}</span></td>
                        <td><span class="pill pill-coral">${wB.metrics.aptitud.toFixed(4)}</span></td>
                    </tr>
                    <tr>
                        <td><strong>Escala / Concurrencia</strong></td>
                        <td>${(pA.config?.usuarios_concurrentes || 0).toLocaleString()} usuarios</td>
                        <td>${(pB.config?.usuarios_concurrentes || 0).toLocaleString()} usuarios</td>
                    </tr>
                    <tr>
                        <td><strong>RAM Servidor + BD / Heap Cliente</strong></td>
                        <td>${Math.round(wA.metrics.ram_servidor_mb)} MB / ${Math.round(wA.metrics.heap_cliente_kb)} KB</td>
                        <td>${Math.round(wB.metrics.ram_servidor_mb)} MB / ${Math.round(wB.metrics.heap_cliente_kb)} KB</td>
                    </tr>
                    ${rows}
                </tbody>
            </table>
        </div>
    `;
}

/* ---------------- EXPORTACIÓN Y UTILIDADES ---------------- */
function copyDockerCompose() {
    const text = document.getElementById('docker-compose-code')?.textContent || '';
    navigator.clipboard?.writeText(text);
    showToast('docker-compose.yml copiado al portapapeles');
}

function exportCurrentResultMarkdown() {
    const res = STATE.currentResult;
    if (!res) return;
    const w = res.top_3[0];
    const md = (w.artefactos && w.artefactos.markdown) || `# ${res.nombre_proyecto}`;
    downloadBlob(md, `${w.artefactos?.slug || 'stack'}-reporte.md`, 'text/markdown;charset=utf-8');
}

function exportCurrentResultJson() {
    if (!STATE.currentResult) return;
    downloadBlob(JSON.stringify(STATE.currentResult, null, 2), `optastek-${STATE.currentResult.id}.json`, 'application/json');
}

function exportHistoryJson() {
    downloadBlob(JSON.stringify(STATE.history, null, 2), 'optastek-historial.json', 'application/json');
}

function importHistoryJson(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
        try {
            const parsed = JSON.parse(reader.result);
            if (Array.isArray(parsed)) {
                const existingIds = new Set(STATE.history.map(p => p.id));
                parsed.forEach(item => {
                    if (item && item.id && item.top_3 && !existingIds.has(item.id)) {
                        STATE.history.push(item);
                    }
                });
                persistHistory();
                renderHistoryView();
                showToast('Historial importado correctamente');
            }
        } catch (err) {
            showToast('Archivo JSON no válido');
        }
    };
    reader.readAsText(file);
}

function downloadBlob(content, filename, mime) {
    const blob = new Blob([content], { type: mime });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
}

function formatReqName(k) {
    const names = {
        alta_disponibilidad: 'Alta Disponibilidad',
        tiempo_real: 'Tiempo Real',
        soporte_offline: 'Offline',
        ssr: 'SSR',
        graphql: 'GraphQL',
        multitenant: 'Multitenant',
        typescript: 'TypeScript',
        autenticacion_oauth: 'OAuth2/SSO',
    };
    return names[k] || k;
}

function escapeHtml(str) {
    return String(str ?? '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

let toastTimer = null;
function showToast(msg) {
    const el = document.getElementById('toast-msg');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 3200);
}
