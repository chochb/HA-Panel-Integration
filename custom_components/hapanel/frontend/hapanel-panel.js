// Seitenleiste „HA Panel“ (Integration ab 0.45.0, HP-084): Konfiguration je Display ohne eigene Entitäten.
// Bereiche: Funktionen (HP-086), Thermostat mit Zeitplan (HP-083), Sprachassistent (HP-085, folgt).
// Spricht nur über hapanel/config/* (config_api.py). Ohne Build-Schritt, reines DOM, Farben aus dem HA-Theme.

const DAYS = [["mon", "Mo"], ["tue", "Di"], ["wed", "Mi"], ["thu", "Do"], ["fri", "Fr"], ["sat", "Sa"], ["sun", "So"]];
const PRESETS = [["comfort", "Komfort"], ["eco", "Eco"], ["sleep", "Nacht"]];
const FEATURE_NAMES = {
  relay_1: "Relais 1", relay_2: "Relais 2", input_1: "Eingang 1 (SW-Klemme)", buttons: "Tasten",
  lux: "Lichtsensor", proximity: "Näherungssensor", temperature: "Temperatursensor", humidity: "Feuchtesensor",
};
const PRESET_COLOR = { comfort: "var(--state-climate-heat-color, #ff8100)", eco: "var(--state-climate-auto-color, #008000)", sleep: "var(--state-climate-cool-color, #2b9af9)" };

const css = `
  :host { display: block; background: var(--primary-background-color); color: var(--primary-text-color); min-height: 100vh; }
  .top { display: flex; align-items: center; gap: 12px; height: var(--header-height, 56px); padding: 0 16px;
         background: var(--app-header-background-color, var(--primary-color)); color: var(--app-header-text-color, #fff); font-size: 20px; }
  .top button { background: none; border: 0; color: inherit; font-size: 24px; cursor: pointer; }
  .wrap { max-width: 1000px; margin: 0 auto; padding: 16px; display: grid; gap: 16px; }
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; }
  .tab { padding: 8px 14px; border-radius: 18px; border: 1px solid var(--divider-color); cursor: pointer; background: var(--card-background-color); }
  .tab.on { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: var(--primary-color); }
  .card { background: var(--card-background-color, #fff); border-radius: var(--ha-card-border-radius, 12px);
          box-shadow: var(--ha-card-box-shadow, none); border: 1px solid var(--divider-color); padding: 16px; }
  h2 { margin: 0 0 12px; font-size: 20px; font-weight: 400; }
  h3 { margin: 16px 0 8px; font-size: 16px; font-weight: 500; }
  .row { display: flex; align-items: center; gap: 12px; min-height: 40px; flex-wrap: wrap; }
  .row label { flex: 1 1 200px; }
  .muted { color: var(--secondary-text-color); font-size: 14px; }
  select, input { font: inherit; color: var(--primary-text-color); background: var(--secondary-background-color, transparent);
                  border: 1px solid var(--divider-color); border-radius: 6px; padding: 6px 8px; }
  input[type=number] { width: 80px; } input[type=time] { width: 110px; }
  button.b { font: inherit; cursor: pointer; border: 0; border-radius: 18px; padding: 8px 16px; background: var(--primary-color); color: var(--text-primary-color, #fff); }
  button.t { font: inherit; cursor: pointer; border: 0; background: none; color: var(--primary-color); padding: 4px 8px; }
  .day { display: grid; grid-template-columns: 40px 1fr; gap: 8px; align-items: start; margin: 6px 0; }
  .bar { position: relative; height: 14px; border-radius: 7px; background: ${PRESET_COLOR.sleep}; opacity: .9; overflow: hidden; }
  .bar div { position: absolute; top: 0; bottom: 0; }
  .blocks .row { min-height: 32px; }
  .err { color: var(--error-color, #db4437); }
  .ok { color: var(--success-color, #43a047); }
  ol { margin: 4px 0 0; padding-left: 20px; } li { margin: 4px 0; }
`;

class HaPanelPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._sel = null;
    this._data = null;
    this._draft = null;
    this._msg = "";
  }

  set hass(h) { const first = !this._hass; this._hass = h; if (first) this._load(); }
  set narrow(n) { this._narrow = n; }

  async _load() {
    try {
      this._data = await this._hass.callWS({ type: "hapanel/config/list" });
      const ids = this._data.displays.map((d) => d.id);
      if (!ids.includes(this._sel)) this._sel = ids[0] || null;
      this._resetDraft();
    } catch (e) { this._msg = `Fehler: ${e.message || e}`; }
    this._render();
  }

  get _dev() { return this._data?.displays.find((d) => d.id === this._sel); }

  _resetDraft() { const d = this._dev; this._draft = d ? JSON.parse(JSON.stringify(d.thermostat)) : null; }

  _el(tag, attrs = {}, ...kids) {
    const e = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
      else if (k === "class") e.className = v;
      else if (v === true) e.setAttribute(k, "");
      else if (v !== false && v != null) { if (k in e && k !== "list") e[k] = v; else e.setAttribute(k, v); }
    }
    for (const c of kids.flat()) if (c != null && c !== false) e.append(c.nodeType ? c : document.createTextNode(String(c)));
    return e;
  }

  _select(value, options, onchange) {
    return this._el("select", { onchange: (ev) => onchange(ev.target.value) },
      options.map(([v, l]) => this._el("option", { value: v, selected: v === value }, l)));
  }

  _render() {
    const r = this.shadowRoot;
    r.innerHTML = "";
    r.append(this._el("style", {}, css));
    r.append(this._el("div", { class: "top" },
      this._el("button", { title: "Menü", onclick: () => this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true })) }, "☰"),
      "HA Panel"));
    const w = this._el("div", { class: "wrap" });
    r.append(w);
    if (!this._data) { w.append(this._el("div", { class: "muted" }, this._msg || "Lädt …")); return; }
    if (!this._data.displays.length) { w.append(this._el("div", { class: "card" }, "Noch kein Display eingerichtet.")); return; }
    w.append(this._el("div", { class: "tabs" }, this._data.displays.map((d) => this._el("div", {
      class: `tab${d.id === this._sel ? " on" : ""}`, onclick: () => { this._sel = d.id; this._resetDraft(); this._msg = ""; this._render(); },
    }, `${d.name}${d.online ? "" : " (getrennt)"}`))));
    const d = this._dev;
    w.append(this._features(d), this._thermostat(d), this._voice(d));
  }

  // --- Funktionen (HP-086) ---
  _features(d) {
    const c = this._el("div", { class: "card" }, this._el("h2", {}, "Funktionen"));
    if (!d.features.length) { c.append(this._el("div", { class: "muted" }, "Keine abwählbaren Funktionen gemeldet (Display noch nicht verbunden?).")); return c; }
    c.append(this._el("div", { class: "muted" }, "Abgewählte Funktionen verlieren ihre Entitäten; das Display liest und meldet sie nicht mehr."));
    const relay = d.thermostat.enabled ? `relay_${(d.thermostat.relay || 0) + 1}` : null;
    for (const f of d.features) {
      const used = f === relay;
      c.append(this._el("div", { class: "row" },
        this._el("label", {}, FEATURE_NAMES[f] || f, used ? this._el("span", { class: "muted" }, " – schaltet das Thermostat") : null),
        this._el("input", { type: "checkbox", checked: !d.off.includes(f), disabled: used, onchange: async (ev) => {
          const off = new Set(d.off);
          if (ev.target.checked) off.delete(f); else off.add(f);
          await this._call({ type: "hapanel/config/features", device_id: d.id, off: [...off] });
        } })));
    }
    return c;
  }

  // --- Thermostat (HP-083) ---
  _thermostat(d) {
    const t = this._draft;
    const set = (k, v) => { t[k] = v; this._dirty = true; this._render(); };
    const c = this._el("div", { class: "card" }, this._el("h2", {}, "Thermostat auf dem Display"));
    const st = d.thermo_state;
    if (st) c.append(this._el("div", { class: "row muted" },
      `Jetzt: ${st.current ?? "–"} °C (${{ ble: "Bluetooth", ha: "HA", display: "Display" }[st.source] || "kein Messwert"})`
      + ` · Soll ${st.target ?? "–"} °C · ${{ heating: "heizt", idle: "aus (Soll erreicht)", off: "aus" }[st.action] || "–"}`
      + ` · ${({ schedule: "Zeitplan", comfort: "Komfort", eco: "Eco", sleep: "Nacht", manual: "Manuell" })[st.preset] || ""}`));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Thermostat einschalten"),
      this._el("input", { type: "checkbox", checked: t.enabled, onchange: (ev) => set("enabled", ev.target.checked) })));
    if (!t.enabled) {
      c.append(this._guide(d));
    }
    if (!d.relays) c.append(this._el("div", { class: "err" }, "Das Display meldet kein Relais."));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Relais (Heizung)"),
      this._select(String(t.relay), Array.from({ length: Math.max(d.relays, 1) }, (_, i) => [String(i), `Relais ${i + 1}`]), (v) => set("relay", Number(v)))));
    const sensors = [["", "– bitte wählen –"], ...this._data.sensors.map((s) => [s.entity_id, `${s.name} (${s.kind === "bthome" ? "BTHome" : "SwitchBot"} ${s.mac})`])];
    if (t.sensor && !this._data.sensors.some((s) => s.entity_id === t.sensor)) sensors.push([t.sensor, `${t.sensor} (nicht lesbar)`]);
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Bluetooth-Sensor"), this._select(t.sensor, sensors, (v) => set("sensor", v))));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Schaltschwelle ± °C"),
      this._el("input", { type: "number", step: "0.1", min: "0.1", max: "2", value: t.hysteresis, onchange: (ev) => set("hysteresis", Number(ev.target.value)) })));
    c.append(this._el("h3", {}, "Voreinstellungen"));
    c.append(this._el("div", { class: "row" }, PRESETS.map(([k, l]) => this._el("span", {}, `${l} `,
      this._el("input", { type: "number", step: "0.5", min: t.min_temp, max: t.max_temp, value: t.presets[k],
        onchange: (ev) => { t.presets[k] = Number(ev.target.value); this._dirty = true; } }), " °C"))));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Außerhalb der Zeitplan-Blöcke"),
      this._select(t.default, PRESETS, (v) => set("default", v))));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Ohne HA-Verbindung Thermostat im Vordergrund"),
      this._el("input", { type: "checkbox", checked: t.offline_front, onchange: (ev) => set("offline_front", ev.target.checked) })));
    c.append(this._el("h3", {}, "Zeitplan"));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Quelle"),
      this._select(t.schedule_source, [["own", "In HA Panel pflegen"], ["helper", "Zeitplan-Helfer (nur lesen)"]], (v) => set("schedule_source", v))));
    if (t.schedule_source === "helper") {
      c.append(this._el("div", { class: "row" }, this._el("label", {}, "Zeitplan-Helfer"),
        this._select(t.helper, [["", "– bitte wählen –"], ...this._data.helpers.map((h) => [h.entity_id, h.name])], (v) => set("helper", v))));
      c.append(this._el("div", { class: "muted" }, "Blöcke des Helfers mit Zusatzdaten „preset: comfort|eco|sleep“ (ohne Angabe: Komfort). Bearbeiten im Helfer; am Display nur Anzeige."));
    } else {
      c.append(this._schedule(t));
    }
    c.append(this._el("div", { class: "row" },
      this._el("button", { class: "b", onclick: () => this._saveThermostat(d) }, "Speichern"),
      this._el("button", { class: "t", onclick: () => { this._resetDraft(); this._dirty = false; this._msg = ""; this._render(); } }, "Verwerfen"),
      this._el("span", { class: this._msg.startsWith("Fehler") ? "err" : "ok" }, this._msg)));
    return c;
  }

  _guide(d) {
    return this._el("div", { class: "muted" }, "Einrichtung:", this._el("ol", {},
      this._el("li", {}, "Bluetooth-Sensor (BTHome, z. B. Shelly BLU H&T, oder SwitchBot Meter) in HA einbinden. Verschlüsselte BTHome-Sensoren gehen noch nicht."),
      this._el("li", {}, "Sensor unten wählen. Das Display liest ihn selbst über Bluetooth, ohne Kopplung; bis zum ersten Funkwert nimmt es den Wert aus HA."),
      this._el("li", {}, "Relais wählen, an dem die Heizung hängt. Der Schalter dieses Relais verschwindet aus HA, das Display schaltet es selbst."),
      this._el("li", {}, "Voreinstellungen und Zeitplan pflegen (oder einen Zeitplan-Helfer wählen), einschalten, Speichern."),
      this._el("li", {}, "HA legt climate.…_thermostat an. Eine bisherige Regelung für dieses Relais (z. B. Generic Thermostat) danach abschalten."),
      this._el("li", {}, `Das Display braucht das Standort-Recht für Bluetooth; die Integration setzt es beim Einschalten per adb (${d.online ? "Display verbunden" : "Display gerade getrennt"}).`)));
  }

  _schedule(t) {
    const box = this._el("div", {});
    box.append(this._el("div", { class: "row muted" }, PRESETS.map(([k, l]) => this._el("span", {},
      this._el("span", { style: `display:inline-block;width:12px;height:12px;border-radius:3px;background:${PRESET_COLOR[k]};vertical-align:middle` }), ` ${l}`))));
    for (const [day, label] of DAYS) {
      const blocks = t.schedule[day] || (t.schedule[day] = []);
      const bar = this._el("div", { class: "bar", style: `background:${PRESET_COLOR[t.default]}` });
      for (const [a, b, p] of blocks) {
        const m = (s) => { const [h, mi] = s.split(":").map(Number); return (h * 60 + mi) / 14.4; };
        bar.append(this._el("div", { style: `left:${m(a)}%;width:${m(b) - m(a)}%;background:${PRESET_COLOR[p]}` }));
      }
      const list = this._el("div", { class: "blocks" }, bar);
      blocks.forEach((blk, i) => list.append(this._el("div", { class: "row" },
        this._el("input", { type: "time", step: "900", value: blk[0], onchange: (ev) => { blk[0] = ev.target.value; this._dirty = true; this._render(); } }),
        "–",
        this._el("input", { type: "time", step: "900", value: blk[1] === "24:00" ? "23:59" : blk[1], onchange: (ev) => { blk[1] = ev.target.value === "23:59" ? "24:00" : ev.target.value; this._dirty = true; this._render(); } }),
        this._select(blk[2], PRESETS, (v) => { blk[2] = v; this._dirty = true; this._render(); }),
        this._el("button", { class: "t", title: "Block löschen", onclick: () => { blocks.splice(i, 1); this._dirty = true; this._render(); } }, "✕"))));
      list.append(this._el("div", { class: "row" },
        this._el("button", { class: "t", onclick: () => {
          const last = blocks[blocks.length - 1];
          const from = last ? last[1] : "06:00";
          if (from >= "24:00") return;
          const h = Math.min(24, Number(from.slice(0, 2)) + 2);
          blocks.push([from, `${String(h).padStart(2, "0")}:${h === 24 ? "00" : from.slice(3)}`, "comfort"]);
          this._dirty = true; this._render();
        } }, "+ Block"),
        day === "mon" ? this._el("button", { class: "t", onclick: () => {
          for (const [dd] of DAYS.slice(1, 5)) t.schedule[dd] = JSON.parse(JSON.stringify(blocks));
          this._dirty = true; this._render();
        } }, "→ Di–Fr übernehmen") : null,
        day === "sat" ? this._el("button", { class: "t", onclick: () => { t.schedule.sun = JSON.parse(JSON.stringify(blocks)); this._dirty = true; this._render(); } }, "→ So übernehmen") : null));
      box.append(this._el("div", { class: "day" }, this._el("strong", {}, label), list));
    }
    return box;
  }

  async _saveThermostat(d) {
    const t = this._draft;
    const changes = { enabled: t.enabled, relay: t.relay, sensor: t.sensor, hysteresis: t.hysteresis, presets: t.presets,
      default: t.default, offline_front: t.offline_front, schedule_source: t.schedule_source, helper: t.helper };
    if (t.schedule_source === "own") changes.schedule = t.schedule;
    if (t.enabled && !t.sensor) { this._msg = "Fehler: bitte einen Sensor wählen."; this._render(); return; }
    if (await this._call({ type: "hapanel/config/thermostat", device_id: d.id, changes })) {
      this._dirty = false;
      this._resetDraft();
      this._msg = d.online ? "Gespeichert, ans Display geschickt." : "Gespeichert; geht beim nächsten Verbinden ans Display.";
      this._render();
    }
  }

  // --- Sprachassistent (HP-085) ---
  _voice(d) {
    const v = d.voice || {};
    const save = (changes) => this._call({ type: "hapanel/config/voice", device_id: d.id, changes });
    const c = this._el("div", { class: "card" }, this._el("h2", {}, "Sprachassistent"));
    c.append(this._el("div", { class: "muted" }, "Das Display hört auf das Aktivwort (erkannt auf dem Display, ab App 1.94) und "
      + "schickt danach die Sprache an den Assistenten von HA. Assistent wählen: Entität „Assistent“ des Displays."));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Sprachassistent einschalten"),
      this._el("input", { type: "checkbox", checked: !!v.enabled, onchange: (ev) => save({ enabled: ev.target.checked }) })));
    if (!v.enabled) return c;
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Aktivwort"),
      this._select(v.wake_word, Object.entries(d.wake_words || {}), (w) => save({ wake_word: w }))));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, `Empfindlichkeit (${v.sensitivity})`),
      this._el("input", { type: "range", min: 0, max: 100, step: 5, value: v.sensitivity,
        onchange: (ev) => save({ sensitivity: Number(ev.target.value) }) })));
    c.append(this._el("div", { class: "muted" }, "Höher: erkennt leiser und weiter weg, aber öfter versehentlich."));
    c.append(this._el("div", { class: "row" }, this._el("label", {}, "Ton beim Aktivwort"),
      this._el("input", { type: "checkbox", checked: !!v.sound, onchange: (ev) => save({ sound: ev.target.checked }) })));
    return c;
  }

  async _call(msg) {
    try {
      const res = await this._hass.callWS(msg);
      const i = this._data.displays.findIndex((x) => x.id === res.id);
      if (i >= 0) this._data.displays[i] = res;
      this._msg = "";
      if (msg.type !== "hapanel/config/thermostat") this._render();
      return true;
    } catch (e) {
      this._msg = `Fehler: ${e.message || e}`;
      this._render();
      return false;
    }
  }
}

customElements.define("hapanel-panel", HaPanelPanel);
