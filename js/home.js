(() => {
  if (['#2025_climb', '#tablebody'].includes(window.location.hash)) {
    window.location.replace(`verhalen-2025.html${window.location.hash}`);
    return;
  }

  const search = document.querySelector('#archive-search');
  const input = document.querySelector('#search-input');
  const status = document.querySelector('#search-status');
  const results = document.querySelector('#search-results');
  const more = document.querySelector('#show-more');
  const filters = [...document.querySelectorAll('.filter')];
  const pageSize = 10;
  let stories = [];
  let category = 'all';
  let visible = pageSize;
  input.value = new URLSearchParams(window.location.search).get('q') || '';

  const normalize = value => value.normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLocaleLowerCase('nl');

  function render() {
    const query = normalize(input.value.trim());
    const matches = stories.filter(story =>
      (category === 'all' || story.category === category) &&
      normalize(`${story.title} ${story.year}`).includes(query)
    );

    results.replaceChildren();
    for (const story of matches.slice(0, visible)) {
      const link = document.createElement('a');
      const title = document.createElement('span');
      const year = document.createElement('span');
      link.className = 'result';
      link.href = story.url;
      title.className = 'result-title';
      title.textContent = story.title;
      year.className = 'result-year';
      year.textContent = `${story.year} ↗`;
      link.append(title, year);
      results.append(link);
    }

    status.textContent = matches.length
      ? `${matches.length} ${matches.length === 1 ? 'verhaal gevonden' : 'verhalen gevonden'}`
      : 'Geen verhalen gevonden. Probeer een andere zoekterm of categorie.';
    more.hidden = visible >= matches.length;
  }

  async function loadArchive() {
    search.hidden = false;
    try {
      const response = await fetch('data/archive.json');
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      if (!Array.isArray(data) || !data.every(story =>
        typeof story.title === 'string' &&
        typeof story.url === 'string' &&
        typeof story.category === 'string' &&
        typeof story.year === 'number'
      )) throw new Error('Ongeldig archiefbestand');
      stories = data;
      render();
    } catch (error) {
      console.error('Het archief kon niet worden geladen:', error);
      status.textContent = 'Zoeken is nu niet beschikbaar. Blader hieronder per jaar.';
      input.disabled = true;
      filters.forEach(button => { button.disabled = true; });
    }
  }

  input.addEventListener('input', () => {
    visible = pageSize;
    render();
  });
  filters.forEach(button => button.addEventListener('click', () => {
    category = button.dataset.category;
    visible = pageSize;
    filters.forEach(item => {
      const active = item === button;
      item.classList.toggle('active', active);
      item.setAttribute('aria-pressed', String(active));
    });
    render();
  }));
  more.addEventListener('click', () => {
    visible += pageSize;
    render();
  });

  loadArchive();
})();
