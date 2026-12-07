// The `hass` object a dashboard strategy receives, built from data the integration collected.
(function () {
  var d = __hassData;
  var cats = d.entity_categories || {};
  var ents = {};
  (d.display_entities || []).forEach(function (e) {
    ents[e.ei] = {
      entity_id: e.ei, device_id: e.di, area_id: e.ai, labels: e.lb || [], hidden: !!e.hb, name: e.en, icon: e.ic,
      platform: e.pl, translation_key: e.tk, entity_category: e.ec !== undefined ? cats[e.ec] : undefined,
      has_entity_name: !!e.hn, display_precision: e.dp,
    };
  });
  var T = d.translations || {};
  var h = {
    states: d.states, entities: ents, devices: d.devices, areas: d.areas, floors: d.floors, config: d.config,
    panels: d.panels, user: d.user, language: d.language, selectedLanguage: d.language,
    locale: { language: d.language, number_format: 'language', time_format: 'language', date_format: 'language', first_weekday: 'language', time_zone: 'local' },
    themes: { darkMode: false, themes: {} }, selectedTheme: null, services: d.services || {}, resources: {},
    connected: true, suspendWhenHidden: false, enableShortcuts: false, vibrate: false, debugConnection: false, dockedSidebar: 'docked',
  };
  h.localize = function (key, vars) {
    var s = T[key];
    if (s === undefined) return '';
    if (vars && typeof vars === 'object') {
      Object.keys(vars).forEach(function (k) { s = s.split('{' + k + '}').join(String(vars[k])); });
    }
    return s;
  };
  globalThis.__wsPending = []; globalThis.__wsWait = {}; var wsId = 0;
  h.callWS = function (m) { var id = ++wsId; __wsPending.push({ id: id, msg: m }); return new Promise(function (res, rej) { __wsWait[id] = [res, rej]; }); };
  globalThis.__wsDone = function (id, r) { var p = __wsWait[id]; delete __wsWait[id]; if (!p) return; if ('ok' in r) p[0](r.ok); else p[1](r.err); };
  var btLoaded = {};
  h.loadBackendTranslation = function (category, integration) {
    var ints = integration === undefined ? [] : Array.isArray(integration) ? integration : [integration];
    var key = category + ':' + ints.join(',');
    if (btLoaded[key]) return btLoaded[key];
    var m = { type: 'frontend/get_translations', language: d.language, category: category };
    if (ints.length) m.integration = ints;
    btLoaded[key] = h.callWS(m).then(function (r) {
      var res = (r && r.resources) || {};
      Object.keys(res).forEach(function (k) { if (T[k] === undefined) T[k] = res[k]; });
      return h.localize;
    }, function () { return h.localize; });
    return btLoaded[key];
  };
  h.loadFragmentTranslation = function () { return Promise.resolve(h.localize); };
  h.callService = function () { return Promise.reject(new Error('not available')); };
  // calendars like the REST API (the integration asks calendar.get_events); everything else is not available here
  h.callApi = function (method, path) {
    if (method === 'GET' && /^calendars\/[^/?]+\?/.test(String(path))) return h.callWS({ type: '__api', path: String(path) });
    return Promise.reject(new Error('not available'));
  };
  h.fetchWithAuth = function () { return Promise.reject(new Error('not available')); };
  h.hassUrl = function (p) { return p || ''; };
  var SUBS = ['weather/subscribe_forecast', 'todo/item/subscribe'];
  h.connection = {
    haVersion: d.config.version,
    subscribeEvents: function () { return Promise.resolve(function () {}); },
    // forecast and to-do items: the first event comes from the integration (the background refresh renders again later)
    subscribeMessage: function (cb, msg) {
      if (msg && SUBS.indexOf(msg.type) >= 0) {
        h.callWS({ type: '__sub', msg: msg }).then(function (ev) { try { cb(ev); } catch (e) { console.warn('hp sub ' + msg.type + ': ' + e); } }, function () {});
      }
      return Promise.resolve(function () {});
    },
    sendMessagePromise: function (m) { return h.callWS(m); },
    addEventListener: function () {}, removeEventListener: function () {},
  };
  // like the frontend: a number with its unit in the user's number format, otherwise the translated state word
  var ST = d.state_translations || {};
  var DEC = (d.language || 'en').split('-')[0];
  h.formatEntityState = function (s, st) {
    if (!s) return '';
    var v = st !== undefined ? String(st) : s.state;
    var id = s.entity_id || '', dom = id.split('.')[0], a = s.attributes || {}, e = ents[id] || {};
    if (v === 'unavailable' || v === 'unknown') return ST['component.' + dom + '.entity_component._.state.' + v] || T['state.default.' + v] || v;
    if (v !== '' && isFinite(Number(v)) && (a.unit_of_measurement || dom === 'sensor' || dom === 'number' || dom === 'input_number')) {
      var n = Number(v), dp = e.display_precision;
      var txt;
      try { txt = n.toLocaleString(DEC, dp !== undefined ? { minimumFractionDigits: dp, maximumFractionDigits: dp } : { maximumFractionDigits: 2 }); } catch (x) { txt = String(n); }
      var u = a.unit_of_measurement;
      return u ? txt + (u === '%' ? (DEC === 'de' ? '\u00a0%' : '%') : u === '°' ? '°' : '\u00a0' + u) : txt;
    }
    var dc = a.device_class;
    if (e.translation_key && e.platform) {
      var k = ST['component.' + e.platform + '.entity.' + dom + '.' + e.translation_key + '.state.' + v];
      if (k) return k;
    }
    return (dc && ST['component.' + dom + '.entity_component.' + dc + '.state.' + v])
      || ST['component.' + dom + '.entity_component._.state.' + v] || v;
  };
  h.formatEntityAttributeValue = function (s, a, v) { return v !== undefined ? String(v) : s && s.attributes ? String(s.attributes[a]) : ''; };
  h.formatEntityAttributeName = function (s, a) { return a; };
  h.formatEntityName = function (s) { return s && s.attributes && s.attributes.friendly_name || ''; };
  globalThis.__hass = h;
})();
