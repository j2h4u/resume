(() => {
  'use strict';
  const key = 'resume-language';
  const root = document.documentElement;
  const current = root.lang;
  const valid = value => value === 'en' || value === 'ru';
  function readPreference() {
    try { return localStorage.getItem(key); } catch (_) { return null; }
  }
  function remember(value) {
    try { localStorage.setItem(key, value); } catch (_) {}
  }
  function preferredLanguage(saved, primary) {
    if (valid(saved)) return saved;
    return /^ru(?:-|$)/i.test(primary || '') ? 'ru' : 'en';
  }
  // Explicit navigation carries a one-time marker, even if storage is blocked.
  const url = new URL(window.location.href);
  const explicit = url.searchParams.get('lang');
  if (explicit === current) {
    remember(current);
    url.searchParams.delete('lang');
    // Keep the marker if storage is unavailable, so refreshing respects the choice.
    if (readPreference() === current) {
      history.replaceState(null, '', url);
    }
  } else if (current === 'en' && preferredLanguage(readPreference(), navigator.language) === 'ru') {
    const target = new URL('ru/', url);
    target.search = url.search;
    target.hash = url.hash;
    window.location.replace(target.href);
    return;
  }

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.language-switch a[hreflang]').forEach(link => {
      const target = new URL(link.href);
      target.searchParams.set('lang', link.hreflang);
      link.href = target.href;
    });
    const select = document.getElementById('resume-language');
    if (select) {
      select.addEventListener('change', () => {
        const target = new URL(select.value, window.location.href);
        const language = select.selectedOptions[0].textContent.trim().toLowerCase();
        if (!valid(language)) return;
        remember(language);
        target.searchParams.set('lang', language);
        window.location.assign(target.href);
      });
    }
    root.classList.add('language-ready');
  });
})();
