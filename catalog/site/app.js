// Progressive enhancement for the demo catalogue: copy buttons on code blocks,
// and search and product filters on the home page. Everything works without it.
(() => {
  'use strict';

  const status = document.createElement('p');
  status.className = 'visually-hidden';
  status.setAttribute('role', 'status');
  document.body.append(status);

  function showFeedback(button, text) {
    button.textContent = text;
    clearTimeout(button.resetTimer);
    button.resetTimer = setTimeout(() => {
      button.textContent = 'Copy';
    }, 2000);
  }

  for (const block of document.querySelectorAll('.code-block')) {
    const code = block.querySelector('code');
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'copy';
    button.textContent = 'Copy';
    button.setAttribute('aria-label', block.dataset.copyLabel || 'Copy the commands');
    button.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(code.textContent);
        showFeedback(button, 'Copied');
        status.textContent = 'Copied to the clipboard.';
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = window.getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        showFeedback(button, 'Press Ctrl+C');
        status.textContent = 'Commands selected. Press Ctrl+C to copy them.';
      }
    });
    (block.querySelector('.code-head') || block).append(button);
  }

  const list = document.getElementById('demos');
  if (!list) return;

  const cards = [...list.querySelectorAll('.card')];
  const search = document.getElementById('search');
  const filters = document.getElementById('filters');
  const chips = [...filters.querySelectorAll('[data-workload]')];
  const clear = document.getElementById('clear');
  const emptyClear = document.getElementById('empty-clear');
  const count = document.getElementById('result-count');
  const empty = document.getElementById('empty');
  const selected = new Set();
  const plural = (n) => (n === 1 ? 'demo' : 'demos');

  const params = new URLSearchParams(window.location.search);
  search.value = params.get('q') || '';
  for (const workload of params.getAll('workload')) {
    if (chips.some((chip) => chip.dataset.workload === workload)) selected.add(workload);
  }

  function apply() {
    const terms = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const card of cards) {
      const workloads = card.dataset.workloads.split('|');
      const visible =
        terms.every((term) => card.dataset.search.includes(term)) &&
        (selected.size === 0 || workloads.some((workload) => selected.has(workload)));
      card.hidden = !visible;
      if (visible) shown += 1;
    }
    for (const chip of chips) chip.setAttribute('aria-pressed', String(selected.has(chip.dataset.workload)));
    const total = cards.length;
    count.textContent = shown === total ? `${total} ${plural(total)}` : `Showing ${shown} of ${total} ${plural(total)}`;
    empty.hidden = shown > 0;
    clear.hidden = terms.length === 0 && selected.size === 0;
  }

  function remember() {
    const next = new URLSearchParams();
    if (search.value.trim()) next.set('q', search.value.trim());
    for (const workload of selected) next.append('workload', workload);
    const query = next.toString();
    window.history.replaceState(null, '', query ? `?${query}` : window.location.pathname);
  }

  function reset() {
    search.value = '';
    selected.clear();
    apply();
    remember();
    search.focus();
  }

  search.addEventListener('input', () => {
    apply();
    remember();
  });

  for (const chip of chips) {
    chip.addEventListener('click', () => {
      const workload = chip.dataset.workload;
      if (selected.has(workload)) selected.delete(workload);
      else selected.add(workload);
      apply();
      remember();
    });
  }

  clear.addEventListener('click', reset);
  emptyClear.addEventListener('click', reset);

  document.addEventListener('keydown', (event) => {
    if (event.key !== '/' || event.ctrlKey || event.metaKey || event.altKey) return;
    const target = event.target;
    if (target instanceof HTMLElement && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName))) {
      return;
    }
    event.preventDefault();
    search.focus();
  });

  filters.hidden = false;
  document.getElementById('catalogue').classList.add('with-filters');
  apply();
})();
