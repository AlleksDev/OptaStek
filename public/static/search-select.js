// El select conserva el valor del formulario. Escribir filtra sin modificarlo.
function enhanceSelect(select) {
    if (!select.options.length || select.hidden) return;
    const box = document.createElement('div');
    box.className = 'choice';
    box.innerHTML = `
        <input type="text" role="combobox" aria-expanded="false" aria-autocomplete="list"
               autocomplete="off" placeholder="Buscar…" spellcheck="false">
        <div class="choices" role="listbox" hidden></div>
        <span class="visually-hidden" role="status"></span>`;
    const [input, list, status] = box.children;
    const label = select.labels[0];
    input.id = select.id + '-search';
    list.id = select.id + '-options';
    label.id = select.id + '-label';
    label.htmlFor = input.id;
    list.setAttribute('aria-labelledby', label.id);
    input.setAttribute('aria-controls', list.id);
    select.hidden = true;
    select.after(box);

    let active = -1;
    function close() {
        list.hidden = true;
        input.setAttribute('aria-expanded', 'false');
        input.removeAttribute('aria-activedescendant');
        input.value = select.selectedOptions[0]?.text || '';
        input.disabled = select.disabled;
        list.replaceChildren();
        input.scrollLeft = 0;
        status.textContent = '';
    }

    function highlight(index) {
        const items = list.children;
        if (active >= 0) items[active]?.setAttribute('aria-selected', 'false');
        active = index;
        const item = items[index];
        if (!item) {
            input.removeAttribute('aria-activedescendant');
            return;
        }
        item.setAttribute('aria-selected', 'true');
        input.setAttribute('aria-activedescendant', item.id);
        if (item.offsetTop < list.scrollTop) list.scrollTop = item.offsetTop;
        if (item.offsetTop + item.offsetHeight > list.scrollTop + list.clientHeight) {
            list.scrollTop = item.offsetTop + item.offsetHeight - list.clientHeight;
        }
    }

    function filter() {
        const query = normalizeText(input.value);
        const options = Array.from(select.options).filter(option =>
            !option.disabled && normalizeText(option.text).includes(query));
        list.replaceChildren(...options.map(option => {
            const row = document.createElement('div');
            row.id = list.id + '-' + option.index;
            row.dataset.value = option.value;
            row.textContent = option.text;
            row.setAttribute('role', 'option');
            row.setAttribute('aria-selected', 'false');
            return row;
        }));
        status.textContent = options.length ? options.length + ' opciones' : 'Sin coincidencias';
        if (!options.length) {
            const empty = document.createElement('div');
            empty.setAttribute('role', 'option');
            empty.setAttribute('aria-disabled', 'true');
            empty.textContent = status.textContent;
            list.append(empty);
        }
        list.scrollTop = 0;
        highlight(query && options.length ? 0 : options.indexOf(select.selectedOptions[0]));
    }

    function positionList() {
        if (list.hidden) return;
        const rect = input.getBoundingClientRect();
        const bottom = document.querySelector('#view-optimizer.active .submit-bar')?.offsetHeight || 0;
        const viewport = window.visualViewport;
        const above = rect.top - (viewport?.offsetTop || 0);
        const below = (viewport?.height || innerHeight) - above - rect.height - bottom;
        const upwards = below < 240 && above > below;
        list.classList.toggle('above', upwards);
        list.style.maxHeight = Math.min(290, Math.max(92, (upwards ? above : below) - 16)) + 'px';
    }

    window.visualViewport?.addEventListener('resize', positionList);
    window.addEventListener('scroll', positionList, {passive:true});

    function open() {
        if (!list.hidden) return;
        input.value = '';
        list.hidden = false;
        positionList();
        input.setAttribute('aria-expanded', 'true');
        filter();
    }

    function choose(item) {
        if (!item || !item.hasAttribute('data-value')) return;
        select.value = item.dataset.value;
        close();
        input.select();
        select.dispatchEvent(new Event('change', {bubbles:true}));
    }

    input.addEventListener('click', open);
    input.addEventListener('focus', () => input.select());
    input.addEventListener('input', () => {
        const query = input.value;
        open();
        input.value = query;
        filter();
    });
    input.addEventListener('blur', close);
    list.addEventListener('mousedown', event => event.preventDefault());
    list.addEventListener('click', event => choose(event.target.closest('[role=option]')));
    input.addEventListener('keydown', event => {
        if (event.isComposing) return;
        if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
            event.preventDefault();
            if (list.hidden) return open();
            const next = active + (event.key === 'ArrowDown' ? 1 : -1);
            if (list.firstElementChild?.hasAttribute("data-value")) highlight(Math.max(0, Math.min(next, list.children.length - 1)));
        } else if (event.key === 'Enter') {
            event.preventDefault();
            if (list.hidden) open();
            else choose(list.children[active]);
        } else if (event.key === 'Escape' && !list.hidden) {
            event.preventDefault();
            close();
            input.select();
        }
    });
    select.addEventListener('sync', close);
    select.addEventListener('change', close);
    close();
}
