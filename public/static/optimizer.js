/* Asistente del optimizador: pasos, validación, sugerencias, borrador y ejecución. */
const REQ_KEYS = ['alta_disponibilidad', 'tiempo_real', 'soporte_offline', 'ssr', 'graphql', 'multitenant', 'typescript', 'autenticacion_oauth'];
const WEIGHT_KEYS = ['compatibilidad', 'coincidencia_req', 'mantenimiento', 'talento', 'memoria', 'popularidad', 'tendencia', 'seguridad'];
const NUMBER_FIELDS = ['usuarios_concurrentes', 'generaciones', 'poblacion', 'prob_cruza', 'prob_mut_ind', 'prob_mut_gen'];
const STEP_HINTS = [
    'Paso 1 de 3. Después elegirás los requisitos técnicos.',
    'Paso 2 de 3. Solo falta decidir qué criterio pesa más.',
    'Todo listo. El resultado se guardará en el historial de este navegador.',
];
const DRAFT_KEY = 'optastek.draft';
const $id = id => document.getElementById(id);

const wizard = { step: 0, steps: [], abort: null };

function initFormControls() {
    const form = $id('ag-optimizer-form');
    form.noValidate = true;
    form.classList.add('is-wizard');
    wizard.steps = [...form.querySelectorAll('.wizard-step')];

    document.querySelectorAll('select:not(:empty)').forEach(enhanceSelect);
    form.querySelectorAll('input[required]').forEach(addErrorSlot);

    // Usuarios: el deslizador es logarítmico y sigue al campo numérico.
    const users = $id('usuarios_concurrentes');
    const range = $id('usuarios_range');
    range.addEventListener('input', () => {
        users.value = Math.round((100 * Math.pow(2500, range.value / 100)) / 50) * 50;
        validateField(users);
        syncUsers(false);
    });
    users.addEventListener('input', () => syncUsers(true));

    form.querySelectorAll('.weight-slider').forEach(slider => slider.addEventListener('input', syncWeights));
    form.querySelectorAll('[name=perfil_pesos]').forEach(radio => {
        radio.addEventListener('change', () => setWeights(WEIGHT_PROFILES[radio.value]));
    });

    // Un campo se marca al salir de él. Mientras tiene un error, se revisa en cada tecla.
    form.addEventListener('focusout', event => {
        if (event.target.matches('input[required]') && event.target.value !== event.target.defaultValue) validateField(event.target);
    });
    form.addEventListener('input', event => {
        if (event.target.getAttribute('aria-invalid') === 'true') validateField(event.target);
        refreshForm();
    });
    form.addEventListener('change', refreshForm);

    form.querySelectorAll('[data-goto]').forEach(btn => btn.addEventListener('click', () => goToStep(Number(btn.dataset.goto))));
    $id('config-summary').addEventListener('click', event => {
        const btn = event.target.closest('[data-edit]');
        if (btn) goToStep(Number(btn.dataset.edit));
    });
    $id('step-back').onclick = () => goToStep(wizard.step - 1);
    $id('step-next').onclick = () => goToStep(wizard.step + 1);
    $id('reset-form').onclick = resetForm;
    $id('cancel-run').onclick = cancelOptimization;

    form.addEventListener('submit', event => {
        event.preventDefault();
        // Enter dentro de un campo avanza un paso en lugar de saltarse los siguientes.
        if (wizard.step < wizard.steps.length - 1) goToStep(wizard.step + 1);
        else submitOptimization();
    });

    document.querySelectorAll('[data-preset]').forEach(btn => {
        btn.addEventListener('click', () => {
            const preset = JSON.parse(btn.dataset.preset);
            $id('templates').open = false;
            applyConfigToForm(preset);
            switchView('optimizer');
            goToStep(2, { focus: false });
            if (btn.dataset.autorun === 'true') submitOptimization();
            else showToast('Plantilla lista. Revisa el resumen y pulsa «Optimizar stack».');
        });
    });

    restoreDraft();
    showStep(0);
}

/* ---------- Pasos ---------- */
function goToStep(target, { focus = true } = {}) {
    target = Math.max(0, Math.min(wizard.steps.length - 1, target));
    // Avanzar exige que los pasos anteriores estén completos. Retroceder, no.
    for (let i = 0; i < target; i++) {
        const invalid = validateStep(i);
        if (invalid) {
            if (i !== wizard.step) showStep(i);
            revealField(invalid);
            return false;
        }
    }
    if (target === wizard.step) return true;
    showStep(target);
    if (focus) {
        wizard.steps[target].querySelector('h2').focus({ preventScroll: true });
        scrollToTop($id('ag-optimizer-form'));
    }
    return true;
}

function showStep(index) {
    const form = $id('ag-optimizer-form');
    form.dataset.dir = index < wizard.step ? 'back' : 'next';
    form.dataset.step = index;
    wizard.step = index;
    wizard.steps.forEach((step, i) => { step.hidden = i !== index; });
    const last = index === wizard.steps.length - 1;
    $id('step-back').hidden = index === 0;
    $id('step-next').hidden = last;
    $id('step-submit').hidden = !last;
    $id('step-hint').textContent = STEP_HINTS[index];
    form.querySelectorAll('[data-goto]').forEach((btn, i) => {
        btn.classList.toggle('is-done', i < index);
        if (i === index) btn.setAttribute('aria-current', 'step');
        else btn.removeAttribute('aria-current');
    });
}

function scrollToTop(el) {
    const top = el.getBoundingClientRect().top;
    const header = document.querySelector('.mast').offsetHeight + 16;
    if (top < header || top > innerHeight * .6) window.scrollTo({ top: scrollY + top - header });
}

function revealField(input) {
    const box = input.closest('details');
    if (box) box.open = true;
    input.focus();
    input.scrollIntoView({ block: 'center' });
}

/* ---------- Validación ---------- */
function addErrorSlot(input) {
    const slot = document.createElement('div');
    slot.className = 'field-error';
    slot.id = 'err_' + input.id;
    slot.append(document.createElement('p'));
    input.after(slot);
}

function fieldProblem(input) {
    const raw = input.value.trim();
    if (input.type === 'text') return raw ? '' : 'Escribe un nombre para reconocer el proyecto en tu historial.';
    const min = Number(input.min), max = Number(input.max), value = Number(raw);
    const limits = `entre ${min.toLocaleString('es-MX')} y ${max.toLocaleString('es-MX')}`;
    if (raw === '' || Number.isNaN(value)) return `Escribe un número ${limits}.`;
    if (value < min || value > max) return `Usa un valor ${limits}.`;
    if (input.step === '1' && !Number.isInteger(value)) return 'Usa un número entero, sin decimales.';
    return '';
}

function validateField(input) {
    const problem = fieldProblem(input);
    const slot = $id('err_' + input.id);
    // El texto se conserva durante la salida para que no desaparezca antes que su espacio.
    if (problem) slot.firstElementChild.textContent = problem;
    slot.classList.toggle('show', Boolean(problem));
    input.toggleAttribute('aria-invalid', Boolean(problem));
    if (problem) input.setAttribute('aria-invalid', 'true');
    const help = (input.getAttribute('aria-describedby') || '').split(' ').filter(id => id && id !== slot.id);
    input.setAttribute('aria-describedby', (problem ? [slot.id, ...help] : help).join(' '));
    return !problem;
}

function validateStep(index) {
    return [...wizard.steps[index].querySelectorAll('input[required]')].filter(input => !validateField(input))[0];
}

/* ---------- Estado del formulario ---------- */
function syncUsers(moveRange) {
    const users = $id('usuarios_concurrentes');
    const range = $id('usuarios_range');
    const n = Number(users.value) || 0;
    if (moveRange) range.value = Math.max(0, Math.min(100, Math.round(Math.log(Math.max(1, n / 100)) / Math.log(2500) * 100)));
    range.setAttribute('aria-valuetext', n.toLocaleString('es-MX') + ' usuarios');
    $id('escala_badge').textContent = n < 1000 ? 'Prototipo o uso interno' : n < 10000 ? 'Crecimiento comercial' : n < 50000 ? 'Alta concurrencia' : 'Escala masiva';
}

function readWeights() {
    return Object.fromEntries(WEIGHT_KEYS.map(key => [key, Number($id('w_' + key).value)]));
}

function matchingProfile() {
    const now = readWeights();
    return Object.keys(WEIGHT_PROFILES).find(id => WEIGHT_KEYS.every(key => WEIGHT_PROFILES[id][key] === now[key]));
}

function syncWeights() {
    const weights = readWeights();
    const total = Object.values(weights).reduce((a, b) => a + b, 0);
    WEIGHT_KEYS.forEach(key => {
        const pct = total ? Math.round(weights[key] / total * 100) + '%' : '0%';
        $id('val_w_' + key).textContent = pct;
        $id('w_' + key).setAttribute('aria-valuetext', pct + ' del total');
    });
    const profile = matchingProfile();
    document.querySelectorAll('[name=perfil_pesos]').forEach(radio => { radio.checked = radio.value === profile; });
}

function setWeights(weights) {
    // El historial guarda pesos normalizados (0 a 1). El control llega a 50.
    const values = WEIGHT_KEYS.map(key => Number(weights[key]) || 0);
    const total = values.reduce((a, b) => a + b, 0) || 1;
    const scale = Math.min(100 / total, 50 / Math.max(...values, 1e-9));
    WEIGHT_KEYS.forEach((key, i) => { $id('w_' + key).value = Math.round(values[i] * scale); });
    syncWeights();
}

function readConfig() {
    const cfg = {
        nombre_proyecto: $id('nombre_proyecto').value.trim(),
        tipo_sistema: $id('tipo_sistema').value,
        incluir_opcionales: $id('incluir_opcionales').checked,
        requerimientos: Object.fromEntries(REQ_KEYS.map(key => [key, $id('req_' + key).checked ? 1 : 0])),
        pesos: readWeights(),
    };
    NUMBER_FIELDS.forEach(id => { cfg[id] = Number($id(id).value); });
    return cfg;
}

// Lo que falte en la configuración vuelve a su valor inicial, sin heredar ajustes anteriores.
function applyConfigToForm(cfg) {
    $id('nombre_proyecto').value = cfg.nombre_proyecto ?? '';
    const type = $id('tipo_sistema');
    type.value = cfg.tipo_sistema || 'e-commerce';
    if (type.selectedIndex < 0) type.selectedIndex = 0;
    type.dispatchEvent(new Event('sync'));
    NUMBER_FIELDS.forEach(id => { $id(id).value = cfg[id] ?? $id(id).defaultValue; });
    $id('incluir_opcionales').checked = cfg.incluir_opcionales ?? true;
    REQ_KEYS.forEach(key => { $id('req_' + key).checked = Boolean(cfg.requerimientos?.[key]); });
    setWeights(cfg.pesos || WEIGHT_PROFILES.balanced);
    document.querySelectorAll('#ag-optimizer-form [aria-invalid]').forEach(validateField);
    $id('form-error').hidden = true;
    syncUsers(true);
    refreshForm();
}

function resetForm() {
    const previous = readConfig();
    applyConfigToForm({ requerimientos: { alta_disponibilidad: 1, ssr: 1, typescript: 1 } });
    goToStep(0);
    showToast('Formulario restablecido.', { label: 'Deshacer', run: () => applyConfigToForm(previous) });
}

function refreshForm() {
    renderSummary();
    renderSuggestion();
    try { sessionStorage.setItem(DRAFT_KEY, JSON.stringify(readConfig())); } catch { /* Sin almacenamiento, el formulario funciona igual. */ }
}

function restoreDraft() {
    let draft = null;
    try { draft = JSON.parse(sessionStorage.getItem(DRAFT_KEY)); } catch { /* Borrador ilegible. */ }
    if (draft) applyConfigToForm(draft);
    else { syncUsers(true); syncWeights(); refreshForm(); }
}

function systemName(id) {
    return [...$id('tipo_sistema').options].find(option => option.value === id)?.text || id || '';
}

function renderSummary() {
    const cfg = readConfig();
    const reqs = REQ_KEYS.filter(key => cfg.requerimientos[key]).map(formatReqName);
    const profile = document.querySelector('[name=perfil_pesos]:checked');
    const rows = [
        ['Proyecto', cfg.nombre_proyecto || 'Sin nombre todavía', 0, !cfg.nombre_proyecto],
        ['Tipo', systemName(cfg.tipo_sistema), 0],
        ['Usuarios a la vez', cfg.usuarios_concurrentes ? cfg.usuarios_concurrentes.toLocaleString('es-MX') : 'Sin indicar', 0, !cfg.usuarios_concurrentes],
        ['Requisitos', reqs.join(', ') || 'Ninguno', 1],
        ['Alcance', cfg.incluir_opcionales ? '16 capas, con opcionales' : '12 capas principales', 1],
        ['Prioridad', profile ? profile.closest('label').querySelector('strong').textContent : 'Personalizada', 2],
        ['Búsqueda', `${cfg.generaciones} generaciones de ${cfg.poblacion}`, 2],
    ];
    const box = $id('config-summary');
    if (!box.children.length) {
        box.innerHTML = rows.map(([label, , step]) =>
            `<div><dt>${label}</dt><dd><button type="button" data-edit="${step}"><span></span><span class="visually-hidden">. Cambiar</span></button></dd></div>`).join('');
    }
    rows.forEach(([, value, , pending], i) => {
        const btn = box.children[i].querySelector('button');
        btn.firstElementChild.textContent = value;
        btn.classList.toggle('is-pending', Boolean(pending));
    });
}

function renderSuggestion() {
    const box = $id('req-suggestion');
    const option = $id('tipo_sistema').selectedOptions[0];
    const suggested = (option?.dataset.sugeridos || '').split(' ').filter(Boolean);
    const missing = suggested.filter(key => !$id('req_' + key).checked);
    const signature = option?.value + ':' + missing.join();
    if (box.dataset.signature === signature) return;
    box.dataset.signature = signature;
    box.replaceChildren();
    const text = document.createElement('p');
    const type = document.createElement('strong');
    type.textContent = option.text;
    if (!missing.length) {
        text.append('Ya tienes los requisitos habituales para ', type, '.');
        box.append(text);
        return;
    }
    text.append('Para ', type, ` suele hacer falta también: ${missing.map(formatReqName).join(', ')}.`);
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'btn btn-secondary btn-sm';
    btn.textContent = 'Añadir sugeridos';
    btn.onclick = () => {
        missing.forEach(key => { $id('req_' + key).checked = true; });
        refreshForm();
        $id('req_' + missing[0]).focus();
    };
    box.append(text, btn);
}

/* ---------- Ejecución ---------- */
async function submitOptimization() {
    if (wizard.abort) return;
    for (let i = 0; i < wizard.steps.length; i++) {
        const invalid = validateStep(i);
        if (invalid) {
            showStep(i);
            revealField(invalid);
            return;
        }
    }
    const cfg = readConfig();
    if (!Object.values(cfg.pesos).some(Boolean)) {
        $id('weights').open = true;
        $id('w_compatibilidad').focus();
        showToast('Todos los criterios están en 0%. Sube al menos uno para poder comparar.');
        return;
    }

    const overlay = $id('loading-overlay');
    const detail = $id('loading-detail');
    const opener = document.activeElement;
    const abort = wizard.abort = new AbortController();
    $id('form-error').hidden = true;
    detail.textContent = `Se compararán ${cfg.generaciones} generaciones de ${cfg.poblacion} propuestas. Suele tardar unos segundos.`;
    overlay.classList.add('open');
    $id('cancel-run').focus();
    const slow = setTimeout(() => {
        detail.textContent = 'Sigue en marcha. Las búsquedas con muchas generaciones o población pueden tardar más de un minuto.';
    }, 8000);

    try {
        // Un mínimo visible evita que el aviso parpadee cuando el motor responde enseguida.
        const [resp] = await Promise.all([
            fetch('/api/optimize', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(cfg),
                signal: abort.signal,
            }),
            new Promise(done => setTimeout(done, 450)),
        ]);
        if (!resp.ok) {
            const problem = await resp.json().catch(() => ({}));
            throw new Error(problem.error || 'El servidor no pudo completar el cálculo.');
        }
        const result = await resp.json();
        if (abort.signal.aborted) return;
        STATE.currentResult = result;
        STATE.selectedPodiumIdx = 0;
        saveProjectToHistory(result);
        renderResults(result);
        await switchView('results');
        showStep(0);
        showToast('Tres propuestas listas. Empieza por la recomendada.');
    } catch (err) {
        if (err.name === 'AbortError') {
            opener?.focus();
            showToast('Búsqueda cancelada. Tu configuración sigue aquí.');
            return;
        }
        console.error(err);
        showFormError(err instanceof TypeError ? 'No hay conexión con el servidor. Revisa tu red e inténtalo otra vez.' : err.message);
    } finally {
        clearTimeout(slow);
        overlay.classList.remove('open');
        wizard.abort = null;
    }
}

function cancelOptimization() {
    wizard.abort?.abort();
}

function showFormError(message) {
    const box = $id('form-error');
    const text = document.createElement('p');
    const title = document.createElement('strong');
    title.textContent = 'No se pudo optimizar. ';
    text.append(title, message, ' Tu configuración no se ha perdido.');
    const retry = document.createElement('button');
    retry.type = 'button';
    retry.className = 'btn btn-secondary btn-sm';
    retry.textContent = 'Reintentar';
    retry.onclick = submitOptimization;
    box.replaceChildren(text, retry);
    box.hidden = false;
    switchView('optimizer').then(() => {
        box.focus({ preventScroll: true });
        scrollToTop(box);
    });
}
