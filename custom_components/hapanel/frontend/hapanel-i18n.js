// Translations of the HA Panel sidebar. German is the source language: the German UI text is the lookup key.
// One file per language in ./i18n/<code>.json ({"German text": "translation"}); missing entries fall back to English,
// then to German. Adding a language: create i18n/<code>.json from en.json and add one line to LANGUAGES.
// Values supplied by users and API identifiers are never translated.

export const SOURCE = 'de';
export const LANGUAGES = [
  ['en', 'English'],
  ['de', 'Deutsch'],
  ['fr', 'Français'],
  ['nl', 'Nederlands'],
  ['es', 'Español'],
  ['it', 'Italiano'],
  ['pl', 'Polski'],
  ['sk', 'Slovenčina'],
];

const catalogs = { [SOURCE]: {} };
const pending = {};
let version = null;

/** Version of the panel script (?v=…), so that updated language files are not served from the browser cache. */
export function setVersion(v) { version = v || null; }

export function resolveLanguage(choice, profile) {
  const tag = (choice && choice !== 'auto' ? choice : profile || 'en').toLowerCase().replace('_', '-').split('-')[0];
  return LANGUAGES.some(([code]) => code === tag) ? tag : 'en';
}

/** Sets the catalog of a language (tests, preloading). */
export function setCatalog(language, messages) { catalogs[language] = messages || {}; }

export function hasCatalog(language) { return language === SOURCE || (!!catalogs[language] && !!catalogs.en); }

/** Loads the catalog of the language plus the English fallback; resolves to true when something new arrived. */
export async function loadCatalog(language) {
  const wanted = [...new Set([language, 'en'])].filter((l) => l !== SOURCE && LANGUAGES.some(([code]) => code === l));
  const got = await Promise.all(wanted.map((l) => {
    if (catalogs[l]) return false;
    pending[l] ||= fetch(new URL(`./i18n/${l}.json${version ? `?v=${version}` : ''}`, import.meta.url))
      .then((r) => (r.ok ? r.json() : {})).catch(() => ({}))
      .then((m) => { catalogs[l] = m; delete pending[l]; return true; });
    return pending[l];
  }));
  return got.some(Boolean);
}

export function translate(language, message, ...values) {
  const text = language === SOURCE ? message : catalogs[language]?.[message] ?? catalogs.en?.[message] ?? message;
  return text.replace(/\{(\d+)\}/g, (placeholder, index) => index < values.length ? String(values[index]) : placeholder);
}

// ab 3.2.7b2: Hilfetexte (Tooltips) gegliedert statt Fließtext. Sprachunabhängig, damit die Übersetzungen bleiben:
// jeder Satz ein eigener Absatz (sehr kurze Sätze hängen am vorigen), zwei oder mehr Sätze in Folge der Form
// „Wahl: Erklärung“ werden eine Aufzählung. Ein Text mit Zeilenumbrüchen gibt die Gliederung selbst vor
// (Zeile = Absatz, „• “ oder „- “ am Zeilenanfang = Listenpunkt). Kurze Texte bleiben ein Absatz.
// Ergebnis: [{ p: "…" } | { ul: [{ label: "…" | null, sep: ":" | " :", text: "…" }] }]
const ABBREVIATIONS = new Set(['z', 'b', 'd', 'h', 'u', 'a', 'bzw', 'ca', 'usw', 'evtl', 'ggf', 'inkl', 'max', 'min', 'nr', 'vgl', 'sog',
  'e', 'g', 'i', 'etc', 'approx', 'vs', 'incl', 'ex', 'p', 'c', 'bijv', 'o', 'w', 'es', 'np', 'tzn', 'm', 'in', 'np', 'napr', 't', 'j', 'tj', 'resp', 'cca', 'zb', 'dr', 'st', 'mr']);
const SHORT_HELP = 120;
const SHORT_SENTENCE = 40;

export function splitSentences(text) {
  const out = [];
  let start = 0;
  for (const m of text.matchAll(/[.!?…][)“”"»]?\s+(?=[\p{Lu}„"«¿¡(\d])/gu)) {
    const end = m.index + m[0].trimEnd().length;
    const word = (text.slice(start, m.index).match(/[\p{L}]+$/u) || [''])[0].toLowerCase();
    if (text[m.index] === '.' && word && word.length <= 6 && ABBREVIATIONS.has(word) && !/\.[)“”"»]/.test(m[0])) continue;
    out.push(text.slice(start, end).trim());
    start = m.index + m[0].length;
  }
  if (start < text.length) out.push(text.slice(start).trim());
  return out.filter(Boolean);
}

function labelItem(sentence) {
  const m = sentence.match(/^([^:.!?;„“"]{1,32}):\s+(\S[\s\S]*)$/u);
  // Französisch: Leerzeichen vor dem Doppelpunkt bleibt (sep)
  return m && m[1].trim().split(/\s+/).length <= 4 ? { label: m[1].trim(), sep: /\s$/u.test(m[1]) ? ' :' : ':', text: m[2] } : null;
}

export function helpBlocks(text) {
  text = String(text ?? '').trim();
  if (!text) return [];
  if (text.includes('\n')) {
    const blocks = [];
    for (const line of text.split('\n').map((l) => l.trim()).filter(Boolean)) {
      const item = line.match(/^[•\-–]\s+(.*)$/u);
      if (!item) { blocks.push({ p: line }); continue; }
      const li = labelItem(item[1]) || { label: null, text: item[1] };
      if (blocks.at(-1)?.ul) blocks.at(-1).ul.push(li); else blocks.push({ ul: [li] });
    }
    return blocks;
  }
  const sentences = splitSentences(text);
  const items = sentences.map(labelItem);
  // Listenpunkt, wenn ein weiterer „Wahl:“-Satz direkt oder nach einem Zwischensatz folgt bzw. vorausgeht
  const listed = items.map((it, i) => !!it && [-2, -1, 1, 2].some((d) => !!items[i + d]));
  if (text.length <= SHORT_HELP && !listed.some(Boolean)) return [{ p: text }];
  const blocks = [];
  sentences.forEach((s, i) => {
    const last = blocks.at(-1);
    if (listed[i]) { if (last?.ul) last.ul.push(items[i]); else blocks.push({ ul: [items[i]] }); return; }
    // Zwischensatz zwischen zwei Listenpunkten gehört zum vorigen Punkt
    if (last?.ul && listed[i + 1]) { last.ul.at(-1).text += ` ${s}`; return; }
    if (last?.p !== undefined && !items[i] && (s.length < SHORT_SENTENCE || last.p.length < SHORT_SENTENCE)) last.p += ` ${s}`;
    else blocks.push({ p: s });
  });
  return blocks;
}
