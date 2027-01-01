import assert from 'node:assert/strict';
import { test } from 'node:test';
import { readFileSync, readdirSync } from 'node:fs';
import { LANGUAGES, SOURCE, resolveLanguage, setCatalog, translate } from '../custom_components/hapanel/frontend/hapanel-i18n.js';

const dir = new URL('../custom_components/hapanel/frontend/i18n/', import.meta.url);
const catalogs = Object.fromEntries(readdirSync(dir).filter((f) => f.endsWith('.json'))
  .map((f) => [f.slice(0, -5), JSON.parse(readFileSync(new URL(f, dir), 'utf8'))]));
for (const [language, messages] of Object.entries(catalogs)) setCatalog(language, messages);
const messages = catalogs.en;

test('locale selection supports regional profiles, explicit override and English fallback', () => {
  assert.equal(resolveLanguage('auto', 'fr-CA'), 'fr');
  assert.equal(resolveLanguage('', 'de_DE'), 'de');
  assert.equal(resolveLanguage('en', 'fr'), 'en');
  assert.equal(resolveLanguage('auto', 'sv'), 'en');
  assert.equal(resolveLanguage('auto', 'nl-BE'), 'nl');
  assert.equal(resolveLanguage(null, null), 'en');
});

test('one file per language, listed in LANGUAGES, with the same keys and placeholders as English', () => {
  const fields = s => [...s.matchAll(/\{\d+\}/g)].map(x => x[0]).sort();
  assert.deepEqual(Object.keys(catalogs).sort(), LANGUAGES.map(([code]) => code).filter((c) => c !== SOURCE).sort());
  for (const [language, catalog] of Object.entries(catalogs)) {
    assert.deepEqual(Object.keys(catalog).sort(), Object.keys(messages).sort(), language);
    for (const [source, value] of Object.entries(catalog)) {
      assert.equal(typeof value, 'string', `${language}: ${source}`);
      assert.ok(value.trim(), `${language}: ${source}`);
      assert.deepEqual(fields(value), fields(source), `${language}: ${source}`);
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
globalThis.customElements = { get: () => undefined, define: (_name, cls) => { Panel = cls; } };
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
  assert.equal(p._labels.AREAS[2][1], 'Écran');
  assert.equal(panel()._language, 'fr');
  assert.equal(panel('bob')._language, 'en');
  p._hass.user.id = 'bob';
  assert.equal(p._labels.AREAS[2][1], 'Screen');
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
  assert.equal(fr._wikiRef(fr._t('Aufwecken und wach halten')), 'Screen#wake');
  assert.equal(en._wikiRef(en._t('Fernwartung')), 'Stargate-and-Uninstall#remote-maintenance');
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

test('all labels of built-in lists and help texts have catalog entries', () => {
  const p = panel('labels', 'de');
  const missing = new Set();
  const visit = (v) => {
    if (typeof v === 'string') { if (/[A-Za-zÄÖÜäöüß]{2}/.test(v) && !Object.hasOwn(messages, v)) missing.add(v); }
    else if (v instanceof Set) [...v].forEach(visit);
    else if (Array.isArray(v)) v.forEach((x, i) => (Array.isArray(v[0]) || typeof v[0] !== 'string' || i > 0 || v.length !== 2 ? visit(x) : null));
    else if (v && typeof v === 'object') Object.values(v).forEach(visit);
  };
  const labels = p._labels;
  for (const [key, value] of Object.entries(labels)) {
    if (key === 'CARD_MENU') Object.keys(value).forEach(visit);
    else visit(value);
  }
  assert.deepEqual([...missing], []);
});

test('help tooltips are split into paragraphs and "choice: explanation" lists in every language', async () => {
  const { helpBlocks, splitSentences } = await import('../custom_components/hapanel/frontend/hapanel-i18n.js');
  assert.deepEqual(helpBlocks('Kurz und knapp.'), [{ p: 'Kurz und knapp.' }]);
  assert.deepEqual(splitSentences('Ein Modus, z. B. Schlafen: dunkel. Danach e.g. Sleep weiter.'), ['Ein Modus, z. B. Schlafen: dunkel.', 'Danach e.g. Sleep weiter.']);
  const weather = 'Gilt nur für das Wetter im Bildschirmschoner (Live-Badges und Live-Aktivitäten öffnen die Karte aus der Mitteilung, sonst Mehr-Infos). Karte: die gewählte Karte mit der angetippten Wetter-Entität als Pop-up, Einstellungen von der ersten Karte dieses Typs im Dashboard. Seite: wechselt auf die gewählte Ansicht.';
  const blocks = helpBlocks(weather);
  assert.equal(blocks.length, 2);
  assert.deepEqual(blocks[1].ul.map((li) => li.label), ['Karte', 'Seite']);
  for (const [language, catalog] of Object.entries(catalogs)) {
    const value = catalog[weather];
    assert.deepEqual(helpBlocks(value)[1].ul.length, 2, language);
  }
  // explicit structure: line = paragraph, "• " = list item
  assert.deepEqual(helpBlocks('Intro\n• A: eins\n• zwei'), [{ p: 'Intro' }, { ul: [{ label: 'A', sep: ':', text: 'eins' }, { label: null, text: 'zwei' }] }]);
  // no text is lost in any language
  for (const [language, catalog] of Object.entries({ ...catalogs, de: Object.fromEntries(Object.keys(messages).map((k) => [k, k])) })) {
    for (const value of Object.values(catalog)) {
      const flat = helpBlocks(value).flatMap((b) => b.ul ? b.ul.map((li) => (li.label ? `${li.label}${li.sep} ` : '') + li.text) : [b.p]).join(' ');
      assert.equal(flat.replace(/\s+/g, ' '), value.trim().replace(/\s+/g, ' '), `${language}: ${value}`);
    }
  }
});
