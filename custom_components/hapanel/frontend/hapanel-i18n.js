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
