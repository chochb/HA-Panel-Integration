/*
 * Texte der Seite „Wanddisplays“ in der Sprache des HA-Benutzers (Profil), Rückfall Englisch.
 * Weitere Sprache: Datei <code>.ts nach dem Muster von de.ts anlegen und unten in LANGS eintragen.
 * Fehlende Schlüssel fallen auf Englisch zurück (Partial<Strings> genügt).
 * Plural: Wert als { one, other, … } (Kategorien von Intl.PluralRules), Zahl im Platzhalter {n}.
 */
/// <reference types="vite/client" />
import { en, type Key, type Msg, type Strings } from "./en";
import { de } from "./de";

const FALLBACK = "en";
const LANGS: Record<string, Partial<Strings>> = { en, de };

/**
 * Fehlertexte der Integration: einzige Quelle sind die exceptions in custom_components/hapanel/translations/<sprache>.json
 * (dieselben Schlüssel schickt die Integration als translation_key). Beim Build eingebunden, als err_<key> nachgeschlagen.
 */
const EXCEPTIONS: Record<string, Record<string, string>> = Object.fromEntries(
  Object.entries(
    // nur der Teil exceptions (benannter Export des JSON-Moduls), nicht die ganze Datei
    import.meta.glob<Record<string, { message?: string }> | undefined>("../../../custom_components/hapanel/translations/*.json", {
      eager: true,
      import: "exceptions",
    }),
  ).map(([path, json]) => [
    path.replace(/^.*\/|\.json$/g, ""),
    Object.fromEntries(Object.entries(json ?? {}).map(([k, v]) => [`err_${k}`, v.message ?? ""])),
  ]),
);

/* eslint-disable @typescript-eslint/no-explicit-any */

/** HA-Sprachcode (z. B. de, en-GB, pt-BR) auf eine vorhandene Sprache abbilden. */
export function langOf(hass: any): string {
  const tag = String(hass?.locale?.language ?? hass?.language ?? FALLBACK).replace("_", "-");
  if (tag in LANGS) return tag;
  const base = tag.split("-")[0].toLowerCase();
  return base in LANGS ? base : FALLBACK;
}

export type Params = Record<string, string | number>;

export interface Translator {
  (key: Key, params?: Params): string;
  /** Sprachcode für Intl/toLocale* (vorhandene Sprache, nicht die rohe HA-Angabe). */
  lang: string;
  /** Schlüssel, der nicht sicher existiert (z. B. Kartentypen); undefined, wenn es ihn nicht gibt. */
  opt(key: string, params?: Params): string | undefined;
}

function fill(tpl: string, params?: Params): string {
  return params ? tpl.replace(/\{(\w+)\}/g, (m, k: string) => (k in params ? String(params[k]) : m)) : tpl;
}

function pick(msg: Msg, lang: string, params?: Params): string {
  if (typeof msg === "string") return msg;
  const n = Number(params?.n);
  const cat = Number.isFinite(n) ? new Intl.PluralRules(lang).select(n) : "other";
  return msg[cat as keyof typeof msg] ?? msg.other;
}

/**
 * Fehlertext für die Anzeige: Fehler der Integration tragen translation_key (+ translation_placeholders);
 * dazu gibt es err_<key> (aus translations/<sprache>.json, siehe EXCEPTIONS). Sonst (andere Fehler, ältere Integration) der Rohtext.
 */
export function errText(e: unknown, t: Translator): string {
  const err = e as { message?: string; translation_key?: string; translation_placeholders?: Params } | undefined;
  const own = err?.translation_key ? t.opt(`err_${err.translation_key}`, err.translation_placeholders ?? {}) : undefined;
  return own ?? err?.message ?? (typeof e === "string" ? e : JSON.stringify(e));
}

const cache = new Map<string, Translator>();

export function translator(hass: any): Translator {
  const lang = langOf(hass);
  const hit = cache.get(lang);
  if (hit) return hit;
  const table = { ...EXCEPTIONS[lang], ...LANGS[lang] } as Record<string, Msg | undefined>;
  const base = { ...EXCEPTIONS[FALLBACK], ...en } as Record<string, Msg | undefined>;
  const opt = (key: string, params?: Params): string | undefined => {
    const own = table[key];
    const msg = own ?? base[key];
    return msg === undefined ? undefined : fill(pick(msg, own ? lang : FALLBACK, params), params);
  };
  const t = ((key: Key, params?: Params) => opt(key, params) ?? key) as Translator;
  t.lang = lang;
  t.opt = opt;
  cache.set(lang, t);
  return t;
}
