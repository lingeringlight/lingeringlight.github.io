(() => {
  'use strict';

  const toggle = document.querySelector('.nav-toggle');
  const menu = document.querySelector('#primary-navigation');
  if (toggle && menu) {
    const closeMenu = () => {
      toggle.setAttribute('aria-expanded', 'false');
      menu.classList.remove('is-open');
    };
    toggle.addEventListener('click', () => {
      const open = toggle.getAttribute('aria-expanded') !== 'true';
      toggle.setAttribute('aria-expanded', String(open));
      menu.classList.toggle('is-open', open);
    });
    menu.addEventListener('click', event => {
      if (event.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', event => {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        closeMenu();
        toggle.focus();
      }
    });
    window.matchMedia('(min-width: 641px)').addEventListener('change', closeMenu);
  }

  const controls = document.querySelector('[data-publication-tools]');
  if (!controls) return;

  const buttons = [...controls.querySelectorAll('[data-topic]')];
  const items = [...document.querySelectorAll('.publication[data-topics]')];
  const groups = [...document.querySelectorAll('.year-section')];
  const status = controls.querySelector('[role="status"]');
  const empty = document.querySelector('.empty-results');
  const params = new URLSearchParams(window.location.search);
  const validTopics = new Set(buttons.map(button => button.dataset.topic));
  let topic = validTopics.has(params.get('topic')) ? params.get('topic') : 'all';

  const update = (updateUrl = true) => {
    let visible = 0;
    for (const item of items) {
      const matchesTopic = topic === 'all' || item.dataset.topics.split(' ').includes(topic);
      item.hidden = !matchesTopic;
      if (!item.hidden) visible++;
    }
    for (const group of groups) {
      group.hidden = ![...group.querySelectorAll('.publication')].some(item => !item.hidden);
    }
    for (const button of buttons) {
      button.setAttribute('aria-pressed', String(button.dataset.topic === topic));
    }
    status.textContent = `${visible} of ${items.length} publications`;
    empty.hidden = visible > 0;
    if (updateUrl) {
      const next = new URL(window.location.href);
      if (topic === 'all') next.searchParams.delete('topic');
      else next.searchParams.set('topic', topic);
      next.searchParams.delete('q');
      window.history.replaceState({}, '', next);
    }
  };

  for (const button of buttons) {
    button.addEventListener('click', () => {
      topic = button.dataset.topic;
      update();
    });
  }
  controls.hidden = false;
  update();
})();
