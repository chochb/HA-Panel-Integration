// HA Panel: Karte „Termine & To-dos“ (custom:hapanel-agenda-card), ab Integration 3.2.2b4.
// Zeigt Termine aus Kalendern und To-dos aus Listen nur in ihrem Anzeigefenster:
// ab „show_before“ vor Beginn/Fälligkeit bis „show_after“ nach Ende (oder Beginn, until: start).
// Je Eintrag überschreibbar per Zeile in der Beschreibung: [anzeige -1d +2h] bzw. [show -1d +2h],
// [anzeige immer] / [show always] = immer zeigen (z. B. To-do ohne Fälligkeit).
// Die App rendert die Karte nativ (karten/AgendaCard.kt) – Regeln hier und dort gleich halten.
(() => {
  if (customElements.get("hapanel-agenda-card")) return;

  const TEXT = {
    en: {
      name: "HA Panel: Events & to-dos", desc: "Shows calendar events and to-dos only within their display window.",
      today: "Today", tomorrow: "Tomorrow", yesterday: "Yesterday", allDay: "All day", until: "until",
      overdue: "Overdue", due: "Due", nothing: "Nothing coming up", noSource: "Choose at least one calendar or to-do list.",
      f_title: "Title", f_calendars: "Calendars", f_todos: "To-do lists", f_show_before: "Show from (before start / due)",
      f_show_after: "Show until (after end / due)", f_until: "Count 'show until' from", f_until_end: "End of the event",
      f_until_start: "Start of the event", f_todo_without_due: "To-dos without due date", f_hide: "Hide", f_show: "Always show",
      f_keep_overdue: "Keep overdue to-dos until done", f_show_description: "Show description",
      f_hide_when_empty: "Hide card when nothing is due", f_max_items: "Max. entries (0 = all)", f_days_ahead: "Look ahead (days)",
    },
    de: {
      name: "HA Panel: Termine & To-dos", desc: "Zeigt Termine und To-dos nur in ihrem Anzeigezeitraum.",
      today: "Heute", tomorrow: "Morgen", yesterday: "Gestern", allDay: "Ganztägig", until: "bis",
      overdue: "Überfällig", due: "Fällig", nothing: "Nichts anstehend", noSource: "Mindestens einen Kalender oder eine To-do-Liste wählen.",
      f_title: "Titel", f_calendars: "Kalender", f_todos: "To-do-Listen", f_show_before: "Anzeigen ab (vor Beginn / Fälligkeit)",
      f_show_after: "Anzeigen bis (nach Ende / Fälligkeit)", f_until: "„Anzeigen bis“ gerechnet ab", f_until_end: "Ende des Termins",
      f_until_start: "Beginn des Termins", f_todo_without_due: "To-dos ohne Fälligkeit", f_hide: "Ausblenden", f_show: "Immer zeigen",
      f_keep_overdue: "Überfällige To-dos bis erledigt zeigen", f_show_description: "Beschreibung zeigen",
      f_hide_when_empty: "Karte ausblenden, wenn nichts ansteht", f_max_items: "Max. Einträge (0 = alle)", f_days_ahead: "Vorschau (Tage)",
    },
  };
  function lang(hass) {
    const l = (hass?.locale?.language || hass?.language || navigator.language || "en").slice(0, 2);
    return l === "de" ? "de" : "en";
  }
  function t(hass, key) {
    return TEXT[lang(hass)][key] ?? TEXT.en[key] ?? key;
  }

  const MIN = 60000;
  const PALETTE = ["#44739e", "#984ea3", "#00d2d5", "#ff7f00", "#af8d00", "#7f80cd", "#b3e900", "#c42e60", "#a65628", "#f781bf"];

  // Dauer in Minuten: Zahl = Minuten, {days, hours, minutes, seconds} (HA-Dauerauswahl),
  // "HH:MM[:SS]" oder Einheiten "1d 2h 30m" (d/t = Tage, h/std = Stunden, m/min = Minuten).
  function parseDuration(v) {
    if (v === null || v === undefined || v === "") return null;
    if (typeof v === "number") return Number.isFinite(v) ? v : null;
    if (typeof v === "object") {
      return (Number(v.days) || 0) * 1440 + (Number(v.hours) || 0) * 60 + (Number(v.minutes) || 0) + (Number(v.seconds) || 0) / 60;
    }
    const s = String(v).trim().toLowerCase();
    let m = s.match(/^(\d+):(\d{1,2})(?::(\d{1,2}))?$/);
    if (m) return Number(m[1]) * 60 + Number(m[2]) + (Number(m[3]) || 0) / 60;
    let total = 0;
    let any = false;
    const re = /(\d+(?:[.,]\d+)?)\s*(d|t|h|std|min|m)?/g;
    while ((m = re.exec(s)) !== null) {
      const n = Number(m[1].replace(",", "."));
      const u = m[2] || "m";
      total += u === "d" || u === "t" ? n * 1440 : u === "h" || u === "std" ? n * 60 : n;
      any = true;
    }
    return any ? total : null;
  }

  // Zeile [anzeige …] / [show …] in der Beschreibung: -X = vorher, +X = nachher, immer/always
  const TAG = /\[(?:anzeige|show)\s+([^\]]*)\]/i;
  function parseTag(desc) {
    const out = { before: null, after: null, always: false, rest: desc || "" };
    if (!desc) return out;
    const m = desc.match(TAG);
    if (!m) return out;
    out.rest = desc.replace(TAG, "").replace(/\n{2,}/g, "\n").trim();
    for (const tok of m[1].trim().split(/\s+/)) {
      if (/^(immer|always)$/i.test(tok)) out.always = true;
      else if (tok.startsWith("-")) out.before = parseDuration(tok.slice(1));
      else if (tok.startsWith("+")) out.after = parseDuration(tok.slice(1));
    }
    return out;
  }

  function isDateOnly(s) {
    return typeof s === "string" && /^\d{4}-\d{2}-\d{2}$/.test(s);
  }
  function dayStart(s) {
    const [y, mo, d] = s.split("-").map(Number);
    return new Date(y, mo - 1, d).getTime();
  }
  function startOfToday(offsetDays) {
    const d = new Date();
    d.setHours(0, 0, 0, 0);
    d.setDate(d.getDate() + offsetDays);
    return d.getTime();
  }

  // Einträge mit gemeinsamen Feldern: start/end (ms), allDay, kind, Anzeigefenster [ws, we]
  function windowFor(item, cfg) {
    const tag = parseTag(item.description);
    const before = tag.before ?? cfg.before;
    const after = tag.after ?? cfg.after;
    const anchor = cfg.until === "start" && item.kind === "event" ? item.start : item.end;
    return { ...item, description: tag.rest, always: tag.always, ws: item.start - before * MIN, we: anchor + after * MIN };
  }

  function normalizeConfig(c) {
    const list = (v) => (Array.isArray(v) ? v : v ? [v] : []).map((e) => (typeof e === "string" ? { entity: e } : e)).filter((e) => e && e.entity);
    return {
      calendars: list(c.calendars),
      todos: list(c.todos),
      before: parseDuration(c.show_before) ?? 60,
      after: parseDuration(c.show_after) ?? 0,
      until: c.until === "start" ? "start" : "end",
      withoutDue: c.todo_without_due === "show" ? "show" : "hide",
      keepOverdue: c.keep_overdue !== false,
      showDescription: c.show_description === true,
      hideWhenEmpty: c.hide_when_empty !== false,
      maxItems: Number(c.max_items) || 0,
      daysAhead: Math.max(1, Math.min(60, Number(c.days_ahead) || 7)),
    };
  }

  function visibleItems(events, todos, cfg, now) {
    const out = [];
    for (const e of events) {
      const w = windowFor(e, cfg);
      if (w.always || (now >= w.ws && now < w.we)) out.push(w);
    }
    for (const it of todos) {
      if (it.status === "completed") continue;
      if (it.start === null) {
        const tag = parseTag(it.description);
        if (tag.always || cfg.withoutDue === "show") out.push({ ...it, description: tag.rest, ws: -Infinity, we: Infinity });
        continue;
      }
      const w = windowFor(it, cfg);
      w.overdue = now >= it.end;
      if (w.always || (now >= w.ws && now < w.we) || (cfg.keepOverdue && w.overdue)) out.push(w);
    }
    // überfällig zuerst, dann nach Beginn; ohne Fälligkeit ans Ende
    out.sort((a, b) => (b.overdue ? 1 : 0) - (a.overdue ? 1 : 0) || (a.start ?? Infinity) - (b.start ?? Infinity));
    return cfg.maxItems > 0 ? out.slice(0, cfg.maxItems) : out;
  }

  // nächster Zeitpunkt, an dem ein Eintrag erscheint oder verschwindet
  function nextChange(events, todos, cfg, now) {
    let next = Infinity;
    for (const it of [...events, ...todos]) {
      if (it.start === null) continue;
      const w = windowFor(it, cfg);
      for (const x of [w.ws, w.we, it.end]) if (x > now && x < next) next = x;
    }
    return next;
  }

  class HaPanelAgendaCard extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this._events = new Map();
      this._todos = new Map();
      this._unsubs = [];
      this._timer = null;
      this._resub = null;
    }

    static getConfigElement() {
      return document.createElement("hapanel-agenda-card-editor");
    }

    static getStubConfig(hass) {
      const ids = Object.keys(hass?.states || {});
      const cal = ids.find((i) => i.startsWith("calendar."));
      const todo = ids.find((i) => i.startsWith("todo.") && i !== "todo.shopping_list") || ids.find((i) => i.startsWith("todo."));
      return { calendars: cal ? [cal] : [], todos: todo ? [todo] : [], show_before: { hours: 1 }, show_after: { minutes: 0 } };
    }

    setConfig(config) {
      if (!config) throw new Error("Invalid configuration");
      this._config = config;
      this._cfg = normalizeConfig(config);
      if (this.isConnected) this._subscribe();
      this._render();
    }

    set hass(hass) {
      const first = !this._hass;
      this._hass = hass;
      if (first && this.isConnected) this._subscribe();
      // Namen/Zustände ändern sich selten; neu zeichnen nur ohne Abo-Daten (Fehlertexte)
      if (first) this._render();
    }

    get hass() {
      return this._hass;
    }

    connectedCallback() {
      if (this._hass && this._cfg) this._subscribe();
    }

    disconnectedCallback() {
      this._unsubscribe();
    }

    getCardSize() {
      return 1 + Math.max(1, this._shown?.length || 0);
    }

    getGridOptions() {
      return { columns: 12, min_columns: 4, rows: "auto" };
    }

    _unsubscribe() {
      for (const u of this._unsubs) Promise.resolve(u).then((f) => f && f()).catch(() => {});
      this._unsubs = [];
      clearTimeout(this._timer);
      clearTimeout(this._resub);
      this._timer = null;
      this._resub = null;
    }

    _subscribe() {
      this._unsubscribe();
      const hass = this._hass;
      const cfg = this._cfg;
      if (!hass?.connection || !cfg) return;
      this._events = new Map();
      this._todos = new Map();
      // Kalenderbereich: gestern bis heute + days_ahead + längster Vorlauf
      const start = new Date(startOfToday(-1));
      const end = new Date(startOfToday(cfg.daysAhead + 1) + cfg.before * MIN);
      cfg.calendars.forEach((c, i) => {
        const color = c.color || PALETTE[i % PALETTE.length];
        this._unsubs.push(
          hass.connection
            .subscribeMessage(
              (msg) => {
                const list = (msg?.events || []).map((e) => {
                  const allDay = isDateOnly(e.start);
                  const s = allDay ? dayStart(e.start) : new Date(e.start).getTime();
                  const en = e.end ? (isDateOnly(e.end) ? dayStart(e.end) : new Date(e.end).getTime()) : s + 3600000;
                  return { kind: "event", entity: c.entity, uid: e.uid, title: e.summary || "", description: e.description || "", start: s, end: en, allDay, color };
                });
                this._events.set(c.entity, list);
                this._render();
              },
              { type: "calendar/event/subscribe", entity_id: c.entity, start: start.toISOString(), end: end.toISOString() },
            )
            .catch((err) => console.warn("hapanel-agenda-card", c.entity, err)),
        );
      });
      cfg.todos.forEach((c) => {
        this._unsubs.push(
          hass.connection
            .subscribeMessage(
              (msg) => {
                const list = (msg?.items || []).map((it) => {
                  let s = null;
                  let en = null;
                  let allDay = false;
                  if (it.due) {
                    if (isDateOnly(it.due)) {
                      allDay = true;
                      s = dayStart(it.due);
                      en = s + 86400000;
                    } else {
                      s = en = new Date(it.due).getTime();
                    }
                  }
                  return { kind: "todo", entity: c.entity, uid: it.uid, title: it.summary || "", description: it.description || "", status: it.status, start: s, end: en, allDay };
                });
                this._todos.set(c.entity, list);
                this._render();
              },
              { type: "todo/item/subscribe", entity_id: c.entity },
            )
            .catch((err) => console.warn("hapanel-agenda-card", c.entity, err)),
        );
      });
      // Bereich alle 6 Stunden weiterschieben
      this._resub = setTimeout(() => this._subscribe(), 6 * 3600000);
    }

    _schedule(events, todos) {
      clearTimeout(this._timer);
      const now = Date.now();
      const next = Math.min(nextChange(events, todos, this._cfg, now), startOfToday(1));
      if (Number.isFinite(next)) this._timer = setTimeout(() => this._render(), Math.max(1000, next - now + 500));
    }

    _setHidden(hidden) {
      if (this.hidden === hidden) return;
      this.hidden = hidden;
      this.dispatchEvent(new CustomEvent("card-visibility-changed", { detail: { value: !hidden }, bubbles: true, composed: true }));
    }

    _dayLabel(ms) {
      const hass = this._hass;
      const d0 = new Date(ms);
      d0.setHours(0, 0, 0, 0);
      const diff = Math.round((d0.getTime() - startOfToday(0)) / 86400000);
      if (diff === 0) return t(hass, "today");
      if (diff === 1) return t(hass, "tomorrow");
      if (diff === -1) return t(hass, "yesterday");
      return d0.toLocaleDateString(hass?.locale?.language || undefined, { weekday: "short", day: "numeric", month: "numeric" });
    }

    _time(ms) {
      const loc = this._hass?.locale;
      const h12 = loc?.time_format === "12" ? true : loc?.time_format === "24" ? false : undefined;
      return new Date(ms).toLocaleTimeString(loc?.language || undefined, { hour: "2-digit", minute: "2-digit", hour12: h12 });
    }

    _secondary(it, now) {
      const hass = this._hass;
      if (it.kind === "todo") {
        if (it.start === null) return "";
        const when = this._dayLabel(it.start) + (it.allDay ? "" : ", " + this._time(it.start));
        return (it.overdue ? t(hass, "overdue") : t(hass, "due")) + " · " + when;
      }
      if (it.allDay) {
        const last = it.end - 86400000;
        return last > it.start ? this._dayLabel(it.start) + " – " + this._dayLabel(last) : this._dayLabel(it.start) + " · " + t(hass, "allDay");
      }
      if (now >= it.start && now < it.end) return t(hass, "until") + " " + this._time(it.end);
      return this._dayLabel(it.start) + ", " + this._time(it.start) + " – " + this._time(it.end);
    }

    _toggle(it) {
      this._hass?.callService("todo", "update_item", { item: it.uid, status: "completed" }, { entity_id: it.entity });
    }

    _render() {
      if (!this._cfg) return;
      const root = this.shadowRoot;
      const hass = this._hass;
      const cfg = this._cfg;
      const events = [...this._events.values()].flat();
      const todos = [...this._todos.values()].flat();
      const now = Date.now();
      const shown = visibleItems(events, todos, cfg, now);
      this._shown = shown;
      if (hass) this._schedule(events, todos);
      const noSource = !cfg.calendars.length && !cfg.todos.length;
      const editMode = !!this.closest?.("hui-card-preview") || this.preview === true || this.editMode === true;
      this._setHidden(!noSource && !shown.length && cfg.hideWhenEmpty && !editMode);

      root.innerHTML = "";
      const style = document.createElement("style");
      style.textContent = `
        ha-card { padding: 4px 0 8px; }
        .title { font-size: 20px; font-weight: 500; padding: 12px 16px 4px; color: var(--primary-text-color); }
        .row { display: flex; align-items: center; gap: 12px; padding: 8px 16px; min-height: 40px; }
        .row.tap { cursor: pointer; }
        .lead { flex: 0 0 auto; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; }
        .dot { width: 10px; height: 10px; border-radius: 50%; }
        .box { width: 18px; height: 18px; border: 2px solid var(--primary-color); border-radius: 4px; box-sizing: border-box; cursor: pointer; }
        .main { flex: 1 1 auto; min-width: 0; }
        .name { font-size: 16px; color: var(--primary-text-color); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
        .sec { font-size: 13px; color: var(--secondary-text-color); }
        .sec.warn { color: var(--warning-color); }
        .desc { font-size: 13px; color: var(--secondary-text-color); white-space: pre-line; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
        .empty { padding: 12px 16px; color: var(--secondary-text-color); font-size: 14px; }
      `;
      root.appendChild(style);
      const card = document.createElement("ha-card");
      if (this._config.title) {
        const h = document.createElement("div");
        h.className = "title";
        h.textContent = this._config.title;
        card.appendChild(h);
      }
      if (noSource || !shown.length) {
        const e = document.createElement("div");
        e.className = "empty";
        e.textContent = t(hass, noSource ? "noSource" : "nothing");
        card.appendChild(e);
      }
      for (const it of shown) {
        const row = document.createElement("div");
        row.className = "row";
        const lead = document.createElement("div");
        lead.className = "lead";
        if (it.kind === "todo") {
          const box = document.createElement("div");
          box.className = "box";
          box.title = "✓";
          box.addEventListener("click", (ev) => {
            ev.stopPropagation();
            this._toggle(it);
          });
          lead.appendChild(box);
        } else {
          const dot = document.createElement("div");
          dot.className = "dot";
          dot.style.background = it.color;
          lead.appendChild(dot);
        }
        row.appendChild(lead);
        const main = document.createElement("div");
        main.className = "main";
        const name = document.createElement("div");
        name.className = "name";
        name.textContent = it.title;
        main.appendChild(name);
        const secText = this._secondary(it, now);
        if (secText) {
          const sec = document.createElement("div");
          sec.className = "sec" + (it.overdue ? " warn" : "");
          sec.textContent = secText;
          main.appendChild(sec);
        }
        if (cfg.showDescription && it.description) {
          const d = document.createElement("div");
          d.className = "desc";
          d.textContent = it.description;
          main.appendChild(d);
        }
        row.appendChild(main);
        row.classList.add("tap");
        row.addEventListener("click", () => {
          this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: it.entity }, bubbles: true, composed: true }));
        });
        card.appendChild(row);
      }
      root.appendChild(card);
    }
  }

  class HaPanelAgendaCardEditor extends HTMLElement {
    set hass(hass) {
      this._hass = hass;
      if (this._form) this._form.hass = hass;
    }

    setConfig(config) {
      this._config = config;
      this._build();
    }

    _schema() {
      const h = this._hass;
      return [
        { name: "title", selector: { text: {} } },
        { name: "calendars", selector: { entity: { multiple: true, filter: { domain: "calendar" } } } },
        { name: "todos", selector: { entity: { multiple: true, filter: { domain: "todo" } } } },
        { name: "show_before", selector: { duration: { enable_day: true } } },
        { name: "show_after", selector: { duration: { enable_day: true } } },
        {
          name: "until",
          selector: { select: { mode: "dropdown", options: [{ value: "end", label: t(h, "f_until_end") }, { value: "start", label: t(h, "f_until_start") }] } },
        },
        {
          name: "todo_without_due",
          selector: { select: { mode: "dropdown", options: [{ value: "hide", label: t(h, "f_hide") }, { value: "show", label: t(h, "f_show") }] } },
        },
        {
          type: "grid",
          name: "",
          schema: [
            { name: "keep_overdue", selector: { boolean: {} } },
            { name: "show_description", selector: { boolean: {} } },
            { name: "hide_when_empty", selector: { boolean: {} } },
          ],
        },
        {
          type: "grid",
          name: "",
          schema: [
            { name: "max_items", selector: { number: { min: 0, max: 50, mode: "box" } } },
            { name: "days_ahead", selector: { number: { min: 1, max: 60, mode: "box" } } },
          ],
        },
      ];
    }

    _data() {
      const c = this._config || {};
      const ids = (v) => (Array.isArray(v) ? v : v ? [v] : []).map((e) => (typeof e === "string" ? e : e?.entity)).filter(Boolean);
      const dur = (v, def) => {
        const m = parseDuration(v);
        const n = m ?? def;
        return { days: Math.floor(n / 1440), hours: Math.floor((n % 1440) / 60), minutes: Math.round(n % 60), seconds: 0 };
      };
      return {
        title: c.title || "",
        calendars: ids(c.calendars),
        todos: ids(c.todos),
        show_before: dur(c.show_before, 60),
        show_after: dur(c.show_after, 0),
        until: c.until || "end",
        todo_without_due: c.todo_without_due || "hide",
        keep_overdue: c.keep_overdue !== false,
        show_description: c.show_description === true,
        hide_when_empty: c.hide_when_empty !== false,
        max_items: c.max_items ?? 0,
        days_ahead: c.days_ahead ?? 7,
      };
    }

    _build() {
      if (!this._form) {
        this._form = document.createElement("ha-form");
        this._form.computeLabel = (s) => t(this._hass, "f_" + s.name);
        this._form.addEventListener("value-changed", (ev) => this._changed(ev.detail.value));
        this.appendChild(this._form);
      }
      this._form.hass = this._hass;
      this._form.schema = this._schema();
      this._form.data = this._data();
    }

    _changed(v) {
      const old = this._config || {};
      // Farben vorhandener Kalender behalten
      const keep = (list, prev) =>
        (list || []).map((id) => {
          const p = (Array.isArray(prev) ? prev : []).find((e) => typeof e === "object" && e?.entity === id);
          return p || id;
        });
      const cfg = { ...old, type: old.type || "custom:hapanel-agenda-card" };
      cfg.calendars = keep(v.calendars, old.calendars);
      cfg.todos = keep(v.todos, old.todos);
      for (const k of ["title", "show_before", "show_after", "until", "todo_without_due", "keep_overdue", "show_description", "hide_when_empty", "max_items", "days_ahead"]) {
        cfg[k] = v[k];
      }
      // Standardwerte nicht ins YAML schreiben
      const defaults = { title: "", until: "end", todo_without_due: "hide", keep_overdue: true, show_description: false, hide_when_empty: true, max_items: 0, days_ahead: 7 };
      for (const [k, d] of Object.entries(defaults)) if (cfg[k] === d || cfg[k] === undefined || cfg[k] === null) delete cfg[k];
      if (!cfg.calendars.length) delete cfg.calendars;
      if (!cfg.todos.length) delete cfg.todos;
      this._config = cfg;
      this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: cfg }, bubbles: true, composed: true }));
    }
  }

  customElements.define("hapanel-agenda-card", HaPanelAgendaCard);
  customElements.define("hapanel-agenda-card-editor", HaPanelAgendaCardEditor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "hapanel-agenda-card",
    name: TEXT[(navigator.language || "en").startsWith("de") ? "de" : "en"].name,
    description: TEXT[(navigator.language || "en").startsWith("de") ? "de" : "en"].desc,
    preview: true,
    documentationURL: "https://github.com/chochb/HA-Panel-Integration/wiki/Agenda-Card",
  });
  // für Tests (node): Regeln ohne DOM prüfbar
  window.__hapanelAgenda = { parseDuration, parseTag, normalizeConfig, visibleItems, nextChange };
})();
