// Minimal browser environment for running dashboard strategies outside a browser.
var window = globalThis; var self = globalThis;
globalThis.__pending = []; globalThis.__scripts = {};
globalThis.console = globalThis.console || { log: function(){}, warn: function(){}, error: function(){}, info: function(){}, debug: function(){} };
globalThis.__logs = [];
['log','warn','error','info','debug'].forEach(function(k){ console[k] = function(){ try { __logs.push(k + ': ' + Array.prototype.map.call(arguments, function(a){ return typeof a === 'string' ? a : (a && a.stack) || JSON.stringify(a); }).join(' ')); } catch (e) {} }; });
class EventTarget { addEventListener(){} removeEventListener(){} dispatchEvent(){ return true; } }
class Node extends EventTarget { appendChild(c){ return c; } removeChild(c){ return c; } insertBefore(c){ return c; } }
class Element extends Node {
  constructor(){ super(); this.attributes = {}; this.style = {}; this.children = []; this.childNodes = []; this.classList = { add(){}, remove(){}, toggle(){}, contains(){ return false; } }; }
  setAttribute(k, v){ this.attributes[k] = String(v); } getAttribute(k){ return k in this.attributes ? this.attributes[k] : null; }
  removeAttribute(k){ delete this.attributes[k]; } hasAttribute(k){ return k in this.attributes; }
  attachShadow(){ this.shadowRoot = new ShadowRoot(); return this.shadowRoot; }
  querySelector(){ return null; } querySelectorAll(){ return []; }
}
class HTMLElement extends Element {}
class ShadowRoot extends Node { querySelector(){ return null; } querySelectorAll(){ return []; } }
class HTMLScriptElement extends HTMLElement {}
class DocumentFragment extends Node {}
class CSSStyleSheet { replaceSync(){} replace(){ return Promise.resolve(this); } }
class CustomEvent { constructor(t, o){ this.type = t; this.detail = o && o.detail; } }
class Event { constructor(t){ this.type = t; } }
globalThis.EventTarget = EventTarget; globalThis.Node = Node; globalThis.Element = Element; globalThis.HTMLElement = HTMLElement;
globalThis.ShadowRoot = ShadowRoot; globalThis.DocumentFragment = DocumentFragment; globalThis.CSSStyleSheet = CSSStyleSheet;
globalThis.CustomEvent = CustomEvent; globalThis.Event = Event; globalThis.HTMLScriptElement = HTMLScriptElement;
globalThis.MutationObserver = class { observe(){} disconnect(){} };
globalThis.ResizeObserver = class { observe(){} disconnect(){} unobserve(){} };
globalThis.IntersectionObserver = class { observe(){} disconnect(){} unobserve(){} };
var __head = new Element();
__head.appendChild = function (el) {
  if (el instanceof HTMLScriptElement && el.src) { __pending.push(el.src); __scripts[el.src] = el; }
  return el;
};
class Document extends Node {}
class Text extends Node {}
class Comment extends Node {}
class HTMLTemplateElement extends HTMLElement { constructor(){ super(); this.content = new DocumentFragment(); } }
globalThis.Document = Document; globalThis.Text = Text; globalThis.Comment = Comment; globalThis.HTMLTemplateElement = HTMLTemplateElement;
globalThis.Window = function Window(){};
globalThis.document = {
  head: __head, body: new Element(), documentElement: new Element(),
  createElement: function (t) { var e = t === 'script' ? new HTMLScriptElement() : t === 'template' ? new HTMLTemplateElement() : new HTMLElement(); e.tagName = String(t).toUpperCase(); return e; },
  createComment: function () { return new Node(); }, createTextNode: function () { return new Node(); },
  createTreeWalker: function () { return { currentNode: null, nextNode: function () { return null; } }; },
  importNode: function (n) { return n; }, getElementsByTagName: function () { return []; },
  querySelector: function () { return null; }, querySelectorAll: function () { return []; },
  addEventListener: function () {}, removeEventListener: function () {}, adoptedStyleSheets: [],
};
globalThis.__loaded = function (src, ok) { var el = __scripts[src]; delete __scripts[src]; if (el) { var f = ok ? el.onload : el.onerror; if (f) f({ type: ok ? 'load' : 'error', target: el }); } };
globalThis.location = { href: 'http://localhost/', search: '', pathname: '/', origin: 'http://localhost', protocol: 'http:', host: 'localhost', hostname: 'localhost' };
globalThis.navigator = { userAgent: 'HAPanel', language: 'de-DE', languages: ['de-DE'] };
globalThis.localStorage = { _d: {}, getItem(k){ return k in this._d ? this._d[k] : null; }, setItem(k, v){ this._d[k] = String(v); }, removeItem(k){ delete this._d[k]; } };
globalThis.sessionStorage = globalThis.localStorage;
globalThis.performance = { now: function () { return Date.now(); } };
globalThis.requestAnimationFrame = function (f) { return setTimeout(function () { f(Date.now()); }, 0); };
globalThis.cancelAnimationFrame = function (id) { clearTimeout(id); };
globalThis.matchMedia = function () { return { matches: false, addEventListener(){}, removeEventListener(){}, addListener(){}, removeListener(){} }; };
globalThis.getComputedStyle = function () { return { getPropertyValue: function () { return ''; } }; };
globalThis.addEventListener = function () {}; globalThis.removeEventListener = function () {}; globalThis.dispatchEvent = function () { return true; };
globalThis.URLSearchParams = globalThis.URLSearchParams || class { constructor(){ } has(){ return false; } get(){ return null; } };
(function () {
  var reg = {}, waits = {};
  globalThis.customElements = {
    define: function (n, c) { reg[n] = c; (waits[n] || []).forEach(function (r) { r(c); }); delete waits[n]; },
    get: function (n) { return reg[n]; },
    whenDefined: function (n) { return reg[n] ? Promise.resolve(reg[n]) : new Promise(function (r) { (waits[n] = waits[n] || []).push(r); }); },
    upgrade: function () {},
  };
})();
globalThis.__fetchPending = []; globalThis.__fetchWait = {}; var __fetchId = 0;
globalThis.fetch = function (url) {
  var id = ++__fetchId; __fetchPending.push({ id: id, url: String(url && url.url || url) });
  return new Promise(function (res) { __fetchWait[id] = res; });
};
globalThis.__fetchDone = function (id, r) {
  var f = __fetchWait[id]; delete __fetchWait[id]; if (!f) return;
  f({ ok: r.status === 200, status: r.status, text: function () { return Promise.resolve(r.body); }, json: function () { return Promise.resolve(JSON.parse(r.body || 'null')); } });
};

// ab 2.4.6b1 (#36): QuickJS (HA OS / musl, since integration 2.4.3) has no Intl; V8 does. Strategies and section
// strategies format numbers, dates and lists with it while building the config. Small stand-in, only when missing:
// separators per language, ISO-like dates, English plural/list rules. Output text only ends up in card titles/labels.
if (typeof globalThis.Intl === 'undefined') (function () {
  function lang(l) { l = Array.isArray(l) ? l[0] : l; return String(l || (globalThis.__hassData && __hassData.language) || 'en'); }
  function base(l) { return lang(l).split('-')[0].toLowerCase(); }
  var COMMA = { de: 1, fr: 1, nl: 1, es: 1, it: 1, pl: 1, pt: 1, da: 1, sv: 1, nb: 1, fi: 1, cs: 1, ru: 1, tr: 1 };
  var SPACE = { fr: 1, pl: 1, sv: 1, nb: 1, fi: 1, cs: 1, ru: 1 };
  function tz() { var d = globalThis.__hassData; return (d && ((d.config && d.config.time_zone) || d.time_zone)) || 'UTC'; }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function NumberFormat(l, o) {
    if (!(this instanceof NumberFormat)) return new NumberFormat(l, o);
    this._l = lang(l); o = o || {}; this._o = o; var b = base(l);
    this._dec = COMMA[b] ? ',' : '.'; this._grp = SPACE[b] ? ' ' : (COMMA[b] ? '.' : ',');
  }
  NumberFormat.prototype.format = function (n) {
    var o = this._o; n = Number(n); if (!isFinite(n)) return String(n);
    if (o.style === 'percent') n = n * 100;
    var max = o.maximumFractionDigits != null ? o.maximumFractionDigits : (o.minimumFractionDigits != null ? Math.max(o.minimumFractionDigits, 3) : 3);
    var min = o.minimumFractionDigits != null ? o.minimumFractionDigits : 0;
    var s = Math.abs(n).toFixed(max);
    if (s.indexOf('.') >= 0) { s = s.replace(/0+$/, ''); var f = s.split('.')[1] || ''; while (f.length < min) f += '0'; s = s.split('.')[0] + (f ? '.' + f : ''); }
    var p = s.split('.'); var i = p[0];
    if (o.useGrouping !== false && i.length > 3) i = i.replace(/\B(?=(\d{3})+(?!\d))/g, this._grp);
    var r = (n < 0 ? '-' : '') + i + (p[1] ? this._dec + p[1] : '');
    if (o.style === 'percent') r += COMMA[base(this._l)] ? ' %' : '%';
    else if (o.style === 'unit' && o.unit) r += ' ' + o.unit;
    else if (o.style === 'currency' && o.currency) r += ' ' + o.currency;
    return r;
  };
  NumberFormat.prototype.formatToParts = function (n) { return [{ type: 'literal', value: this.format(n) }]; };
  NumberFormat.prototype.resolvedOptions = function () { return Object.assign({ locale: this._l, numberingSystem: 'latn' }, this._o); };
  function DateTimeFormat(l, o) { if (!(this instanceof DateTimeFormat)) return new DateTimeFormat(l, o); this._l = lang(l); this._o = o || {}; }
  DateTimeFormat.prototype.format = function (d) {
    d = d == null ? new Date() : new Date(d); var o = this._o, out = [];
    var date = o.year || o.month || o.day || o.weekday || o.dateStyle, time = o.hour || o.minute || o.timeStyle;
    if (!date && !time) date = true;
    if (date) out.push(d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()));
    if (time) out.push(pad(d.getHours()) + ':' + pad(d.getMinutes()) + (o.second ? ':' + pad(d.getSeconds()) : ''));
    return out.join(' ');
  };
  DateTimeFormat.prototype.formatToParts = function (d) { return [{ type: 'literal', value: this.format(d) }]; };
  DateTimeFormat.prototype.formatRange = function (a, b) { return this.format(a) + ' – ' + this.format(b); };
  DateTimeFormat.prototype.resolvedOptions = function () { return Object.assign({ locale: this._l, calendar: 'gregory', numberingSystem: 'latn', timeZone: this._o.timeZone || tz(), hourCycle: 'h23' }, this._o); };
  function Collator(l, o) { if (!(this instanceof Collator)) return new Collator(l, o); this._l = lang(l); this._o = o || {}; var self = this; this.compare = function (a, b) { return self._cmp(a, b); }; }
  Collator.prototype._cmp = function (a, b) {
    a = String(a); b = String(b);
    if (this._o.sensitivity === 'base' || this._o.sensitivity === 'accent' || this._o.ignorePunctuation) { a = a.toLowerCase(); b = b.toLowerCase(); }
    if (this._o.numeric) { var na = parseFloat(a), nb = parseFloat(b); if (!isNaN(na) && !isNaN(nb) && na !== nb) return na < nb ? -1 : 1; }
    var la = a.toLowerCase(), lb = b.toLowerCase();
    return la < lb ? -1 : la > lb ? 1 : a < b ? -1 : a > b ? 1 : 0;
  };
  Collator.prototype.resolvedOptions = function () { return Object.assign({ locale: this._l, usage: 'sort', sensitivity: 'variant' }, this._o); };
  function PluralRules(l, o) { if (!(this instanceof PluralRules)) return new PluralRules(l, o); this._l = lang(l); this._o = o || {}; }
  PluralRules.prototype.select = function (n) { return Math.abs(Number(n)) === 1 ? 'one' : 'other'; };
  PluralRules.prototype.resolvedOptions = function () { return { locale: this._l, type: this._o.type || 'cardinal' }; };
  function RelativeTimeFormat(l, o) { if (!(this instanceof RelativeTimeFormat)) return new RelativeTimeFormat(l, o); this._l = lang(l); this._o = o || {}; }
  RelativeTimeFormat.prototype.format = function (v, u) { u = String(u).replace(/s$/, ''); var a = Math.abs(v); var t = a + ' ' + u + (a === 1 ? '' : 's'); return v < 0 ? t + ' ago' : 'in ' + t; };
  RelativeTimeFormat.prototype.formatToParts = function (v, u) { return [{ type: 'literal', value: this.format(v, u) }]; };
  RelativeTimeFormat.prototype.resolvedOptions = function () { return Object.assign({ locale: this._l }, this._o); };
  function ListFormat(l, o) { if (!(this instanceof ListFormat)) return new ListFormat(l, o); this._l = lang(l); this._o = o || {}; }
  ListFormat.prototype.format = function (list) {
    list = Array.from(list || []); if (list.length < 2) return list.join('');
    var and = this._o.type === 'disjunction' ? ' or ' : this._o.type === 'unit' ? ', ' : ' and ';
    return list.slice(0, -1).join(', ') + and + list[list.length - 1];
  };
  ListFormat.prototype.formatToParts = function (list) { return [{ type: 'literal', value: this.format(list) }]; };
  function DisplayNames(l, o) { if (!(this instanceof DisplayNames)) return new DisplayNames(l, o); this._l = lang(l); this._o = o || {}; }
  DisplayNames.prototype.of = function (c) { return String(c); };
  function Segmenter(l, o) { if (!(this instanceof Segmenter)) return new Segmenter(l, o); this._o = o || {}; }
  Segmenter.prototype.segment = function (s) { s = String(s); var g = this._o.granularity === 'word' ? s.split(/(\s+)/) : Array.from(s), i = 0;
    return g.map(function (x) { var r = { segment: x, index: i, input: s, isWordLike: /\S/.test(x) }; i += x.length; return r; }); };
  globalThis.Intl = {
    NumberFormat: NumberFormat, DateTimeFormat: DateTimeFormat, Collator: Collator, PluralRules: PluralRules,
    RelativeTimeFormat: RelativeTimeFormat, ListFormat: ListFormat, DisplayNames: DisplayNames, Segmenter: Segmenter,
    getCanonicalLocales: function (l) { return l == null ? [] : (Array.isArray(l) ? l : [l]).map(String); },
    supportedValuesOf: function () { return []; },
  };
  [NumberFormat, DateTimeFormat, Collator, PluralRules, RelativeTimeFormat, ListFormat, DisplayNames, Segmenter].forEach(function (C) {
    C.supportedLocalesOf = function (l) { return Intl.getCanonicalLocales(l); };
  });
  if (!Number.prototype.toLocaleString || (1234.5).toLocaleString('de') === '1234.5')
    Number.prototype.toLocaleString = function (l, o) { return new NumberFormat(l, o).format(this); };
})();
