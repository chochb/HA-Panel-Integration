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
  };

  // built-in cards whose entity list HA computes at render time from all states (not part of the subscribed config)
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
  var PLAIN = {
    'home-summary': function (card) {
      return card.summary === 'maintenance' ? { entities: maintenance() } : null;
    },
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
        if (el) card.hp = h(el);
      } catch (e) {
        console.warn('hp card ' + t + ': ' + (e && e.message || e));
      }
    }
    ['cards', 'sections', 'badges'].forEach(function (k) { if (Array.isArray(card[k])) card[k].forEach(enrich); });
    if (card.card) enrich(card.card);
    if (card.sidebar) enrich(card.sidebar);
  }

  globalThis.__hpEnrich = function (config) {
    try { (config.views || []).forEach(enrich); } catch (e) { console.warn('hp enrich: ' + e); }
    return config;
  };
})();
