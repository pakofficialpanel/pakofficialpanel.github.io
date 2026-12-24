(() => {
  const search = document.querySelector('#guide-search');
  const category = document.querySelector('#guide-category');
  const grid = document.querySelector('#guide-grid');
  const count = document.querySelector('#guide-count');
  if (!search || !category || !grid || !count) return;
  const cards = [...grid.querySelectorAll('a.card')];
  const group = card => {
    const tag = (card.querySelector('.tag')?.textContent || '').toLowerCase();
    if (/buyer|payment|reseller|pakistan|provider/.test(tag)) return 'buyer';
    if (/planning|content|social media/.test(tag)) return 'planning';
    if (/measurement|data|report|analytics/.test(tag)) return 'measurement';
    return 'reference';
  };
  const filter = () => {
    const q = search.value.trim().toLowerCase();
    let n = 0;
    cards.forEach(card => {
      const show = (!q || card.textContent.toLowerCase().includes(q)) &&
        (category.value === 'all' || group(card) === category.value);
      card.hidden = !show;
      if (show) n++;
    });
    count.textContent = n === 0 ? 'No matching guides. Try another keyword.' :
      n + (n === 1 ? ' guide' : ' guides') + ' shown.';
  };
  document.documentElement.classList.add('js-ready');
  search.addEventListener('input', filter);
  category.addEventListener('change', filter);
  filter();
})();
