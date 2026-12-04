import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync } from 'node:fs';
import { messages, resolveLanguage, translate } from '../custom_components/hapanel/frontend/hapanel-i18n.js';

test('locale selection supports regional profiles, explicit override and English fallback', () => {
  assert.equal(resolveLanguage('auto', 'fr-CA'), 'fr');
  assert.equal(resolveLanguage('', 'de_DE'), 'de');
  assert.equal(resolveLanguage('en', 'fr'), 'en');
  assert.equal(resolveLanguage('auto', 'nl'), 'en');
  assert.equal(resolveLanguage(null, null), 'en');
});

test('every message has English and French text with the same placeholders', () => {
  const fields = s => [...s.matchAll(/\{\d+\}/g)].map(x => x[0]).sort();
  for (const [source, values] of Object.entries(messages)) {
    assert.equal(values.length, 2, source);
    for (const value of values) {
      assert.ok(value.trim(), source);
      assert.deepEqual(fields(value), fields(source), source);
    }
  }
});

test('all direct translation calls have catalog entries', () => {
  const source = readFileSync(new URL('../custom_components/hapanel/frontend/hapanel-panel.js', import.meta.url), 'utf8');
  for (const match of source.matchAll(/this\._(?:t|svgText)\("((?:\\.|[^"\\])*)"/g)) {
    const key = JSON.parse('"' + match[1] + '"');
    assert.ok(Object.hasOwn(messages, key), key);
  }
});

test('interpolation preserves user values, including replacement syntax and markup', () => {
  assert.equal(translate('en', 'Fehler: {0}', '$& <Cuisine> {1}'), 'Error: $& <Cuisine> {1}');
  assert.equal(translate('fr', 'Zeitplan übernehmen ({0} Displays)', 2), 'Appliquer le programme (2 écrans)');
  assert.equal(translate('de', 'Fehler: {0}', 'x'), 'Fehler: x');
  assert.equal(translate('fr', 'User-defined name'), 'User-defined name');
});

let Panel;
globalThis.HTMLElement = class { addEventListener() {} attachShadow() { this.shadowRoot = { querySelectorAll: () => [], addEventListener() {} }; } };
globalThis.customElements = { define: (_name, cls) => { Panel = cls; } };
const storage = new Map();
globalThis.localStorage = { getItem: key => storage.get(key) ?? null, setItem: (key, value) => storage.set(key, value) };
await import('../custom_components/hapanel/frontend/hapanel-panel.js');
function panel(user = 'alice', language = 'en') {
  const p = new Panel();
  p._hass = { user: { id: user }, locale: { language } };
  return p;
}

test('choice is persisted, isolated by user, and translated caches refresh', () => {
  storage.clear();
  const p = panel();
  let changed;
  p._select = (value, options, change) => { changed = change; return { setAttribute() {} }; };
  p._el = () => ({});
  p._render = () => {};
  p._languageControl();
  changed('fr');
  assert.equal(storage.get('hapanel.language.alice'), 'fr');
  assert.equal(p._labels.AREAS[1][1], 'Écran');
  assert.equal(panel()._language, 'fr');
  assert.equal(panel('bob')._language, 'en');
  p._hass.user.id = 'bob';
  assert.equal(p._labels.AREAS[1][1], 'Screen');
  p._hass.locale.language = 'de';
  assert.equal(p._language, 'de');
});

test('language changes leave option IDs and entity values unchanged', () => {
  storage.clear();
  const en = panel('alice', 'en'), fr = panel('bob', 'fr');
  for (const key of ['DAYS', 'PRESETS', 'TEMPS', 'AREAS', 'AUTO_SOURCES']) {
    assert.deepEqual(en._labels[key].map(x => x[0]), fr._labels[key].map(x => x[0]));
  }
  assert.equal(fr._svgText('Fehler: {0}', '<b>"x" & y</b>'), 'Erreur : &lt;b&gt;&quot;x&quot; &amp; y&lt;/b&gt;');
  assert.match(fr._gfxWake(), /Proximité : veille/);
});

test('unavailable storage still allows an in-memory language choice', () => {
  const saved = globalThis.localStorage;
  globalThis.localStorage = { getItem() { throw Error('blocked'); }, setItem() { throw Error('blocked'); } };
  try {
    const p = panel('private', 'fr');
    assert.equal(p._language, 'fr');
    p._languageChoice = 'en';
    assert.equal(p._language, 'en');
  } finally { globalThis.localStorage = saved; }
});

test('built-in options use the chosen language without translating custom names', () => {
  const fr = panel('option-test', 'fr');
  assert.equal(fr._optionLabel('theme', 'system'), 'Sélectionné par le serveur');
  assert.equal(fr._optionLabel('theme', 'default'), 'Par défaut');
  assert.equal(fr._optionLabel('theme', 'My theme'), 'My theme');
  assert.equal(fr._optionLabel('theme_mode', 'dark'), 'Sombre');
});
