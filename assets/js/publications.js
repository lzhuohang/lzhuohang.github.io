(() => {
  const section = document.querySelector('.publication-showcase');
  if (!section) return;
  const filters = section.querySelector('.publication-filters');
  const buttons = [...filters.querySelectorAll('button')];
  const cards = [...section.querySelectorAll('.publication-card')];
  const matches = (card, topic) => topic === 'All' || card.dataset.topics.split(',').includes(topic);
  function show(topic) {
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.topic === topic)));
    cards.forEach(card => { card.hidden = !matches(card, topic); });
    section.querySelector('[role="status"]').textContent = cards.filter(c => !c.hidden).length + ' publications shown.';
  }
  buttons.forEach(button => {
    const topic = button.dataset.topic;
    button.querySelector('span').textContent = cards.filter(c => matches(c, topic)).length;
    button.addEventListener('click', () => show(topic));
  });
  // A News link can point to a paper excluded by the active topic.
  function revealPaper(hash) {
    const target = cards.find(card => '#' + card.id === hash);
    if (target && target.hidden) {
      show('All');
      target.scrollIntoView({block: 'start'});
    }
  }
  document.querySelectorAll('a[href^="#paper-"]').forEach(link => {
    link.addEventListener('click', () => revealPaper(link.hash));
  });
  window.addEventListener('hashchange', () => revealPaper(location.hash));
  filters.hidden = false;
})();
