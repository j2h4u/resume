(() => {
  'use strict';
  const root = document.documentElement;
  const key = 'resume-theme';
  const modes = ['light', 'system', 'dark'];
  let mode = 'light';
  try {
    const saved = localStorage.getItem(key);
    if (modes.includes(saved)) mode = saved;
  } catch (_) {}
  function apply() {
    root.dataset.theme = mode;
    document.querySelectorAll('[data-theme-choice]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.themeChoice === mode));
    });
  }
  apply();
  document.addEventListener('DOMContentLoaded', () => {
    apply();
    document.querySelectorAll('[data-theme-choice]').forEach(button => {
      button.addEventListener('click', () => {
        mode = button.dataset.themeChoice;
        try { localStorage.setItem(key, mode); } catch (_) {}
        apply();
      });
    });
    root.classList.add('theme-ready');
  });
})();
