const { test } = require('node:test');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const source = fs.readFileSync(__dirname + '/language.js', 'utf8');

function run({ current = 'en', primary = 'en-US', saved = null, query = '', blocked = false } = {}) {
  let preference = saved, redirected = null, cleaned = null, ready = null;
  const href = 'https://example.com/resume/' + (current === 'ru' ? 'ru/' : '') + query;
  const document = {
    documentElement: { lang: current, classList: { add() {} } },
    addEventListener(name, callback) { ready = callback; },
    querySelectorAll() { return []; },
    getElementById() { return null; }
  };
  vm.runInNewContext(source, {
    URL, document, navigator: { language: primary },
    localStorage: {
      getItem() { if (blocked) throw Error('blocked'); return preference; },
      setItem(k, v) { if (blocked) throw Error('blocked'); preference = v; }
    },
    history: { replaceState(a, b, u) { cleaned = u.href; } },
    window: { location: { href, replace(u) { redirected = u; } } }
  });
  if (ready) ready();
  return { preference, redirected, cleaned };
}
test('Russian primary locales redirect to Russian', () => {
  for (const primary of ['ru', 'ru-RU', 'ru-KZ', 'RU-ru'])
    assert.equal(run({primary}).redirected, 'https://example.com/resume/ru/');
});
test('other primary languages fall back to English', () => {
  for (const primary of ['en-US', 'kk-KZ', '', 'fr-FR'])
    assert.equal(run({primary}).redirected, null);
});
test('saved choice overrides browser preference', () => {
  assert.equal(run({primary:'ru-RU', saved:'en'}).redirected, null);
  assert.equal(run({saved:'ru'}).redirected, 'https://example.com/resume/ru/');
});
test('direct Russian URL is never redirected', () => {
  assert.equal(run({current:'ru', saved:'en'}).redirected, null);
});
test('explicit English choice prevents redirect loops', () => {
  const result = run({primary:'ru-RU', query:'?lang=en&utm_source=test'});
  assert.equal(result.redirected, null);
  assert.equal(result.preference, 'en');
  assert.equal(result.cleaned, 'https://example.com/resume/?utm_source=test');
});
test('explicit selection works with blocked storage', () => {
  const result = run({primary:'ru-RU', query:'?lang=en', blocked:true});
  assert.equal(result.redirected, null);
  assert.equal(result.cleaned, null);
});
test('automatic redirect preserves query and fragment', () => {
  assert.equal(run({primary:'ru', query:'?utm_source=test#experience'}).redirected,
    'https://example.com/resume/ru/?utm_source=test#experience');
});
