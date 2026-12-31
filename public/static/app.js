/**
 * OptaStek Studio v2.5 — Interactive Architecture Workspace
 * Gestiona App Shell, logotipos SVG con respaldo automático, escaparate topológico en vivo,
 * selector visual de dominios, podio Top 3, inspector lateral, paleta Ctrl+K e historial localStorage.
 */

const STORAGE_KEY = 'optastek_projects_v2';
const LEGACY_STORAGE_KEY = 'optastek_projects_v1';
const SEEDED_KEY = 'optastek_seeded_v2';
const MAX_HISTORY = 25;

const VIEW_TITLES = {
    landing: 'Inicio',
    optimizer: 'Optimizador',
    results: 'Resultados',
    catalog: 'Catálogo & Matriz de Compatibilidad',
    history: 'Historial & Comparador de Escenarios',
};

const DOMAIN_SVGS = {
    'e-commerce': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
    'saas': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/></svg>',
    'erp': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="16" height="20" x="4" y="2" rx="2"/><path d="M9 22v-4h6v4"/><path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/><path d="M12 10h.01"/><path d="M12 14h.01"/><path d="M16 10h.01"/><path d="M16 14h.01"/><path d="M8 10h.01"/><path d="M8 14h.01"/></svg>',
    'fintech': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/><path d="m9 12 2 2 4-4"/></svg>',
    'dashboard': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" x2="18" y1="20" y2="10"/><line x1="12" x2="12" y1="20" y2="4"/><line x1="6" x2="6" y1="20" y2="14"/></svg>',
    'marketplace': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 2a14.5 14.5 0 0 0 0 20 14.5 14.5 0 0 0 0-20"/><path d="M2 12h20"/></svg>',
    'red_social': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    'crm': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="20" height="14" x="2" y="7" rx="2"/><path d="M16 21V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v16"/></svg>',
    'blog': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><line x1="16" x2="8" y1="13" y2="13"/><line x1="16" x2="8" y1="17" y2="17"/></svg>',
    'productividad': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="9 11 12 14 22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/></svg>',
    'educativo': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>',
    'tickets': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="4"/><line x1="4.93" x2="9.17" y1="4.93" y2="9.17"/><line x1="14.83" x2="19.07" y1="14.83" y2="19.07"/><line x1="14.83" x2="19.07" y1="9.17" y2="4.93"/><line x1="4.93" x2="9.17" y1="19.07" y2="14.83"/></svg>',
    'movil': '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/></svg>',
};

const HERO_SHOWCASES = [
    {
        slug: 'cromosoma://ecommerce-edge.ag',
        fitness: 'Fit 0.8942 • 0 Conflictos',
        nodes: [
            { cat_idx: 0, id_gen: 2, nombre: 'Next.js', capa: 'Frontend SSR', icono_url: 'https://cdn.simpleicons.org/nextdotjs/FFFFFF', color_marca: '#F8FAFC', meta: '138.8k ★ • SSR + Edge', edge: 'Sinergia 99% • App Router + Hydrate' },
            { cat_idx: 5, id_gen: 3, nombre: 'Fastify (Node.js)', capa: 'Motor API', icono_url: 'https://cdn.simpleicons.org/fastify/FFFFFF', color_marca: '#38BDF8', meta: '55 MB base • Baja latencia', edge: 'Sinergia 98% • Pool Tipado Drizzle' },
            { cat_idx: 10, id_gen: 1, nombre: 'PostgreSQL', capa: 'Persistencia ACID', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/postgresql/postgresql-original.svg', color_marca: '#336791', meta: '14,529 devs SO • #1 Admirada', edge: 'Sinergia 97% • Réplicas Multi-AZ' },
            { cat_idx: 11, id_gen: 1, nombre: 'Amazon Web Services (AWS)', capa: 'Cloud Infra', icono_url: '/static/aws.svg', color_marca: '#FF9900', meta: '10,618 devs SO • SLA 99.99%' },
        ],
    },
    {
        slug: 'cromosoma://fintech-core-ha.ag',
        fitness: 'Fit 0.8895 • 0 Conflictos',
        nodes: [
            { cat_idx: 0, id_gen: 5, nombre: 'Angular', capa: 'Frontend Enterprise', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/angular/angular-original.svg', color_marca: '#DD0031', meta: '100k ★ • Tipado Estricto', edge: 'Sinergia 98% • Contratos REST/OIDC' },
            { cat_idx: 5, id_gen: 7, nombre: 'Spring Boot (Java)', capa: 'Core Transaccional', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/spring/spring-original.svg', color_marca: '#6DB33F', meta: 'JVM 21 • Seguridad Bancaria', edge: 'Sinergia 100% • Hibernate JPA Nativo' },
            { cat_idx: 10, id_gen: 1, nombre: 'PostgreSQL', capa: 'Ledger Relacional', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/postgresql/postgresql-original.svg', color_marca: '#336791', meta: 'Aislamiento Multitenant', edge: 'Sinergia 96% • Clúster Gestionado' },
            { cat_idx: 11, id_gen: 3, nombre: 'Microsoft Azure', capa: 'Cloud Enterprise', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/azure/azure-original.svg', color_marca: '#0078D4', meta: '6,447 devs SO • IAM Federado' },
        ],
    },
    {
        slug: 'cromosoma://analytics-realtime.ag',
        fitness: 'Fit 0.8918 • 0 Conflictos',
        nodes: [
            { cat_idx: 0, id_gen: 1, nombre: 'React', capa: 'UI Reactiva', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/react/react-original.svg', color_marca: '#61DAFB', meta: '244.4k ★ • #1 Ecosistema', edge: 'Sinergia 96% • WebSockets + Async' },
            { cat_idx: 5, id_gen: 4, nombre: 'FastAPI (Python)', capa: 'API Asíncrona', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/fastapi/fastapi-original.svg', color_marca: '#009688', meta: 'Pydantic v2 • Alto Throughput', edge: 'Sinergia 99% • SQLAlchemy + Realtime' },
            { cat_idx: 10, id_gen: 4, nombre: 'Supabase (PostgreSQL + Realtime)', capa: 'Datos & Eventos', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/supabase/supabase-original.svg', color_marca: '#3ECF8E', meta: 'Postgres + CDC Streaming', edge: 'Sinergia 95% • Cloud Nativo' },
            { cat_idx: 11, id_gen: 2, nombre: 'Google Cloud Platform (GCP)', capa: 'Cloud & Data', icono_url: 'https://cdn.jsdelivr.net/gh/devicons/devicon@latest/icons/googlecloud/googlecloud-original.svg', color_marca: '#4285F4', meta: '6,015 devs SO • Cloud Run' },
        ],
    },
];

const ICON_CLOSE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg>';

const WEIGHT_PROFILES = {
    balanced: { compatibilidad: 22, coincidencia_req: 18, mantenimiento: 14, talento: 14, memoria: 12, popularidad: 7, tendencia: 6, seguridad: 7 },
    low_ram: { compatibilidad: 20, coincidencia_req: 16, mantenimiento: 12, talento: 10, memoria: 28, popularidad: 4, tendencia: 5, seguridad: 5 },
    talent: { compatibilidad: 20, coincidencia_req: 15, mantenimiento: 12, talento: 26, memoria: 8, popularidad: 10, tendencia: 5, seguridad: 4 },
    security: { compatibilidad: 22, coincidencia_req: 18, mantenimiento: 18, talento: 10, memoria: 8, popularidad: 5, tendencia: 3, seguridad: 16 },
};

const STATE = {
    currentView: 'landing',
    currentResult: null,
    selectedPodiumIdx: 0,
    selectedLibTab: 0,
    heroShowcaseIdx: 0,
    catalogData: null,
    catalogIndexByKey: {},
    history: [],
    compareIds: [],
    cmdkItems: [],
    cmdkFocusIdx: 0,
    lastFocusedElement: null,
};

document.addEventListener('DOMContentLoaded', async () => {
    injectDomainIcons();
    renderHeroShowcase();

    initFormControls();
    initGlobalShortcuts();
    // Precargar catálogo en segundo plano para inspector instantáneo y Ctrl+K
    loadCatalog();
    const ready = initHistory();
    initNavigation(ready);

    window.addEventListener('resize', () => {
        if (STATE.currentView === 'results' && STATE.currentResult) {
            renderCharts(STATE.currentResult);
        }
    });
});

/* ---------------- UTILIDADES VISUALES Y LOGOTIPOS ---------------- */
function normalizeText(str) {
    return String(str ?? '')
        .normalize('NFD')
        .replace(/[\u0300-\u036f]/g, '')
        .toLowerCase()
        .trim();
}

function getTechMonogram(nombre) {
    const clean = String(nombre || 'OS').replace(/[^a-zA-Z0-9+#. ]/g, '').trim();
    const parts = clean.split(/\s+/);
    if (parts.length >= 2) {
        return (parts[0][0] + parts[1][0]).toUpperCase();
    }
    return clean.slice(0, 2).toUpperCase();
}

function renderTechLogoHtml(item, sizeClass = '') {
    const url = item?.icono_url || '';
    const brand = item?.color_marca || '#38bdf8';
    const mono = escapeHtml(getTechMonogram(item?.nombre));
    const fallbackCls = url ? '' : 'is-fallback';
    const imgTag = url
        ? `<img class="tech-logo-img" src="${escapeHtml(url)}" alt="" loading="lazy" decoding="async" onerror="this.parentElement.classList.add('is-fallback')">`
        : '';
    return `
        <span class="tech-logo-wrap ${sizeClass} ${fallbackCls}" style="--brand: ${escapeHtml(brand)}" aria-hidden="true">
            ${imgTag}
            <span class="tech-logo-fallback">${mono}</span>
        </span>
    `;
}

function injectDomainIcons() {
    document.querySelectorAll('[data-domain-icon]').forEach(el => {
        const key = el.getAttribute('data-domain-icon');
        el.innerHTML = DOMAIN_SVGS[key] || DOMAIN_SVGS['saas'];
    });
}

/* ---------------- ESCAPARATE TOPOLÓGICO DEL HERO ---------------- */
function renderHeroShowcase() {
    const stage = HERO_SHOWCASES[STATE.heroShowcaseIdx % HERO_SHOWCASES.length];
    const container = document.getElementById('hero-topology-nodes');
    const slugEl = document.getElementById('hero-showcase-slug');
    const fitEl = document.getElementById('hero-showcase-fitness');
    if (!container) return;

    if (slugEl) slugEl.textContent = stage.slug;
    if (fitEl) fitEl.textContent = stage.fitness;

    container.innerHTML = stage.nodes.map(n => `
        <div>
            <button type="button" class="topo-node-row" aria-label="Inspeccionar ${escapeHtml(n.nombre)}" onclick="openTechInspector(${n.cat_idx}, ${n.id_gen})">
                <span class="topo-node-left">
                    ${renderTechLogoHtml(n)}
                    <span style="min-width:0">
                        <span style="display:block; font-size:0.68rem; color:var(--text-muted); text-transform:uppercase; font-weight:700; letter-spacing:0.05em">${escapeHtml(n.capa)}</span>
                        <span style="display:block; font-size:0.92rem; font-weight:700; color:var(--text-main); white-space:nowrap; overflow:hidden; text-overflow:ellipsis">${escapeHtml(n.nombre)}</span>
                    </span>
                </span>
                <span class="pill pill-muted mono" style="font-size:0.68rem">${escapeHtml(n.meta)}</span>
            </button>
            ${n.edge ? `<div class="topo-connector"><span>⇣</span><span>${escapeHtml(n.edge)}</span></div>` : ''}
        </div>
    `).join('');
}

function cycleHeroShowcase() {
    STATE.heroShowcaseIdx = (STATE.heroShowcaseIdx + 1) % HERO_SHOWCASES.length;
    renderHeroShowcase();
}

/* ---------------- NAVEGACIÓN APP SHELL ---------------- */
async function switchView(viewName) {
    const request = ++pendingNavigation;
    if (viewName === 'results' && !STATE.currentResult && !STATE.history.length) {
        await historyReady;
        if (request !== pendingNavigation) return;
    }
    if (viewName === 'results' && !STATE.currentResult) {
        if (STATE.history.length > 0) {
            STATE.currentResult = STATE.history[0];
            STATE.selectedPodiumIdx = 0;
            renderResults(STATE.currentResult);
        } else {
            showToast('Ejecuta primero una optimización para visualizar el Blueprint.');
            viewName = 'optimizer';
        }
    }

    STATE.currentView = viewName;
    document.querySelectorAll('.view-section').forEach(sec => {
        sec.classList.toggle('active', sec.id === `view-${viewName}`);
    });
    document.querySelectorAll('.nav-btn[data-nav]').forEach(btn => {
        if (btn.dataset.nav === viewName) btn.setAttribute('aria-current', 'page');
        else btn.removeAttribute('aria-current');
    });

    showRoute(viewName);

    if (viewName === 'catalog' && STATE.catalogData) {
        renderCatalogTable();
    }
    if (viewName === 'results' && STATE.currentResult) {
        requestAnimationFrame(() => renderCharts(STATE.currentResult));
    }
    if (viewName === 'history') {
        renderHistoryView();
    }
}

function initFormControls() {
    const usrInput = document.getElementById('usuarios_concurrentes');
    const usrRange = document.getElementById('usuarios_range');
    const scaleBadge = document.getElementById('escala_badge');
    const selectTipo = document.getElementById('tipo_sistema');

    document.querySelectorAll("select:not(:empty)").forEach(enhanceSelect);
    selectTipo.addEventListener('change', updateLiveConfigSummary);

    const updateScaleLabel = (val) => {
        const n = parseInt(val, 10) || 100;
        if (!scaleBadge) return;
        if (n < 1000) scaleBadge.textContent = 'Escala MVP / Interna';
        else if (n < 10000) scaleBadge.textContent = 'Crecimiento Comercial';
        else if (n < 50000) scaleBadge.textContent = 'Alta Concurrencia';
        else scaleBadge.textContent = 'Escala Masiva Enterprise';
    };

    if (usrRange && usrInput) {
        usrRange.addEventListener('input', () => {
            const t = parseFloat(usrRange.value) / 100;
            const mapped = Math.round((100 * Math.pow(2500, t)) / 50) * 50 || 100;
            usrInput.value = mapped;
            updateScaleLabel(mapped);
            updateLiveConfigSummary();
        });
        usrInput.addEventListener('input', () => {
            const v = Math.max(10, parseInt(usrInput.value, 10) || 100);
            const t = Math.log(Math.max(1, v / 100)) / Math.log(2500);
            usrRange.value = Math.max(0, Math.min(100, Math.round(t * 100)));
            updateScaleLabel(v);
            updateLiveConfigSummary();
        });
    }

    document.querySelectorAll('#ag-optimizer-form input[type="checkbox"]').forEach(cb => {
        cb.addEventListener('change', updateLiveConfigSummary);
    });

    document.querySelectorAll('.weight-slider').forEach(slider => {
        slider.addEventListener('input', () => {
            const disp = document.getElementById(`val_${slider.id}`);
            if (disp) disp.textContent = slider.value;
        });
    });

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
            showToast(`Prioridades aplicadas: ${btn.textContent.trim()}`);
        });
    });

    document.querySelectorAll('[data-preset]').forEach(card => {
        card.addEventListener('click', () => {
            try {
                const preset = JSON.parse(card.getAttribute('data-preset'));
                const runNow = card.getAttribute('data-autorun') === 'true';
                document.getElementById('templates').open = false;
                applyPresetToForm(preset);
                if (runNow) {
                    switchView('optimizer');
                    submitOptimization();
                } else {
                    switchView('optimizer');
                    showToast(`Plantilla aplicada: ${preset.nombre}`);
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

    updateLiveConfigSummary();
}

function updateLiveConfigSummary() {
    const el = document.getElementById('live-config-summary');
    if (!el) return;
    const dom = (document.getElementById('tipo_sistema')?.value || 'e-commerce').toUpperCase();
    const usrs = (parseInt(document.getElementById('usuarios_concurrentes')?.value, 10) || 1000).toLocaleString('es-MX');
    const genes = document.getElementById('incluir_opcionales')?.checked ? 16 : 12;
    const reqKeys = ['alta_disponibilidad', 'tiempo_real', 'soporte_offline', 'ssr', 'graphql', 'multitenant', 'typescript', 'autenticacion_oauth'];
    const activeReqs = reqKeys.filter(k => document.getElementById(`req_${k}`)?.checked).length;
    el.textContent = `${dom} · ${usrs} usuarios · ${genes} capas · ${activeReqs} requisitos activos`;
}

function applyPresetToForm(cfg) {
    const setVal = (id, val) => {
        const el = document.getElementById(id);
        if (el && val !== undefined) el.value = val;
    };

    setVal('nombre_proyecto', cfg.nombre_proyecto || cfg.nombre || 'Proyecto OptaStek');
    document.getElementById('tipo_sistema').value = cfg.tipo_sistema || 'e-commerce';
    document.getElementById('tipo_sistema').dispatchEvent(new Event('sync'));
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

    updateLiveConfigSummary();
}

/* ---------------- EJECUCIÓN ASÍNCRONA DEL AG ---------------- */
async function submitOptimization() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay?.classList.contains('active')) return;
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
        STATE.selectedPodiumIdx = 0;
        STATE.selectedLibTab = 0;
        saveProjectToHistory(result);
        renderResults(result);
        switchView('results');
        showToast(`Arquitectura óptima evolucionada en ${result.tiempo_ejecucion_ms} ms`);
    } catch (err) {
        console.error(err);
        showToast('No fue posible completar la optimización.');
    } finally {
        overlay?.classList.remove('active');
    }
}

/* ---------------- DASHBOARD DE RESULTADOS Y PODIO TOPOLÓGICO ---------------- */
function renderResults(res) {
    if (!res || !res.top_3 || !res.top_3.length) return;
    updateResultLink();
    const cfg = res.config || {};

    document.getElementById('res-title').textContent = res.nombre_proyecto || 'Resultados de Optimización';
    const datePill = document.getElementById('res-date-pill');
    if (datePill) datePill.textContent = res.fecha || '';

    const activeReqs = Object.entries(cfg.requerimientos || {}).filter(([, v]) => v === 1).map(([k]) => formatReqName(k));
    document.getElementById('res-subtitle').textContent =
        `Dominio: ${(cfg.tipo_sistema || '').toUpperCase()} • ${(cfg.usuarios_concurrentes || 0).toLocaleString('es-MX')} usuarios concurrentes • ` +
        `${cfg.generaciones || 50} generaciones (Población ${cfg.poblacion || 100})` +
        (activeReqs.length ? ` • Requerimientos: ${activeReqs.join(', ')}` : '');

    document.getElementById('kpi-conv').textContent = `Gen ${res.gen_convergencia || cfg.generaciones}`;
    document.getElementById('kpi-time').textContent = `Motor AG: ${res.tiempo_ejecucion_ms} ms`;

    // Renderizar arquitectura activa del podio (#1 por defecto)
    renderPodiumSelection(res, STATE.selectedPodiumIdx);
    renderChartTables(res);

    // Tabla Comparativa Top 3 con Logos Oficiales
    const t1 = res.top_3[0];
    const t2 = res.top_3[1];
    const t3 = res.top_3[2];
    document.getElementById('th-top1').innerHTML = `#1 Oro <span class="pill pill-emerald mono">${t1.metrics.aptitud.toFixed(4)}</span>`;
    document.getElementById('th-top2').innerHTML = t2 ? `#2 Plata <span class="pill pill-cyan mono">${t2.metrics.aptitud.toFixed(4)}</span>` : '#2 Plata';
    document.getElementById('th-top3').innerHTML = t3 ? `#3 Bronce <span class="pill pill-coral mono">${t3.metrics.aptitud.toFixed(4)}</span>` : '#3 Bronce';

    const renderCompCell = (nombre, icono, color, catIdx, idGen, highlightColor) => {
        if (!nombre || nombre === '-') return '-';
        if (nombre.startsWith('No requerida')) {
            return `<span style="color:var(--text-muted); font-size:0.8rem"><em>Omitida (Parsimonia)</em></span>`;
        }
        return `
            <button type="button" class="tech-inline-cell" onclick="openTechInspector(${catIdx}, ${idGen})" title="Inspeccionar ${escapeHtml(nombre)}">
                ${renderTechLogoHtml({ nombre, icono_url: icono, color_marca: color }, 'sm')}
                <strong style="color:${highlightColor}">${escapeHtml(nombre)}</strong>
            </button>
        `;
    };

    let compRows = (res.tabla_comparativa || []).map(row => `
        <tr>
            <td>
                <strong>${escapeHtml(row.categoria)}</strong>
                <div style="font-size:0.71rem; color:var(--text-muted)">${escapeHtml(row.grupo)}</div>
            </td>
            <td>${renderCompCell(row.lugar_1, row.icono_1, row.color_1, row.categoria_idx, row.id_1, 'var(--emerald)')}</td>
            <td>${renderCompCell(row.lugar_2, row.icono_2, row.color_2, row.categoria_idx, row.id_2, row.lugar_2 !== row.lugar_1 ? 'var(--secondary)' : 'var(--text-secondary)')}</td>
            <td>${renderCompCell(row.lugar_3, row.icono_3, row.color_3, row.categoria_idx, row.id_3, row.lugar_3 !== row.lugar_1 ? 'var(--primary)' : 'var(--text-secondary)')}</td>
        </tr>
    `).join('');

    compRows += `
        <tr style="background: rgba(255,255,255,0.025)">
            <td><strong>Huella Física Estimada (RAM / Heap)</strong></td>
            <td><span class="pill pill-emerald mono">${Math.round(t1.metrics.ram_servidor_mb)} MB / ${Math.round(t1.metrics.heap_cliente_kb)} KB</span></td>
            <td>${t2 ? `<span class="pill pill-cyan mono">${Math.round(t2.metrics.ram_servidor_mb)} MB / ${Math.round(t2.metrics.heap_cliente_kb)} KB</span>` : '-'}</td>
            <td>${t3 ? `<span class="pill pill-coral mono">${Math.round(t3.metrics.ram_servidor_mb)} MB / ${Math.round(t3.metrics.heap_cliente_kb)} KB</span>` : '-'}</td>
        </tr>
    `;
    document.getElementById('comparative-tbody').innerHTML = compRows;

    selectLibReportTab(STATE.selectedLibTab);
    renderCharts(res);
}

function selectPodiumBlueprint(idx) {
    if (!STATE.currentResult || !STATE.currentResult.top_3[idx]) return;
    STATE.selectedPodiumIdx = idx;
    renderPodiumSelection(STATE.currentResult, idx);
    selectLibReportTab(idx);
}

function renderPodiumSelection(res, idx) {
    const entry = res.top_3[idx] || res.top_3[0];
    const m = entry.metrics;
    const cfg = res.config || {};

    document.querySelectorAll('.podium-btn[data-podium-idx]').forEach(btn => {
        const active = parseInt(btn.getAttribute('data-podium-idx'), 10) === idx;
        btn.classList.toggle('active', active);
        btn.setAttribute('aria-pressed', active ? 'true' : 'false');
    });

    const rankNames = ['Arquitectura recomendada', 'Segunda propuesta', 'Tercera propuesta'];
    const badgeEl = document.getElementById('blueprint-rank-badge');
    if (badgeEl) badgeEl.textContent = rankNames[idx] || rankNames[0];

    document.getElementById('kpi-fitness').textContent = m.aptitud.toFixed(4);
    document.getElementById('kpi-rank-sub').textContent = `Selección actual: Top #${idx + 1}`;
    document.getElementById('kpi-ram').textContent = `${Math.round(m.ram_servidor_mb).toLocaleString('es-MX')} MB`;
    document.getElementById('kpi-ram-sub').textContent = `Servidor + BD @ ${(cfg.usuarios_concurrentes || 0).toLocaleString('es-MX')} usrs`;
    document.getElementById('kpi-heap').textContent = `${Math.round(m.heap_cliente_kb).toLocaleString('es-MX')} KB`;
    document.getElementById('kpi-conflicts').textContent = m.conflictos_criticos === 0 ? '0 Conflictos' : `${m.conflictos_criticos} Alertas`;
    document.getElementById('kpi-conflicts').style.color = m.conflictos_criticos === 0 ? 'var(--emerald)' : 'var(--amber)';

    // Topología por Capas Conectadas con Logos Oficiales
    const grupos = [
        { key: 'Frontend', title: 'Capa 01 • Presentación & Cliente Frontend', badge: 'Browser Heap' },
        { key: 'Backend', title: 'Capa 02 • Servicios, Lógica & Seguridad Backend', badge: 'Runtime Server' },
        { key: 'Infraestructura', title: 'Capa 03 • Persistencia de Datos & Despliegue Cloud', badge: 'Data + Cloud' },
        { key: 'Módulos Opcionales', title: 'Capa 04 • Módulos Especializados Activos', badge: 'Parsimonia Verificada' },
    ];

    let bpHtml = '';
    grupos.forEach((gObj, gIdx) => {
        const items = entry.librerias.filter(l => l.grupo === gObj.key && l.activa);
        if (!items.length) return;
        bpHtml += `
            <div class="layer-stage-box">
                <div class="layer-group-title">
                    <span>${gObj.title}</span>
                    <span class="pill pill-muted mono">${items.length} componentes • ${gObj.badge}</span>
                </div>
                <div class="blueprint-grid">
                    ${items.map(item => `
                        <button type="button" class="bp-node" style="--brand: ${escapeHtml(item.color_marca || '#38bdf8')}" onclick="openTechInspectorByName('${escapeHtml(item.nombre).replace(/'/g, "\\'")}', ${item.categoria_idx})">
                            <div class="bp-node-head">
                                ${renderTechLogoHtml(item)}
                                <div class="bp-node-titles">
                                    <div class="bp-cat">${escapeHtml(item.categoria)}</div>
                                    <div class="bp-name">${escapeHtml(item.nombre)}</div>
                                </div>
                            </div>
                            <div class="bp-tags">
                                <span class="pill pill-muted">${escapeHtml(item.lenguaje)}</span>
                                <span class="pill ${item.compatibilidad >= 0.88 ? 'pill-emerald' : 'pill-amber'} mono">
                                    Compat ${(item.compatibilidad * 100).toFixed(0)}%
                                </span>
                            </div>
                        </button>
                    `).join('')}
                </div>
            </div>
            ${gIdx < grupos.length - 1 ? '<div class="topo-connector"><span>⇣ Bus de Interoperabilidad Verificado ⇣</span></div>' : ''}
        `;
    });
    document.getElementById('winner-blueprint').innerHTML = bpHtml;

    // 8 Barras de Métricas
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
                <span class="mono" style="color: var(--primary)">${(val * 100).toFixed(1)}%</span>
            </div>
            <div class="mbar-track">
                <div class="mbar-fill" style="width: ${Math.round(val * 100)}%"></div>
            </div>
        </div>
    `).join('');

    const dc = (entry.artefactos && entry.artefactos.docker_compose) || '# Sin manifiesto disponible';
    document.getElementById('docker-compose-code').textContent = dc;
}

function selectLibReportTab(idx) {
    STATE.selectedLibTab = idx;
    document.querySelectorAll('[data-lib-tab]').forEach(btn => {
        const active = Number(btn.dataset.libTab) === idx;
        btn.classList.toggle('active', active);
        btn.setAttribute('aria-pressed', active);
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
                <tr>
                    <td><strong>${escapeHtml(lib.categoria)}</strong></td>
                    <td><em>${escapeHtml(lib.nombre)}</em></td>
                    <td colspan="6"><span class="pill pill-muted">Omitida por regla de parsimonia (0 MB RAM / 0 KB Heap extra)</span></td>
                </tr>
            `;
        }
        const rawStats = [];
        if (lib.estrellas_github > 0) rawStats.push(`★ ${(lib.estrellas_github / 1000).toFixed(1)}k`);
        if (lib.so_usada > 0) rawStats.push(`SO: ${lib.so_usada.toLocaleString('es-MX')}`);

        return `
            <tr>
                <td>
                    <span style="font-weight:700">${escapeHtml(lib.categoria)}</span>
                    <div style="font-size:0.71rem; color:var(--text-muted)">${escapeHtml(lib.grupo)}</div>
                </td>
                <td>
                    <button type="button" class="tech-inline-cell" onclick="openTechInspectorByName('${escapeHtml(lib.nombre).replace(/'/g, "\\'")}', ${lib.categoria_idx})">
                        ${renderTechLogoHtml(lib, 'sm')}
                        <div>
                            <strong>${escapeHtml(lib.nombre)}</strong>
                            <div class="mono" style="font-size:0.71rem; color:var(--text-muted)">${rawStats.join(' • ') || escapeHtml(lib.lenguaje)}</div>
                        </div>
                    </button>
                </td>
                <td>${formatScorePill(lib.popularidad)}</td>
                <td>
                    ${formatScorePill(lib.mantenimiento)}
                    <div class="mono" style="font-size:0.68rem; color:var(--text-muted); margin-top:2px">${escapeHtml(lib.ultimo_commit)}</div>
                </td>
                <td>${formatScorePill(lib.compatibilidad)}</td>
                <td>
                    <span class="pill ${lib.vulnerabilidades === 0 ? 'pill-emerald' : 'pill-amber'} mono">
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
    return `<span class="pill ${cls} mono">${pct}</span>`;
}

/* ---------------- INSPECTOR LATERAL DE TECNOLOGÍAS ---------------- */
function openTechInspector(catIdx, idGen) {
    if (!STATE.catalogData) return;
    const found = STATE.catalogData.tecnologias.find(t => t.categoria_idx === Number(catIdx) && t.id_gen === Number(idGen));
    if (found) showTechInspectorData(found);
}

function openTechInspectorByName(nombre, catIdx) {
    if (!STATE.catalogData) return;
    const found = STATE.catalogData.tecnologias.find(
        t => t.nombre === nombre && (catIdx === undefined || t.categoria_idx === Number(catIdx))
    ) || STATE.catalogData.tecnologias.find(t => t.nombre === nombre);
    if (found) showTechInspectorData(found);
}

function showTechInspectorData(tec) {
    STATE.lastFocusedElement = document.activeElement;
    const drawer = document.getElementById('tech-inspector');
    const backdrop = document.getElementById('inspector-backdrop');
    const content = document.getElementById('tech-inspector-content');
    if (!drawer || !content) return;

    const gauges = [
        ['Popularidad Industrial', tec.popularidad],
        ['Mantenimiento Activo', tec.mantenimiento],
        ['Oferta de Talento', tec.talento],
        ['Proyección / Tendencia', tec.tendencia],
        ['Índice de Seguridad', tec.seguridad],
    ];

    const capsHtml = (tec.capacidades && tec.capacidades.length)
        ? tec.capacidades.map(c => `<span class="pill pill-cyan">${escapeHtml(formatReqName(c))}</span>`).join(' ')
        : '<span class="pill pill-muted">Propósito general de capa</span>';

    content.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:1rem; margin-bottom:1.25rem">
            <div style="display:flex; align-items:center; gap:0.9rem">
                ${renderTechLogoHtml(tec, 'lg')}
                <div>
                    <h2 class="panel-title">${escapeHtml(tec.nombre)}</h2>
                    <div style="font-size:0.78rem; color:var(--text-muted)">${escapeHtml(tec.categoria)} · ${escapeHtml(tec.lenguaje)} • Ecosistema <code>${escapeHtml(tec.ecosistema)}</code></div>
                </div>
            </div>
            <button type="button" id="btn-close-inspector" class="btn btn-ghost btn-sm" onclick="closeTechInspector()" aria-label="Cerrar ficha">${ICON_CLOSE}</button>
        </div>

        <p style="font-size:0.88rem; color:var(--text-secondary); background:var(--bg-surface); border:1px solid var(--border); padding:0.9rem; border-radius:10px; margin-bottom:1.15rem">
            ${escapeHtml(tec.descripcion || 'Componente verificado del catálogo arquitectónico de OptaStek.')}
        </p>

        <div style="display:grid; grid-template-columns:repeat(2,1fr); gap:0.65rem; margin-bottom:1.2rem">
            <div class="weight-box">
                <div style="font-size:0.7rem; color:var(--text-muted); text-transform:uppercase">GitHub Stars</div>
                <div class="mono" style="font-size:1.08rem; font-weight:800; margin-top:2px">${tec.estrellas_github > 0 ? '★ ' + tec.estrellas_github.toLocaleString('es-MX') : 'N/A (Core/Cloud)'}</div>
            </div>
            <div class="weight-box">
                <div style="font-size:0.7rem; color:var(--text-muted); text-transform:uppercase">Stack Overflow Devs</div>
                <div class="mono" style="font-size:1.08rem; font-weight:800; margin-top:2px">${tec.so_usada > 0 ? tec.so_usada.toLocaleString('es-MX') + ' usuarios' : 'Sub-librería esp.'}</div>
            </div>
            <div class="weight-box">
                <div style="font-size:0.7rem; color:var(--text-muted); text-transform:uppercase">Footprint Memoria</div>
                <div class="mono" style="font-size:0.95rem; font-weight:700; margin-top:2px">
                    ${tec.ram_idle_mb > 0 ? `${tec.ram_idle_mb} MB RAM` : `${tec.heap_idle_kb} KB Heap`}
                </div>
            </div>
            <div class="weight-box">
                <div style="font-size:0.7rem; color:var(--text-muted); text-transform:uppercase">Último Commit / CVEs</div>
                <div class="mono" style="font-size:0.86rem; font-weight:700; margin-top:2px">
                    ${escapeHtml(tec.ultimo_commit)} • ${tec.vulnerabilidades_conocidas} ${tec.vulnerabilidades_conocidas === 1 ? 'CVE' : 'CVEs'}
                </div>
            </div>
        </div>

        <h3 style="font-size:0.84rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--text-muted); margin-bottom:0.7rem">Telemetría Normalizada del Dataset</h3>
        <div style="display:flex; flex-direction:column; gap:0.65rem; margin-bottom:1.25rem">
            ${gauges.map(([lbl, val]) => `
                <div class="mbar-item">
                    <div class="mbar-top">
                        <span>${lbl}</span>
                        <span class="mono" style="color:var(--secondary)">${(val * 100).toFixed(1)}%</span>
                    </div>
                    <div class="mbar-track">
                        <div class="mbar-fill" style="width:${Math.round(val * 100)}%; background:linear-gradient(90deg, var(--secondary), var(--emerald))"></div>
                    </div>
                </div>
            `).join('')}
        </div>

        <h3 style="font-size:0.84rem; text-transform:uppercase; letter-spacing:0.06em; color:var(--text-muted); margin-bottom:0.55rem">Capacidades Arquitectónicas</h3>
        <div style="display:flex; flex-wrap:wrap; gap:0.4rem; margin-bottom:1.25rem">${capsHtml}</div>

        <div style="font-size:0.76rem; color:var(--text-muted); margin-bottom:1.25rem">
            Fuente de auditoría: <strong style="color:var(--text-secondary)">${escapeHtml(tec.fuente_datos)}</strong>
        </div>

        <div style="display:flex; gap:0.6rem; flex-wrap:wrap">
            <button type="button" class="btn btn-primary btn-sm" onclick="jumpToCompatSimulator(${tec.categoria_idx}, ${tec.id_gen})">
                Simular Compatibilidad ↔
            </button>
            ${tec.url ? `<a href="${escapeHtml(tec.url)}" target="_blank" rel="noopener" class="btn btn-secondary btn-sm">Sitio Oficial ↗</a>` : ''}
        </div>
    `;

    backdrop?.classList.add('open');
    drawer.classList.add('open');
    drawer.setAttribute('aria-hidden', 'false');
    document.getElementById('btn-close-inspector')?.focus();
}

function closeTechInspector() {
    document.getElementById('inspector-backdrop')?.classList.remove('open');
    const drawer = document.getElementById('tech-inspector');
    if (drawer) {
        drawer.classList.remove('open');
        drawer.setAttribute('aria-hidden', 'true');
    }
    if (STATE.lastFocusedElement && typeof STATE.lastFocusedElement.focus === 'function') {
        STATE.lastFocusedElement.focus();
    }
}

function jumpToCompatSimulator(catIdx, idGen) {
    closeTechInspector();
    switchView('catalog');
    const selA = document.getElementById('compat-sel-a');
    if (selA) {
        selA.value = `${catIdx}:${idGen}`;
        selA.dispatchEvent(new Event('sync'));
        evaluatePairCompatibility();
    }
}

/* ---------------- PALETA DE COMANDOS CTRL + K & MODAL DIAGRAMA ---------------- */
function initGlobalShortcuts() {
    document.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
            e.preventDefault();
            const modal = document.getElementById('cmdk-modal');
            if (modal?.classList.contains('open')) closeCommandPalette();
            else openCommandPalette();
            return;
        }
        if (e.key === 'Escape') {
            if (document.getElementById('cmdk-modal')?.classList.contains('open')) {
                closeCommandPalette();
            } else if (document.getElementById('diagram-modal')?.classList.contains('open')) {
                closeDiagramModal();
            } else if (document.getElementById('tech-inspector')?.classList.contains('open')) {
                closeTechInspector();
            }
        }
    });

    const input = document.getElementById('cmdk-input');
    if (input) {
        input.addEventListener('input', () => renderCommandResults(input.value));
        input.addEventListener('keydown', (e) => {
            if (e.key === 'ArrowDown') {
                e.preventDefault();
                STATE.cmdkFocusIdx = Math.min(STATE.cmdkItems.length - 1, STATE.cmdkFocusIdx + 1);
                highlightCmdkItem();
            } else if (e.key === 'ArrowUp') {
                e.preventDefault();
                STATE.cmdkFocusIdx = Math.max(0, STATE.cmdkFocusIdx - 1);
                highlightCmdkItem();
            } else if (e.key === 'Enter' && STATE.cmdkItems[STATE.cmdkFocusIdx]) {
                e.preventDefault();
                STATE.cmdkItems[STATE.cmdkFocusIdx].action();
            }
        });
    }
}

function openCommandPalette() {
    STATE.lastFocusedElement = document.activeElement;
    const modal = document.getElementById('cmdk-modal');
    const input = document.getElementById('cmdk-input');
    if (!modal || !input) return;
    modal.classList.add('open');
    input.value = '';
    renderCommandResults('');
    setTimeout(() => input.focus(), 20);
}

function closeCommandPalette() {
    document.getElementById('cmdk-modal')?.classList.remove('open');
    if (STATE.lastFocusedElement && typeof STATE.lastFocusedElement.focus === 'function') {
        STATE.lastFocusedElement.focus();
    }
}

function renderCommandResults(query) {
    const q = normalizeText(query);
    const results = [];

    const navActions = [
        { title: 'Ir a Inicio', tag: 'Vista', action: () => { closeCommandPalette(); switchView('landing'); } },
        { title: 'Abrir optimizador', tag: 'Vista', action: () => { closeCommandPalette(); switchView('optimizer'); } },
        { title: 'Ver Resultados Activos', tag: 'Vista', action: () => { closeCommandPalette(); switchView('results'); } },
        { title: 'Explorar Catálogo y Simulador de Compatibilidad', tag: 'Vista', action: () => { closeCommandPalette(); switchView('catalog'); } },
        { title: 'Abrir Historial Local y Comparador de Escenarios', tag: 'Vista', action: () => { closeCommandPalette(); switchView('history'); } },
    ];

    navActions.forEach(a => {
        if (!q || normalizeText(a.title).includes(q)) results.push(a);
    });

    if (STATE.catalogData && STATE.catalogData.tecnologias) {
        STATE.catalogData.tecnologias.forEach(t => {
            const hay = normalizeText(`${t.nombre} ${t.categoria} ${t.lenguaje} ${t.ecosistema}`);
            if (!q || hay.includes(q)) {
                results.push({
                    title: t.nombre,
                    sub: `${t.categoria} • ${t.lenguaje}`,
                    tag: `Pop ${(t.popularidad * 100).toFixed(0)}%`,
                    tec: t,
                    action: () => {
                        closeCommandPalette();
                        showTechInspectorData(t);
                    },
                });
            }
        });
    }

    STATE.cmdkItems = results.slice(0, 24);
    STATE.cmdkFocusIdx = 0;
    const box = document.getElementById('cmdk-results');
    if (!box) return;

    if (!STATE.cmdkItems.length) {
        document.getElementById('cmdk-input').removeAttribute('aria-activedescendant');
        box.innerHTML = `<div role="option" aria-disabled="true" style="padding:1.4rem; text-align:center; color:var(--text-muted); font-size:0.86rem">No se encontraron coincidencias para "${escapeHtml(query)}".</div>`;
        return;
    }

    box.innerHTML = STATE.cmdkItems.map((item, idx) => `
        <button type="button" role="option" tabindex="-1" id="cmdk-item-${idx}" class="cmdk-item ${idx === 0 ? 'focused' : ''}" aria-selected="${idx === 0}" data-cmdk-idx="${idx}">
            <span style="display:flex; align-items:center; gap:0.65rem; min-width:0">
                ${item.tec ? renderTechLogoHtml(item.tec, 'sm') : '<span class="kbd-shortcut">↵</span>'}
                <span style="min-width:0">
                    <strong style="display:block">${escapeHtml(item.title)}</strong>
                    ${item.sub ? `<span style="font-size:0.73rem; color:var(--text-muted)">${escapeHtml(item.sub)}</span>` : ''}
                </span>
            </span>
            <span class="pill pill-muted mono">${escapeHtml(item.tag)}</span>
        </button>
    `).join('');

    document.getElementById('cmdk-input').setAttribute('aria-activedescendant', 'cmdk-item-0');
    box.scrollTop = 0;
    box.querySelectorAll('.cmdk-item').forEach(btn => {
        btn.addEventListener('click', () => {
            const i = parseInt(btn.getAttribute('data-cmdk-idx'), 10);
            STATE.cmdkItems[i]?.action();
        });
    });
}

function highlightCmdkItem() {
    document.querySelectorAll('#cmdk-results .cmdk-item').forEach((el, idx) => {
        const active = idx === STATE.cmdkFocusIdx;
        el.classList.toggle('focused', active);
        el.setAttribute('aria-selected', active);
        if (active) {
            document.getElementById('cmdk-input').setAttribute('aria-activedescendant', el.id);
            el.scrollIntoView({ block: 'nearest', behavior: 'instant' });
        }
    });
}

function openDiagramModal() {
    STATE.lastFocusedElement = document.activeElement;
    document.getElementById('diagram-modal')?.classList.add('open');
    document.querySelector('#diagram-modal button').focus();
}

function closeDiagramModal() {
    document.getElementById('diagram-modal')?.classList.remove('open');
    if (STATE.lastFocusedElement && typeof STATE.lastFocusedElement.focus === 'function') {
        STATE.lastFocusedElement.focus();
    }
}

/* ---------------- GRÁFICAS INTERACTIVAS HIDPI CANVAS ---------------- */
const RADAR_AXES = [
    { key: 'compatibilidad', label: 'Compatibilidad' },
    { key: 'popularidad', label: 'Popularidad' },
    { key: 'mantenimiento', label: 'Mantenimiento' },
    { key: 'tendencia', label: 'Tendencia' },
    { key: 'talento', label: 'Talento' },
    { key: 'coincidencia_req', label: 'Requerimientos' },
    { key: 'seguridad', label: 'Seguridad' },
];

function renderChartTables(res) {
    const rows = (id, data) => {
        const body = document.getElementById(id);
        body.replaceChildren();
        for (const [label, ...values] of data) {
            const row = body.insertRow();
            const header = document.createElement('th');
            header.scope = 'row';
            header.textContent = label;
            row.append(header);
            for (const value of values) row.insertCell().textContent = Number(value).toFixed(4);
        }
    };
    rows('evolution-values', (res.historial || []).map(d => [d.generacion, d.mejor_aptitud, d.promedio]));
    rows('radar-values', RADAR_AXES.map(axis => [axis.label, ...res.top_3.map(entry => entry.metrics[axis.key] || 0)]));
}

function renderCharts(res) {
    drawEvolutionCanvas(document.getElementById('canvas-evolution'), res.historial || [], res.gen_convergencia);
    drawRadarCanvas(document.getElementById('canvas-radar'), res.top_3 || []);
}

function setupHiDPICanvas(canvas) {
    if (!canvas) return null;
    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(300, rect.width || 540);
    const h = Math.max(250, rect.height || 330);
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
    const pad = { top: 30, right: 22, bottom: 40, left: 50 };
    const pw = w - pad.left - pad.right;
    const ph = h - pad.top - pad.bottom;

    const allVals = historial.flatMap(d => [d.mejor_aptitud, d.promedio]);
    const minY = Math.max(0, Math.floor((Math.min(...allVals) - 0.04) * 20) / 20);
    const maxY = Math.min(1.0, Math.ceil((Math.max(...allVals) + 0.03) * 20) / 20);
    const spanY = Math.max(0.05, maxY - minY);

    const xOf = (i) => pad.left + (historial.length <= 1 ? pw / 2 : (i / (historial.length - 1)) * pw);
    const yOf = (v) => pad.top + ph - ((v - minY) / spanY) * ph;

    ctx.strokeStyle = 'rgba(148, 163, 184, 0.13)';
    ctx.lineWidth = 1;
    ctx.font = '11px Plus Jakarta Sans, sans-serif';
    ctx.fillStyle = '#8b9bb4';
    for (let s = 0; s <= 5; s++) {
        const val = minY + (spanY * s) / 5;
        const y = yOf(val);
        ctx.beginPath();
        ctx.moveTo(pad.left, y);
        ctx.lineTo(w - pad.right, y);
        ctx.stroke();
        ctx.fillText(val.toFixed(2), 8, y + 4);
    }

    const stepX = Math.max(1, Math.ceil(historial.length / 6));
    const minGapIdx = Math.max(2, Math.floor(stepX * 0.55));
    historial.forEach((d, idx) => {
        const isFirst = idx === 0;
        const isLast = idx === historial.length - 1;
        const isTick = (idx + 1) % stepX === 0 && (historial.length - 1 - idx) >= minGapIdx && idx >= minGapIdx;
        if (isFirst || isLast || isTick) {
            ctx.fillText(`G${d.generacion}`, xOf(idx) - 10, h - 13);
        }
    });

    if (genConv && genConv <= historial.length) {
        const cx = xOf(genConv - 1);
        ctx.save();
        ctx.setLineDash([4, 4]);
        ctx.strokeStyle = 'rgba(16, 185, 129, 0.7)';
        ctx.beginPath();
        ctx.moveTo(cx, pad.top);
        ctx.lineTo(cx, h - pad.bottom);
        ctx.stroke();
        ctx.fillStyle = '#34d399';
        ctx.font = '700 10.5px Plus Jakarta Sans, sans-serif';
        ctx.fillText(`Conv G${genConv}`, Math.min(w - 90, cx + 6), pad.top + 12);
        ctx.restore();
    }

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

    ctx.save();
    ctx.setLineDash([6, 4]);
    ctx.strokeStyle = '#38bdf8';
    ctx.lineWidth = 2.1;
    ctx.beginPath();
    historial.forEach((d, i) => {
        const x = xOf(i), y = yOf(d.promedio);
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
    });
    ctx.stroke();
    ctx.restore();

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

    ctx.font = '600 11px Plus Jakarta Sans, sans-serif';
    ctx.fillStyle = '#ff5e3a';
    ctx.fillRect(pad.left, 9, 12, 4);
    ctx.fillStyle = '#e2e8f0';
    ctx.fillText('Mejor Aptitud', pad.left + 18, 15);

    ctx.fillStyle = '#38bdf8';
    ctx.fillRect(pad.left + 116, 9, 12, 4);
    ctx.fillStyle = '#e2e8f0';
    ctx.fillText('Promedio Población', pad.left + 134, 15);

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
            tooltip.classList.add('show');
            tooltip.style.left = `${Math.min(ev.clientX + 14, innerWidth - 190)}px`;
            tooltip.style.top = `${ev.clientY - 30}px`;
            tooltip.innerHTML =
                `<strong class="mono">Generación ${closest.d.generacion}</strong><br>` +
                `Mejor: <span class="mono" style="color:var(--primary)">${closest.d.mejor_aptitud.toFixed(4)}</span><br>` +
                `Promedio: <span class="mono" style="color:var(--secondary)">${closest.d.promedio.toFixed(4)}</span>`;
        } else if (tooltip) {
            tooltip.classList.remove('show');
        }
    };
    canvas.onmouseleave = () => tooltip?.classList.remove('show');
}

function drawRadarCanvas(canvas, top3) {
    const setup = setupHiDPICanvas(canvas);
    if (!setup || !top3.length) return;
    const { ctx, w, h } = setup;
    ctx.clearRect(0, 0, w, h);

    const axes = RADAR_AXES;
    const cx = w / 2;
    const cy = h / 2 + 14;
    const radius = Math.min(w * 0.24, h * 0.30);
    const n = axes.length;
    const angleOf = (i) => -Math.PI / 2 + (i * 2 * Math.PI) / n;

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

    ctx.font = '600 10.2px Plus Jakarta Sans, sans-serif';
    ctx.fillStyle = '#cbd5e1';
    axes.forEach((ax, i) => {
        const a = angleOf(i);
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + radius * Math.cos(a), cy + radius * Math.sin(a));
        ctx.stroke();

        const lx = cx + (radius + 15) * Math.cos(a);
        const ly = cy + (radius + 14) * Math.sin(a);
        ctx.textAlign = Math.abs(Math.cos(a)) < 0.22 ? 'center' : (Math.cos(a) > 0 ? 'left' : 'right');
        ctx.fillText(ax.label, lx, ly + 4);
    });
    ctx.textAlign = 'left';

    const colors = [
        { stroke: '#ff5e3a', fill: 'rgba(255, 94, 58, 0.21)' },
        { stroke: '#38bdf8', fill: 'rgba(56, 189, 248, 0.14)' },
        { stroke: '#10b981', fill: 'rgba(16, 185, 129, 0.12)' },
    ];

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

    top3.forEach((entry, idx) => {
        const col = colors[idx % colors.length];
        const lx = 12 + idx * 124;
        ctx.fillStyle = col.stroke;
        ctx.fillRect(lx, 8, 10, 10);
        ctx.fillStyle = '#e2e8f0';
        ctx.font = '700 10.8px Plus Jakarta Sans, sans-serif';
        ctx.fillText(`#${entry.lugar} ${entry.metrics.aptitud.toFixed(3)}`, lx + 15, 17);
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

/* ---------------- CATÁLOGO DE 138 TECNOLOGÍAS Y SIMULADOR ---------------- */
async function loadCatalog() {
    try {
        const resp = await fetch('/api/catalog');
        if (!resp.ok) return;
        STATE.catalogData = await resp.json();
        populateCompatibilitySelects(STATE.catalogData.tecnologias);
        renderCatalogTable();

        ['cat-search', 'cat-group-filter', 'cat-sort'].forEach(id => {
            const el = document.getElementById(id);
            if (el && !el.dataset.bound) {
                el.dataset.bound = '1';
                el.addEventListener(id === 'cat-search' ? 'input' : 'change', renderCatalogTable);
            }
        });
    } catch (err) {
        console.error(err);
    }
}

function resetCatalogFilters() {
    const s = document.getElementById('cat-search');
    const g = document.getElementById('cat-group-filter');
    if (s) s.value = '';
    if (g) {
        g.value = 'ALL';
        g.dispatchEvent(new Event('sync'));
    }
    renderCatalogTable();
    s?.focus();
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

    if (tecs.length > 13) selB.selectedIndex = 12;
    [selA, selB].forEach(enhanceSelect);

    const triggerTest = () => evaluatePairCompatibility();
    selA.onchange = triggerTest;
    selB.onchange = triggerTest;
    const btn = document.getElementById('btn-test-compat');
    if (btn) btn.onclick = triggerTest;
    triggerTest();
}

async function evaluatePairCompatibility() {
    const selA = document.getElementById('compat-sel-a');
    const selB = document.getElementById('compat-sel-b');
    const out = document.getElementById('compat-result');
    if (!selA || !selB || !out || !selA.value || !selB.value) return;

    const [catA, idA] = selA.value.split(':');
    const [catB, idB] = selB.value.split(':');
    try {
        const resp = await fetch(`/api/compatibility?cat_a=${catA}&id_a=${idA}&cat_b=${catB}&id_b=${idB}`);
        const data = await resp.json();
        const pct = Math.round(data.score * 100);
        const cls = data.score >= 0.88 ? 'pill-emerald' : (data.score >= 0.65 ? 'pill-cyan' : 'pill-danger');
        out.innerHTML = `
            <div style="display:flex; align-items:center; gap:0.85rem; flex-wrap:wrap">
                <span style="display:inline-flex; align-items:center; gap:0.5rem">
                    ${renderTechLogoHtml({ nombre: data.tec_a, icono_url: data.icono_a, color_marca: data.color_a })}
                    <strong>${escapeHtml(data.tec_a)}</strong>
                </span>
                <span class="mono" style="color:var(--primary); font-weight:800">⇄</span>
                <span style="display:inline-flex; align-items:center; gap:0.5rem">
                    ${renderTechLogoHtml({ nombre: data.tec_b, icono_url: data.icono_b, color_marca: data.color_b })}
                    <strong>${escapeHtml(data.tec_b)}</strong>
                </span>
            </div>
            <div style="display:flex; align-items:center; gap:0.85rem">
                <span class="pill ${cls}" style="font-size:0.82rem; padding:0.28rem 0.75rem">${escapeHtml(data.nivel)}</span>
                <span class="mono" style="font-size:1.55rem; font-weight:800; color:var(--text-main)">${pct}%</span>
            </div>
        `;
    } catch (e) {
        console.error(e);
    }
}

function renderCatalogTable() {
    if (!STATE.catalogData) return;
    const rawQ = document.getElementById('cat-search')?.value || '';
    const q = normalizeText(rawQ);
    const grp = document.getElementById('cat-group-filter')?.value || 'ALL';
    const sortBy = document.getElementById('cat-sort')?.value || 'popularidad';

    const resetBtn = document.getElementById('btn-reset-catalog');
    if (resetBtn) resetBtn.style.display = (q || grp !== 'ALL') ? 'inline-flex' : 'none';

    let items = STATE.catalogData.tecnologias.filter(t => {
        if (grp !== 'ALL' && t.grupo !== grp) return false;
        if (q) {
            const hay = normalizeText(`${t.nombre} ${t.categoria} ${t.lenguaje} ${t.ecosistema} ${t.fuente_datos}`);
            if (!hay.includes(q)) return false;
        }
        return true;
    });

    items.sort((a, b) => {
        if (sortBy === 'ram_asc') return (a.ram_idle_mb + a.heap_idle_kb / 10) - (b.ram_idle_mb + b.heap_idle_kb / 10);
        return (b[sortBy] || 0) - (a[sortBy] || 0);
    });

    const lbl = document.getElementById('cat-count-label');
    if (lbl) lbl.textContent = `${items.length} tecnologías encontradas`;

    const tbody = document.getElementById('catalog-tbody');
    if (!tbody) return;

    if (!items.length) {
        tbody.innerHTML = `
            <tr>
                <td colspan="9" style="text-align:center; padding:2.4rem">
                    <div style="font-weight:700; margin-bottom:0.35rem">Sin resultados para "${escapeHtml(rawQ)}"</div>
                    <div style="color:var(--text-muted); font-size:0.84rem; margin-bottom:0.9rem">Prueba con otro término o restablece los filtros activos.</div>
                    <button type="button" class="btn btn-secondary btn-sm" onclick="resetCatalogFilters()">Restablecer búsqueda</button>
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = items.map(t => `
        <tr onclick="openTechInspector(${t.categoria_idx}, ${t.id_gen})" style="cursor:pointer" title="Ver ficha completa de ${escapeHtml(t.nombre)}">
            <td>
                <button type="button" class="tech-inline-cell">
                    ${renderTechLogoHtml(t, 'sm')}
                    <div>
                        <strong>${escapeHtml(t.nombre)}</strong>
                        <div style="font-size:0.72rem; color:var(--text-muted)">${escapeHtml(t.lenguaje)}</div>
                    </div>
                </button>
            </td>
            <td>
                <span>${escapeHtml(t.categoria)}</span>
                <div style="font-size:0.7rem; color:var(--secondary)">${escapeHtml(t.grupo)}</div>
            </td>
            <td>${formatScorePill(t.popularidad)}</td>
            <td>${formatScorePill(t.mantenimiento)}</td>
            <td>${formatScorePill(t.talento)}</td>
            <td>${formatScorePill(t.tendencia)}</td>
            <td class="mono" style="font-size:0.76rem; color:var(--text-secondary)">
                ${t.estrellas_github > 0 ? `★ ${t.estrellas_github.toLocaleString('es-MX')}` : ''}
                ${t.estrellas_github > 0 && t.so_usada > 0 ? ' • ' : ''}
                ${t.so_usada > 0 ? `SO: ${t.so_usada.toLocaleString('es-MX')}` : (t.estrellas_github === 0 ? '-' : '')}
            </td>
            <td class="mono" style="font-size:0.76rem; color:var(--text-muted)">
                ${t.ram_idle_mb > 0 ? `${t.ram_idle_mb} MB RAM` : `${t.heap_idle_kb} KB Heap`}
            </td>
            <td><span class="pill pill-muted">${escapeHtml(t.fuente_datos)}</span></td>
        </tr>
    `).join('');
}

/* ---------------- HISTORIAL PERSISTENTE EN LOCALSTORAGE & COMPARADOR ---------------- */
async function initHistory() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY) || localStorage.getItem(LEGACY_STORAGE_KEY);
        STATE.history = raw ? JSON.parse(raw) : [];
    } catch (e) {
        STATE.history = [];
    }

    updateHistoryBadge();

    if (STATE.history.length === 0) {
        try { if (localStorage.getItem(SEEDED_KEY)) return; } catch { return; }
        try {
            const resp = await fetch('/api/examples');
            if (resp.ok) {
                const examples = await resp.json();
                if (!STATE.history.length && Array.isArray(examples) && examples.length > 0) {
                    STATE.history = examples;
                    persistHistory();
                    localStorage.setItem(SEEDED_KEY, '1');
                }
            }
        } catch (err) {
            console.warn('No se pudieron inicializar ejemplos:', err);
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
        console.error('Error en localStorage:', err);
    }
    updateHistoryBadge();
}

function saveProjectToHistory(result) {
    STATE.history = [result, ...STATE.history.filter(p => p.id !== result.id)];
    persistHistory();
}

function updateResultLink() {
    const project = STATE.currentResult || STATE.history[0];
    const link = document.querySelector('nav [data-nav="results"]');
    const fitness = project?.top_3?.[0]?.metrics?.aptitud;
    link.title = fitness != null ? project.nombre_proyecto + ' · Aptitud ' + fitness.toFixed(3) : 'Resultados';
}

function updateHistoryBadge() {
    updateResultLink();
    const badge = document.getElementById('history-count-badge');
    if (badge) {
        badge.textContent = STATE.history.length;
        badge.hidden = !STATE.history.length;
    }
}

function renderHistoryView() {
    const container = document.getElementById('history-cards-container');
    if (!container) return;

    if (STATE.history.length === 0) {
        container.innerHTML = `
            <div class="panel-card" style="grid-column: 1 / -1; text-align:center; padding:2.8rem">
                <h2 class="panel-title">Tu historial está vacío</h2>
                <p style="color:var(--text-muted); margin: 0.55rem auto 1.35rem; max-width:520px">
                    Cada ejecución del Estudio Evolutivo guarda automáticamente el stack ganador, sus gráficas y configuración en <code>localStorage</code>.
                </p>
                <button type="button" class="btn btn-primary" onclick="switchView('optimizer')">Evolucionar Nuevo Proyecto</button>
            </div>
        `;
        renderComparisonPanel();
        return;
    }

    container.innerHTML = STATE.history.map(proj => {
        const w = proj.top_3 && proj.top_3[0];
        const m = w ? w.metrics : { aptitud: 0, ram_servidor_mb: 0, heap_cliente_kb: 0 };
        const cfg = proj.config || {};
        const coreLibs = w
            ? [0, 5, 10, 11].map(ci => w.librerias.find(l => l.categoria_idx === ci)).filter(Boolean)
            : [];
        const isSelected = STATE.compareIds.includes(proj.id);

        return `
            <article class="history-card ${isSelected ? 'selected-compare' : ''}">
                <div style="display:flex; justify-content:space-between; align-items:flex-start; gap:0.65rem">
                    <div style="display:flex; align-items:center; gap:0.6rem; min-width:0">
                        <span class="preset-icon">${DOMAIN_SVGS[cfg.tipo_sistema] || DOMAIN_SVGS['saas']}</span>
                        <div style="min-width:0">
                            <h2 class="panel-title" style="font-size:1rem">${escapeHtml(proj.nombre_proyecto)}</h2>
                            <span class="mono" style="font-size:0.72rem; color:var(--text-muted)">
                                ${escapeHtml(proj.fecha || '')} • ${(cfg.tipo_sistema || '').toUpperCase()}
                            </span>
                        </div>
                    </div>
                    <span class="pill pill-emerald mono">${m.aptitud.toFixed(4)}</span>
                </div>

                <div class="history-stack-preview">
                    ${coreLibs.map(lib => `
                        <span class="history-tech-chip">
                            ${renderTechLogoHtml(lib, 'sm')}
                            <span>${escapeHtml(lib.nombre)}</span>
                        </span>
                    `).join('')}
                </div>

                <div class="mono" style="font-size:0.75rem; color:var(--text-muted)">
                    Usrs: <strong style="color:var(--text-secondary)">${(cfg.usuarios_concurrentes || 0).toLocaleString('es-MX')}</strong> •
                    RAM: <strong style="color:var(--text-secondary)">${Math.round(m.ram_servidor_mb)} MB</strong> •
                    Heap: <strong style="color:var(--text-secondary)">${Math.round(m.heap_cliente_kb)} KB</strong>
                </div>

                <div style="display:flex; justify-content:space-between; align-items:center; gap:0.4rem; flex-wrap:wrap; padding-top:0.7rem; border-top:1px solid var(--border)">
                    <div style="display:flex; gap:0.4rem; flex-wrap:wrap">
                        <button type="button" class="btn btn-primary btn-sm" onclick="openSavedProject('${proj.id}')">Abrir</button>
                        <button type="button" class="btn btn-secondary btn-sm" onclick="cloneSavedProjectToForm('${proj.id}')">Editar</button>
                        <button type="button" class="btn btn-ghost btn-sm" data-compare="${escapeHtml(proj.id)}" aria-pressed="${isSelected}" onclick="toggleCompareProject('${proj.id}')">
                            ${isSelected ? '✓ Comparando' : 'Comparar'}
                        </button>
                    </div>
                    <button type="button" class="btn btn-danger btn-sm" onclick="deleteSavedProject('${proj.id}')" aria-label="Eliminar proyecto">✕</button>
                </div>
            </article>
        `;
    }).join('');

    renderComparisonPanel();
}

function openSavedProject(id) {
    const found = STATE.history.find(p => p.id === id);
    if (!found) return;
    STATE.currentResult = found;
    STATE.selectedPodiumIdx = 0;
    STATE.selectedLibTab = 0;
    renderResults(found);
    switchView('results');
}

function cloneSavedProjectToForm(id) {
    const found = STATE.history.find(p => p.id === id);
    if (!found || !found.config) return;
    applyPresetToForm(found.config);
    switchView('optimizer');
    showToast(`Parámetros cargados desde "${found.nombre_proyecto}"`);
}

function deleteSavedProject(id) {
    if (!confirm('¿Eliminar este proyecto del historial local?')) return;
    STATE.history = STATE.history.filter(p => p.id !== id);
    STATE.compareIds = STATE.compareIds.filter(cid => cid !== id);
    persistHistory();
    renderHistoryView();
    showToast('Proyecto eliminado del historial');
}

function clearAllHistory() {
    if (!confirm('¿Vaciar todo el historial de este navegador? Esta acción no se puede deshacer.')) return;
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
        if (STATE.compareIds.length >= 2) STATE.compareIds.shift();
        STATE.compareIds.push(id);
    }
    const buttons = [...document.querySelectorAll('[data-compare]')];
    const index = buttons.findIndex(btn => btn.dataset.compare === id);
    renderHistoryView();
    document.querySelectorAll('[data-compare]')[index]?.focus({preventScroll:true});
}

function renderComparisonPanel() {
    const box = document.getElementById('scenario-comparator-box');
    if (!box) return;

    if (STATE.compareIds.length < 2) {
        box.innerHTML = `
            <p style="color:var(--text-muted); font-size:0.88rem">
                Marca <strong>2 proyectos</strong> con el botón <em>"Comparar"</em> en las tarjetas superiores
                para contrastar lado a lado sus decisiones tecnológicas con logotipos, métricas y consumo de memoria.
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

        const cellA = lA && lA.activa
            ? `<span class="tech-inline-cell">${renderTechLogoHtml(lA, 'sm')}<strong style="color:${diff ? 'var(--secondary)' : 'var(--text-secondary)'}">${escapeHtml(nA)}</strong></span>`
            : `<span style="color:var(--text-muted)">${escapeHtml(nA)}</span>`;
        const cellB = lB && lB.activa
            ? `<span class="tech-inline-cell">${renderTechLogoHtml(lB, 'sm')}<strong style="color:${diff ? 'var(--primary)' : 'var(--text-secondary)'}">${escapeHtml(nB)}</strong></span>`
            : `<span style="color:var(--text-muted)">${escapeHtml(nB)}</span>`;

        rows += `
            <tr>
                <td><strong>${escapeHtml(cat)}</strong></td>
                <td>${cellA}</td>
                <td>${cellB}</td>
            </tr>
        `;
    }

    box.innerHTML = `
        <div class="table-scroll" tabindex="0">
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
                        <td><strong>Aptitud Multi-Objetivo</strong></td>
                        <td><span class="pill pill-cyan mono">${wA.metrics.aptitud.toFixed(4)}</span></td>
                        <td><span class="pill pill-coral mono">${wB.metrics.aptitud.toFixed(4)}</span></td>
                    </tr>
                    <tr>
                        <td><strong>Usuarios Concurrentes</strong></td>
                        <td class="mono">${(pA.config?.usuarios_concurrentes || 0).toLocaleString('es-MX')} usrs</td>
                        <td class="mono">${(pB.config?.usuarios_concurrentes || 0).toLocaleString('es-MX')} usrs</td>
                    </tr>
                    <tr>
                        <td><strong>Huella Física (RAM / Heap)</strong></td>
                        <td class="mono">${Math.round(wA.metrics.ram_servidor_mb)} MB / ${Math.round(wA.metrics.heap_cliente_kb)} KB</td>
                        <td class="mono">${Math.round(wB.metrics.ram_servidor_mb)} MB / ${Math.round(wB.metrics.heap_cliente_kb)} KB</td>
                    </tr>
                    ${rows}
                </tbody>
            </table>
        </div>
    `;
}

/* ---------------- EXPORTACIÓN Y HELPERS ---------------- */
async function copyDockerCompose() {
    const text = document.getElementById('docker-compose-code')?.textContent || '';
    try {
        await navigator.clipboard.writeText(text);
    } catch {
        document.getElementById('docker-compose-code').focus();
        showToast('No se pudo copiar. Selecciona el texto del manifiesto para copiarlo manualmente.');
        return;
    }
    showToast('Manifiesto docker-compose.yml copiado');
}

function exportCurrentResultMarkdown() {
    const res = STATE.currentResult;
    if (!res) return;
    const w = res.top_3[STATE.selectedPodiumIdx] || res.top_3[0];
    const md = (w.artefactos && w.artefactos.markdown) || `# ${res.nombre_proyecto}`;
    downloadBlob(md, `${w.artefactos?.slug || 'optastek'}-reporte.md`, 'text/markdown;charset=utf-8');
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
                showToast('Historial importado con éxito');
            }
        } catch (err) {
            showToast('Archivo JSON inválido');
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
        soporte_offline: 'Offline / Local-First',
        ssr: 'SSR',
        graphql: 'GraphQL',
        multitenant: 'Multitenant',
        typescript: 'TypeScript',
        autenticacion_oauth: 'OAuth2 / OIDC',
        graficas: 'Visualización / BI',
        cola_mensajes: 'Cola Async',
        testing_qa: 'Testing Automatizado',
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
function showToast(msg, action) {
    const el = document.getElementById('toast-msg');
    if (!el) return;
    const text = document.createElement('span');
    text.textContent = msg;
    el.replaceChildren(text);
    const hide = () => el.classList.remove('show');
    if (action) {
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.textContent = action.label;
        btn.onclick = () => { hide(); action.run(); };
        el.append(btn);
    }
    el.classList.add('show');
    clearTimeout(toastTimer);
    const wait = action ? 7000 : 3600;
    toastTimer = setTimeout(hide, wait);
    // El aviso espera mientras se lee o se usa su botón.
    el.onmouseenter = el.onfocusin = () => clearTimeout(toastTimer);
    el.onmouseleave = el.onfocusout = () => { clearTimeout(toastTimer); toastTimer = setTimeout(hide, 2000); };
}
