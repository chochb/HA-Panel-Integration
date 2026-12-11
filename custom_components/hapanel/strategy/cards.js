// Custom cards of automatic dashboards: the strategy's own card code computes, inside this V8 context,
// which entities a card considers and the standard cards it would build (tiles, headings, texts in the
// user's language). The result goes into the card config as "hp", the app draws the card natively from it
// and only applies the live states. Unknown or failing cards stay unchanged (the app shows its placeholder).
(function () {
  var PH = '__HP__';

  function make(tag, cfg) {
    var C = customElements.get(tag);
    if (!C) return null;
    var el = new C();
    el.setConfig(cfg);
    // own property instead of the reactive setter: no render cycle (there is no DOM here)
    Object.defineProperty(el, 'hass', { value: __hass, writable: true, configurable: true });
    return el;
  }

  // cards the custom card creates (hui-tile-card …): only keep their config
  function capture(fn) {
    var orig = document.createElement;
    document.createElement = function (t) {
      if (/^hui-.*-card$/.test(t)) {
        return { tagName: t, dataset: {}, style: {}, setConfig: function (c) { this.config = c; }, addEventListener: function () {}, remove: function () {} };
      }
      return orig.call(document, t);
    };

    try { return fn(); } finally { document.createElement = orig; }
  }

  function tiles(el, ids) {
    var out = {};
    capture(function () {
      ids.forEach(function (id) { var c = el._getOrCreateTileCard(id); if (c && c.config) out[id] = c.config; });
    });
    return out;
  }

  var HANDLERS = {
    'simon42-summary-card': function (el) {
      el._getRelevantEntities();
      var ids = Array.from(el._relevantEntityIds || []);
      // texts for none / one / many (count placeholder replaced by the app)
      var display = [0, 1, 2].map(function (n) {
        el._count = n;
        var d = el._getDisplayConfig();
        return { icon: d.icon, name: d.name, color: d.color, path: d.path };
      });
      return { entities: ids, display: display };
    },
    'simon42-lights-group-card': function (el) {
      var ids = el._getSourceLightEntities();
      el._cachedSourceIds = new Set(ids);
      return { entities: ids, tiles: tiles(el, ids), heading: el._buildHeadingConfig([PH]) };
    },
    'simon42-covers-group-card': function (el) {
      var ids = el._getFilteredCoverEntities(__hass);
      el._cachedFilteredIds = new Set(ids);
      return { entities: ids, tiles: tiles(el, ids), heading: el._buildHeadingConfig([PH]) };
    },
    // simon42 >= 1.5.1 (#577): one status group (heating / cooling / idle / off) of the climate view. The card's own first
    // update finds the thermostats and the area order; the cards are built for all of them, the app keeps the ones whose
    // live state falls into group_type (simon42 getClimateGroup) and drops area headings without tiles.
    'simon42-climate-group-card': function (el) {
      el.hidden = false;
      el.dispatchEvent = function () { return true; };
      el.willUpdate(new Map([['hass', undefined]]));
      var ids = Array.from(el._cachedClimateIds || []);
      if (!ids.length) return { entities: [], cards: [] };
      el._entities = ids;
      var cards = el._buildCardConfigs();
      // title heading "Label (N)": "(1)" like the other group cards, the app fills in the live count
      var head = cards[0] && cards[0].heading_style === 'title' ? cards.shift() : null;
      if (head) head.heading = String(head.heading).replace(/\(\d+\)\s*$/, '(1)');
      return { entities: ids, heading: head, cards: cards };
    },
  };

  // simon42 M3 fork (chochb/simon42-m3-dashboard-strategy): same cards under own element names, so it runs beside the
  // original. The app knows them under the original type, the integration maps the type after computing "hp".
  var ALIAS = {
    'simon42-m3-summary-card': 'simon42-summary-card',
    'simon42-m3-lights-group-card': 'simon42-lights-group-card',
    'simon42-m3-covers-group-card': 'simon42-covers-group-card',
    'simon42-m3-climate-group-card': 'simon42-climate-group-card',
  };
  Object.keys(ALIAS).forEach(function (t) { HANDLERS[t] = HANDLERS[ALIAS[t]]; });

  // built-in cards whose entity list HA computes at render time from all states (not part of the subscribed config)

  // Grafit (dnlbbrg/grafit-cards): every card renders its regions as HTML from its own model. The card code runs here, the app
  // draws the regions natively and re-reads them when the integration pushes new ones (state changes of the watched entities).
  // Per key the tap is recorded (service call, confirm, navigation, sheet), so the app acts like the card without running it.
  var gSeq = 0;
  function grafitTap(el, id) {
    var rec = { call: null, confirm: null, nav: null, sheet: false };
    var keep = { call: el.call, arm: el.arm, armed: el.armed, open: el.open, nav: el.actions.nav, disp: el.dispatchEvent };
    var conf = null;
    el.call = function (domain, service, data) { rec.call = { domain: domain, service: service, data: data || {} }; return Promise.resolve(); };
    el.arm = function (kid, t) { conf = t; };
    el.armed = function () { return null; };
    el.open = function () { rec.sheet = true; };
    el.actions = Object.assign(Object.create(Object.getPrototypeOf(el.actions)), el.actions, { nav: function (p) { rec.nav = p; } });
    el.dispatchEvent = function (e) { if (e && e.type === 'hass-more-info') rec.sheet = true; return true; };
    try {
      el.actions.key.call(el, id);
      if (conf) {
        rec.confirm = el.t('key.confirm_again', { action: el.t(conf) });
        el.armed = function () { return conf; };
        el.actions.key.call(el, id);
      }
    } catch (e) { rec.err = String(e && e.message || e); }
    el.call = keep.call; el.arm = keep.arm; el.armed = keep.armed; el.open = keep.open; el.dispatchEvent = keep.disp;
    delete el.actions;
    return rec;
  }
  var gEls = {};
  function grafit(el, card, key) {
    el._hass = __hass;
    el._ctx = null;
    // what the hass setter would start: calendars and the weather forecast (answered by the integration, see _settle)
    if (typeof el._sync === 'function') { try { el._sync(); } catch (e) { console.warn('hp sync ' + card.type + ': ' + (e && e.message || e)); } }
    var room = card.type === 'custom:grafit-room';
    // a room renders every key: the app knows the card's width and fits the rows (4 at most) and the "+N" itself
    if (room) { el._size = null; el._size = Object.assign({}, el.size, { contentW: 100000, contentH: null }); }
    // media: every player in the list (the card fits the rows to the height of its left column, the app lays out its columns itself)
    if (card.type === 'custom:grafit-media') el._fitRows = 99;
    var ctx = el.ctx, out = { grafit: String(card.type).slice(7), key: key || 'g' + (gSeq++), live: true };
    if (room) { try { out.more = el.t('room.more_n', { n: '{n}' }); } catch (e) {} }
    gEls[out.key] = { el: el, card: card };
    out.shell = el.shell(ctx);
    out.regions = el.regions(ctx);
    try { out.watch = Array.from(el.watch(ctx) || []); } catch (e) { out.watch = []; }
    var taps = {}, html = Object.keys(out.regions).map(function (k) { return out.regions[k] || ''; }).join('');
    var re = /data-a="key" data-p="([^"]+)"/g, m;
    while ((m = re.exec(html))) if (!taps[m[1]]) taps[m[1]] = grafitTap(el, m[1]);
    out.taps = taps;
    // Grafit 0.1.2: "N batteries low" opens the battery sheet; the app draws it from the sheet model of the card code
    if (html.indexOf('data-a="batteries"') >= 0 && typeof batterySheet === 'function') {
      try { var bs = batterySheet(ctx); out.batteries = { title: bs.title, cap: bs.cap, html: bs.html }; } catch (e) {}
    }
    return out;
  }
  // grafit-cameras (Grafit 0.1.2): the camera images of the Security and room views
  ['grafit-room', 'grafit-card', 'grafit-glance', 'grafit-media', 'grafit-key', 'grafit-cameras'].forEach(function (t) { HANDLERS[t] = grafit; });

  function maintenance() {
    var out = [];
    var ents = __hass.entities || {};
    Object.keys(__hass.states).forEach(function (id) {
      var st = __hass.states[id], dom = id.split('.')[0], dc = (st.attributes || {}).device_class;
      if (ents[id] && ents[id].hidden) return;
      if ((dom === 'sensor' && dc === 'battery') || (dom === 'binary_sensor' && (dc === 'battery' || dc === 'problem'))) out.push(id);
    });
    return out;
  }
  // area card: entities of the area HA looks at (controls per domain / cover device class, sensors, alerts)
  function areaEntities(areaId) {
    var ents = __hass.entities || {}, devs = __hass.devices || {};
    return Object.keys(__hass.states).filter(function (id) {
      var e = ents[id];
      if (!e || e.hidden || e.entity_category) return false;
      var a = e.area_id || (e.device_id && devs[e.device_id] && devs[e.device_id].area_id);
      return a === areaId;
    });
  }
  function dc(id) { return ((__hass.states[id] || {}).attributes || {}).device_class; }
  var AREA_DOMAINS = ['light', 'fan', 'switch', 'cover-shutter', 'cover-blind', 'cover-curtain', 'cover-shade', 'cover-awning',
    'cover-garage', 'cover-gate', 'cover-door', 'cover-window', 'cover-damper'];
  function area(card) {
    if (!card.area) return null;
    var ids = areaEntities(card.area), out = {}, controls = {};
    function member(ctl) {
      return ids.filter(function (id) {
        var d = id.split('.')[0];
        return ctl.indexOf('cover-') === 0 ? d === 'cover' && dc(id) === ctl.slice(6) : d === ctl;
      });
    }
    (card.features || []).forEach(function (f) {
      if (f.type !== 'area-controls') return;
      (Array.isArray(f.controls) ? f.controls : AREA_DOMAINS).forEach(function (c) {
        if (typeof c === 'string' && (AREA_DOMAINS.indexOf(c) >= 0 || c.indexOf('cover-') === 0)) controls[c] = member(c);
      });
    });
    var used = {};
    Object.keys(controls).forEach(function (k) { controls[k].forEach(function (id) { used[id] = 1; }); });
    ids.forEach(function (id) {
      var d = id.split('.')[0], c = dc(id);
      if ((d === 'sensor' && (card.sensor_classes || []).indexOf(c) >= 0) || d === 'climate' || d === 'humidifier' ||
          (d === 'binary_sensor' && (card.alert_classes || []).indexOf(c) >= 0)) used[id] = 1;
    });
    out.entities = Object.keys(used);
    out.controls = controls;
    return out;
  }
  var PLAIN = {
    'home-summary': function (card) {
      return card.summary === 'maintenance' ? { entities: maintenance() } : null;
    },
    'area': area,
  };

  function enrich(card) {
    if (!card || typeof card !== 'object') return;
    var t = typeof card.type === 'string' && card.type.indexOf('custom:') === 0 ? card.type.slice(7) : null;
    var pl = typeof card.type === 'string' && PLAIN[card.type];
    if (pl) {
      try { var r = pl(card); if (r) card.hp = r; } catch (e) { console.warn('hp card ' + card.type + ': ' + (e && e.message || e)); }
    }
    var h = t && HANDLERS[t];
    if (h) {
      try {
        var el = make(t, card);
        if (el) card.hp = h(el, card);
      } catch (e) {
        console.warn('hp card ' + t + ': ' + (e && e.message || e));
      }
      if (ALIAS[t]) card.type = 'custom:' + ALIAS[t];
    }
    ['cards', 'sections', 'badges'].forEach(function (k) { if (Array.isArray(card[k])) card[k].forEach(enrich); });
    if (card.card) enrich(card.card);
    if (card.sidebar) enrich(card.sidebar);
  }

  // live cards: the elements stay in this context; new states re-render only their regions (milliseconds, no strategy run)
  globalThis.__hpLiveCount = function () { return Object.keys(gEls).length; };
  globalThis.__hpLive = function (states) {
    __hass.states = states;
    if (__hass.hass) __hass.hass.states = states;
    var out = {};
    Object.keys(gEls).forEach(function (k) {
      try { out[k] = grafit(gEls[k].el, gEls[k].card, k); } catch (e) { console.warn('hp live ' + k + ': ' + (e && e.message || e)); }
    });
    return JSON.stringify(out);
  };

  // only the changed states (a removed entity as null): a new states object, as HA's frontend hands out on every change
  globalThis.__hpLiveDelta = function (changed) {
    var states = Object.assign({}, __hass.states);
    Object.keys(changed).forEach(function (id) { if (changed[id] === null) delete states[id]; else states[id] = changed[id]; });
    return globalThis.__hpLive(states);
  };

  globalThis.__hpEnrich = function (config) {
    gSeq = 0;
    gEls = {};
    try { (config.views || []).forEach(enrich); } catch (e) { console.warn('hp enrich: ' + e); }
    return config;
  };
})();
