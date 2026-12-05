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
