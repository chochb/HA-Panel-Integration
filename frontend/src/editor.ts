import { LitElement, css, html, nothing, type TemplateResult } from "lit";

/*
 * Panel-Builder, Modus „Bauen“: Dashboard für ein Display aus dem zusammenstellen, was die App kann.
 * Angeboten wird nur, was in capabilities.json steht; die Formulare beschreibt dort der Abschnitt "forms"
 * (HA-Selektoren je Option). Vorschau = Echtbild vom Display mit dem ungespeicherten Stand.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
type Cfg = any;
type PathT = (string | number)[];

interface Spec {
  keys: string[];
  values?: Record<string, { allowed?: string[]; partial?: string[] }>;
}

interface Forms {
  fields: Record<string, any>;
  context: Record<string, Record<string, string>>;
  special: string[];
  advanced: string[];
  card_entity_domain: Record<string, string[]>;
  feature_fields: Record<string, any>;
  feature_field_overrides: Record<string, Record<string, any>>;
  feature_domains: Record<string, string[]>;
  card_defaults: Record<string, Cfg>;
  badge_defaults: Record<string, Cfg>;
}

interface Caps {
  app_version: string;
  cards: Record<string, Spec>;
  bubble: Record<string, Spec>;
  badges: Record<string, Spec>;
  features: Record<string, string[]>;
  forms: Forms;
}

interface Device {
  device_id: string;
  name: string;
  width: number;
  height: number;
  density: number;
  app_version: string;
  dashboard: string;
  online: boolean;
}

interface Dashboard {
  url_path: string;
  title: string;
  mode: string;
}

interface Sel {
  kind: "card" | "badge" | "view";
  path: PathT;
}

const LABELS: Record<string, string> = {
  entity: "Entität",
  name: "Name",
  label: "Beschriftung",
  icon: "Symbol",
  color: "Farbe",
  vertical: "Senkrecht (Symbol über Text)",
  show_entity_picture: "Entitätsbild zeigen",
  hide_state: "Zustand ausblenden",
  state_content: "Zustandsinhalt",
  features_position: "Position der Funktionen",
  tap_action: "Antippen",
  hold_action: "Gedrückt halten",
  double_tap_action: "Doppelt antippen",
  icon_tap_action: "Symbol antippen",
  icon_hold_action: "Symbol gedrückt halten",
  icon_double_tap_action: "Symbol doppelt antippen",
  show_icon: "Symbol zeigen",
  show_name: "Name zeigen",
  show_state: "Zustand zeigen",
  heading: "Überschrift",
  heading_style: "Stil",
  clock_size: "Größe",
  clock_style: "Darstellung",
  show_seconds: "Sekunden zeigen",
  no_background: "Ohne Hintergrund",
  show_current: "Aktuelles Wetter",
  show_forecast: "Vorhersage",
  forecast_type: "Vorhersageart",
  forecast_slots: "Anzahl Einträge",
  round_temperature: "Temperatur runden",
  secondary_info_attribute: "Zweite Zeile (Attribut)",
  content: "Inhalt",
  text_only: "Nur Text",
  primary: "Erste Zeile",
  secondary: "Zweite Zeile",
  icon_color: "Symbolfarbe",
  image: "Bild-URL",
  image_entity: "Bild-Entität",
  hash: "Pop-up-Kennung (#…)",
  close_on_click: "Bei Antippen schließen",
  button_action: "Aktion des Buttons",
  columns: "Spalten",
  rows: "Zeilen",
  style: "Darstellung",
  hours_to_show: "Stunden",
  detail: "Detailliert",
  step: "Schrittweite",
  action_name: "Beschriftung",
  title: "Titel",
  path: "Pfad (URL)",
  subview: "Unteransicht",
  max_columns: "Max. Abschnitte nebeneinander",
  text: "Text",
};

const VIEW_SCHEMA = [
  { name: "title", selector: { text: {} } },
  { name: "path", selector: { text: {} } },
  { name: "icon", selector: { icon: {} } },
  { name: "subview", selector: { boolean: {} } },
  { name: "max_columns", selector: { number: { min: 1, max: 4, mode: "box" } } },
];

const WIDTHS: [number | "full", string][] = [
  [3, "¼"],
  [6, "½"],
  [9, "¾"],
  [12, "ganz"],
];

const errText = (e: unknown): string =>
  (e as { message?: string })?.message ?? (typeof e === "string" ? e : JSON.stringify(e));

const clone = <T>(o: T): T => JSON.parse(JSON.stringify(o)) as T;

function getAt(o: Cfg, path: PathT): Cfg {
  for (const k of path) {
    if (o == null) return undefined;
    o = o[k as never];
  }
  return o;
}

function slug(s: string): string {
  const t = s
    .toLowerCase()
    .replace(/ä/g, "ae")
    .replace(/ö/g, "oe")
    .replace(/ü/g, "ue")
    .replace(/ß/g, "ss")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
  return t || "display";
}

/** Leere/undefinierte Werte entfernen, damit die Konfiguration schlank bleibt. */
function prune(o: Cfg): Cfg {
  const out: Cfg = {};
  for (const [k, v] of Object.entries(o ?? {})) {
    if (v === undefined || v === "" || (Array.isArray(v) && !v.length && k !== "cards")) continue;
    out[k] = v;
  }
  return out;
}

export class HaPanelEditor extends LitElement {
  declare hass: any;
  declare narrow: boolean;
  declare private _caps?: Caps;
  declare private _devices: Device[];
  declare private _dashboards: Dashboard[];
  declare private _deviceId: string;
  declare private _cfg?: Cfg;
  declare private _saved: string;
  declare private _viewIdx: number;
  declare private _sel?: Sel;
  declare private _formReady: boolean;
  declare private _busy: boolean;
  declare private _msg?: { kind: "ok" | "error" | "info"; text: string };
  declare private _preview?: { url: string; w: number; h: number; at: number };
  declare private _pvBusy: boolean;
  declare private _pvErr?: string;
  declare private _newTitle: string;
  declare private _assignPath: string;

  static properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    _caps: { state: true },
    _devices: { state: true },
    _dashboards: { state: true },
    _deviceId: { state: true },
    _cfg: { state: true },
    _saved: { state: true },
    _viewIdx: { state: true },
    _sel: { state: true },
    _formReady: { state: true },
    _busy: { state: true },
    _msg: { state: true },
    _preview: { state: true },
    _pvBusy: { state: true },
    _pvErr: { state: true },
    _newTitle: { state: true },
    _assignPath: { state: true },
  };

  private _started = false;
  private _pvTimer?: number;
  private _pvAgain = false;

  constructor() {
    super();
    this._devices = [];
    this._dashboards = [];
    this._deviceId = "";
    this._saved = "";
    this._viewIdx = 0;
    this._formReady = false;
    this._busy = false;
    this._pvBusy = false;
    this._newTitle = "";
    this._assignPath = "";
  }

  protected updated(): void {
    if (this.hass && !this._started) {
      this._started = true;
      void this._init();
    }
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    if (this._pvTimer) clearTimeout(this._pvTimer);
  }

  // ------------------------------------------------------------ Laden

  private async _init(): Promise<void> {
    try {
      const [caps, devices, dashboards] = await Promise.all([
        this.hass.callWS({ type: "hapanel/capabilities" }) as Promise<Caps>,
        this.hass.callWS({ type: "hapanel/devices" }) as Promise<Device[]>,
        this.hass.callWS({ type: "lovelace/dashboards/list" }) as Promise<Dashboard[]>,
      ]);
      this._caps = caps;
      this._devices = devices;
      this._dashboards = dashboards.filter((d) => d.mode === "storage");
      let remembered = "";
      try {
        remembered = localStorage.getItem("hapanel-editor-device") ?? "";
      } catch {
        /* ohne Speicher */
      }
      const dev = devices.find((d) => d.device_id === remembered) ?? devices.find((d) => d.online) ?? devices[0];
      if (dev) await this._selectDevice(dev.device_id);
    } catch (e) {
      this._msg = { kind: "error", text: `Laden fehlgeschlagen: ${errText(e)}` };
    }
    void this._ensureForm();
  }

  /** ha-form ist in einem Panel erst da, wenn HA einen Karteneditor geladen hat – einmal anstoßen. */
  private async _ensureForm(): Promise<void> {
    try {
      if (!customElements.get("ha-form")) {
        const helpers = await (window as any).loadCardHelpers?.();
        const card = await helpers?.createCardElement({ type: "tile", entity: "sun.sun" });
        await (card?.constructor as any)?.getConfigElement?.();
        await Promise.race([customElements.whenDefined("ha-form"), new Promise((r) => setTimeout(r, 8000))]);
      }
    } catch {
      /* Fallback unten */
    }
    this._formReady = !!customElements.get("ha-form");
    if (!this._formReady) this._msg = { kind: "error", text: "HA-Formulare konnten nicht geladen werden (ha-form fehlt)." };
  }

  private _dev(): Device | undefined {
    return this._devices.find((d) => d.device_id === this._deviceId);
  }

  private _dirty(): boolean {
    return !!this._cfg && JSON.stringify(this._cfg) !== this._saved;
  }

  private async _selectDevice(id: string): Promise<void> {
    if (this._dirty() && !confirm("Ungespeicherte Änderungen verwerfen?")) return;
    this._deviceId = id;
    try {
      localStorage.setItem("hapanel-editor-device", id);
    } catch {
      /* ohne Speicher */
    }
    this._cfg = undefined;
    this._saved = "";
    this._sel = undefined;
    this._viewIdx = 0;
    this._preview = undefined;
    this._pvErr = undefined;
    const dev = this._dev();
    this._newTitle = dev ? `Panel ${dev.name.split(" · ")[0]}` : "";
    this._assignPath = "";
    if (dev?.dashboard && this._dashboards.some((d) => d.url_path === dev.dashboard)) await this._loadConfig(dev.dashboard);
  }

  private async _loadConfig(urlPath: string): Promise<void> {
    this._busy = true;
    try {
      let cfg: Cfg;
      try {
        cfg = await this.hass.callWS({ type: "lovelace/config", url_path: urlPath, force: true });
      } catch (e) {
        if ((e as { code?: string })?.code !== "config_not_found") throw e;
        cfg = { views: [] };
      }
      if (!Array.isArray(cfg.views)) cfg.views = [];
      if (!cfg.views.length) cfg.views.push(this._newView("Start"));
      this._saved = JSON.stringify(cfg);
      this._cfg = clone(cfg);
      this._schedulePreview(100);
    } catch (e) {
      this._msg = { kind: "error", text: `Dashboard „${urlPath}“ konnte nicht geladen werden: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }

  private _newView(title: string): Cfg {
    return { title, type: "sections", sections: [{ type: "grid", cards: [] }] };
  }

  // ------------------------------------------------------------ Dashboard anlegen / zuweisen / speichern

  private async _create(): Promise<void> {
    const dev = this._dev();
    if (!dev || !this._newTitle.trim()) return;
    this._busy = true;
    try {
      let url = `panel-${slug(this._newTitle)}`;
      let n = 2;
      while (this._dashboards.some((d) => d.url_path === url)) url = `panel-${slug(this._newTitle)}-${n++}`;
      await this.hass.callWS({
        type: "lovelace/dashboards/create",
        url_path: url,
        title: this._newTitle.trim(),
        icon: "mdi:tablet-dashboard",
        mode: "storage",
        show_in_sidebar: false,
        require_admin: false,
      });
      const cfg = { views: [this._newView("Start")] };
      await this.hass.callWS({ type: "lovelace/config/save", url_path: url, config: cfg });
      this._dashboards = [...this._dashboards, { url_path: url, title: this._newTitle.trim(), mode: "storage" }];
      await this._assign(url);
    } catch (e) {
      this._msg = { kind: "error", text: `Anlegen fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }

  private async _assign(url: string): Promise<void> {
    const dev = this._dev();
    if (!dev || !url) return;
    if (!dev.online) {
      this._msg = { kind: "error", text: "Das Display ist nicht verbunden – Zuweisung nicht möglich." };
      return;
    }
    try {
      await this.hass.callWS({ type: "hapanel/device/set_dashboard", device_id: dev.device_id, url_path: url });
      dev.dashboard = url;
      this._devices = [...this._devices];
      this._msg = { kind: "ok", text: `Display zeigt jetzt „${url}“.` };
      await this._loadConfig(url);
    } catch (e) {
      this._msg = { kind: "error", text: `Zuweisen fehlgeschlagen: ${errText(e)}` };
    }
  }

  private async _save(): Promise<void> {
    const dev = this._dev();
    if (!dev || !this._cfg) return;
    this._busy = true;
    try {
      const url = dev.dashboard;
      if (this._saved) {
        await this.hass.callWS({
          type: "hapanel/backup/save",
          url_path: url,
          config: JSON.parse(this._saved),
          title: this._dashboards.find((d) => d.url_path === url)?.title ?? url,
          reason: "vor Speichern im Builder",
        });
      }
      await this.hass.callWS({ type: "lovelace/config/save", url_path: url, config: this._cfg });
      this._saved = JSON.stringify(this._cfg);
      this._msg = { kind: "ok", text: "Gespeichert. Das Display lädt das Dashboard neu." };
    } catch (e) {
      this._msg = { kind: "error", text: `Speichern fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }

  private _discard(): void {
    if (!this._saved) return;
    this._cfg = JSON.parse(this._saved);
    this._sel = undefined;
    this._schedulePreview(100);
  }

  // ------------------------------------------------------------ Ändern

  private _mutate(fn: (c: Cfg) => void, pvDelay = 1200): void {
    if (!this._cfg) return;
    const c = clone(this._cfg);
    fn(c);
    this._cfg = c;
    this._schedulePreview(pvDelay);
  }

  /** Ansicht: Container der Karten (Abschnitte bzw. Karten direkt an der Ansicht). */
  private _containers(v: Cfg, vi: number): { title: string; path: PathT }[] {
    if (Array.isArray(v?.sections)) return v.sections.map((_: Cfg, si: number) => ({ title: `Abschnitt ${si + 1}`, path: ["views", vi, "sections", si, "cards"] }));
    return [{ title: "Karten", path: ["views", vi, "cards"] }];
  }

  private _addCard(listPath: PathT, type: string): void {
    const def = this._caps?.forms.card_defaults[type];
    if (!def) return;
    this._mutate((c) => {
      let list = getAt(c, listPath);
      if (!Array.isArray(list)) {
        const parent = getAt(c, listPath.slice(0, -1));
        parent[listPath[listPath.length - 1]] = [];
        list = parent[listPath[listPath.length - 1]];
      }
      list.push(clone(def));
      this._sel = { kind: "card", path: [...listPath, list.length - 1] };
    }, 300);
  }

  private _move(path: PathT, delta: number): void {
    const idx = path[path.length - 1] as number;
    const listPath = path.slice(0, -1);
    this._mutate((c) => {
      const list = getAt(c, listPath) as Cfg[];
      const to = idx + delta;
      if (to < 0 || to >= list.length) return;
      const [it] = list.splice(idx, 1);
      list.splice(to, 0, it);
      if (this._sel && JSON.stringify(this._sel.path) === JSON.stringify(path)) this._sel = { ...this._sel, path: [...listPath, to] };
    }, 300);
  }

  private _remove(path: PathT): void {
    const idx = path[path.length - 1] as number;
    this._mutate((c) => {
      (getAt(c, path.slice(0, -1)) as Cfg[]).splice(idx, 1);
    }, 300);
    this._sel = undefined;
  }

  private _duplicate(path: PathT): void {
    const idx = path[path.length - 1] as number;
    this._mutate((c) => {
      const list = getAt(c, path.slice(0, -1)) as Cfg[];
      list.splice(idx + 1, 0, clone(list[idx]));
    }, 300);
  }

  private _setAt(path: PathT, value: Cfg): void {
    this._mutate((c) => {
      const parent = getAt(c, path.slice(0, -1));
      parent[path[path.length - 1]] = value;
    });
  }

  // ------------------------------------------------------------ Vorschau (Echtbild)

  private _schedulePreview(ms: number): void {
    if (this._pvTimer) clearTimeout(this._pvTimer);
    this._pvTimer = window.setTimeout(() => void this._renderPreview(), ms);
  }

  private async _renderPreview(): Promise<void> {
    const dev = this._dev();
    if (!dev || !this._cfg) return;
    if (this._pvBusy) {
      this._pvAgain = true;
      return;
    }
    if (!dev.online) {
      this._pvErr = "Display nicht verbunden – keine Vorschau.";
      return;
    }
    this._pvBusy = true;
    this._pvErr = undefined;
    try {
      const res = await this.hass.callWS({
        type: "hapanel/preview",
        device_id: dev.device_id,
        config: this._cfg,
        view: this._viewIdx,
        scale: 0.5,
        quality: 80,
        full: true,
      });
      this._preview = { url: `data:image/jpeg;base64,${res.image}`, w: res.width, h: res.height, at: Date.now() };
    } catch (e) {
      this._pvErr = errText(e);
    } finally {
      this._pvBusy = false;
      if (this._pvAgain) {
        this._pvAgain = false;
        this._schedulePreview(200);
      }
    }
  }

  // ------------------------------------------------------------ Formulare

  private _label = (s: { name: string; title?: string }): string => s.title ?? LABELS[s.name] ?? s.name;

  private _specOf(card: Cfg): Spec | undefined {
    const caps = this._caps;
    if (!caps || !card?.type) return undefined;
    if (card.type === "custom:bubble-card") return caps.bubble[card.card_type || "button"];
    return caps.cards[card.type];
  }

  private _selectorFor(key: string, spec: Spec, type: string): Cfg {
    const f = this._caps!.forms;
    const vals = spec.values?.[key];
    if (vals?.allowed) return { select: { mode: "dropdown", options: [...vals.allowed, ...(vals.partial ?? [])] } };
    if (key === "entity" && f.card_entity_domain[type]) return { entity: { domain: f.card_entity_domain[type] } };
    return f.fields[key] ?? { text: {} };
  }

  private _schemaFor(spec: Spec, type: string): Cfg[] {
    const f = this._caps!.forms;
    const keys = spec.keys.filter((k) => !f.special.includes(k));
    const item = (k: string): Cfg => {
      const ctx = f.context[k];
      return { name: k, selector: this._selectorFor(k, spec, type), ...(ctx ? { context: ctx } : {}) };
    };
    const basic = keys.filter((k) => !f.advanced.includes(k)).map(item);
    const adv = keys.filter((k) => f.advanced.includes(k)).map(item);
    return adv.length ? [...basic, { name: "", type: "expandable", flatten: true, title: "Weitere Optionen", schema: adv }] : basic;
  }

  private _form(data: Cfg, schema: Cfg[], onChange: (v: Cfg) => void): TemplateResult {
    if (!this._formReady) return html`<div class="hint">Formulare werden geladen …</div>`;
    return html`<ha-form
      .hass=${this.hass}
      .data=${data}
      .schema=${schema}
      .computeLabel=${this._label}
      @value-changed=${(e: CustomEvent) => onChange(e.detail.value)}
    ></ha-form>`;
  }

  private _domain(entity?: string): string {
    return entity ? entity.split(".")[0] : "";
  }

  private _featureTypesFor(entity?: string): string[] {
    const caps = this._caps!;
    const dom = this._domain(entity);
    const map = caps.forms.feature_domains;
    return Object.keys(caps.features).filter((t) => {
      const doms = map[t] ?? Object.entries(map).find(([k]) => k.endsWith("-") && t.startsWith(k))?.[1];
      return !dom || !doms || doms.includes(dom);
    });
  }

  private _featureSchema(type: string, entity?: string): Cfg[] {
    const caps = this._caps!;
    const f = caps.forms;
    return (caps.features[type] ?? []).map((k) => {
      let sel = f.feature_field_overrides[type]?.[k] ?? f.feature_fields[k] ?? { text: {} };
      if (sel.attr_list) {
        const opts = (this.hass.states?.[entity ?? ""]?.attributes?.[sel.attr_list] as string[] | undefined) ?? [];
        sel = { select: { multiple: true, mode: "list", options: opts.map((o) => ({ value: o, label: o })) } };
      }
      return { name: k, selector: sel };
    });
  }

  // ------------------------------------------------------------ Darstellung

  private _cardLabel(c: Cfg): string {
    const st = c?.entity ? this.hass.states?.[c.entity] : undefined;
    const name = typeof c?.name === "string" ? c.name : undefined;
    const t = c?.type === "custom:bubble-card" ? `Bubble ${c.card_type ?? "button"}` : c?.type;
    return `${name ?? c?.heading ?? st?.attributes?.friendly_name ?? c?.entity ?? ""}${name || c?.heading || st || c?.entity ? " · " : ""}${t}`;
  }

  private _isSel(kind: Sel["kind"], path: PathT): boolean {
    return this._sel?.kind === kind && JSON.stringify(this._sel.path) === JSON.stringify(path);
  }

  private _rowButtons(path: PathT, len: number): TemplateResult {
    const idx = path[path.length - 1] as number;
    return html`<span class="row-btns" @click=${(e: Event) => e.stopPropagation()}>
      <button class="mini" title="nach oben" ?disabled=${idx === 0} @click=${() => this._move(path, -1)}>↑</button>
      <button class="mini" title="nach unten" ?disabled=${idx >= len - 1} @click=${() => this._move(path, 1)}>↓</button>
      <button class="mini" title="duplizieren" @click=${() => this._duplicate(path)}>⧉</button>
      <button class="mini danger" title="entfernen" @click=${() => this._remove(path)}>✕</button>
    </span>`;
  }

  private _renderTree(): TemplateResult {
    const cfg = this._cfg;
    const vi = this._viewIdx;
    const v = cfg.views[vi];
    const types = Object.keys(this._caps!.forms.card_defaults);
    const badges: Cfg[] = Array.isArray(v?.badges) ? v.badges : [];
    return html`
      <div class="views">
        ${cfg.views.map(
          (x: Cfg, i: number) => html`<button
            class="tab ${i === vi ? "active" : ""}"
            @click=${() => {
              this._viewIdx = i;
              this._sel = undefined;
              this._schedulePreview(100);
            }}
          >
            ${x.title || x.path || `Ansicht ${i + 1}`}
          </button>`,
        )}
        <button
          class="tab add"
          title="Ansicht hinzufügen"
          @click=${() => {
            this._mutate((c) => c.views.push(this._newView(`Ansicht ${c.views.length + 1}`)), 300);
            this._viewIdx = this._cfg.views.length - 1;
          }}
        >
          +
        </button>
      </div>
      <div class="view-head">
        <button class="small ${this._isSel("view", ["views", vi]) ? "primary" : ""}" @click=${() => (this._sel = { kind: "view", path: ["views", vi] })}>
          Ansicht bearbeiten
        </button>
        <button
          class="small"
          ?disabled=${vi === 0}
          @click=${() => {
            this._move(["views", vi], -1);
            this._viewIdx = vi - 1;
          }}
        >
          ← verschieben
        </button>
        <button
          class="small"
          ?disabled=${vi >= cfg.views.length - 1}
          @click=${() => {
            this._move(["views", vi], 1);
            this._viewIdx = vi + 1;
          }}
        >
          verschieben →
        </button>
        <button
          class="small danger"
          ?disabled=${cfg.views.length < 2}
          @click=${() => {
            if (!confirm("Ansicht mit allen Karten entfernen?")) return;
            this._remove(["views", vi]);
            this._viewIdx = Math.max(0, vi - 1);
          }}
        >
          Ansicht entfernen
        </button>
      </div>

      <div class="group">
        <div class="group-head">Badges</div>
        ${badges.map(
          (b, i) => html`<div class="item ${this._isSel("badge", ["views", vi, "badges", i]) ? "sel" : ""}" @click=${() => (this._sel = { kind: "badge", path: ["views", vi, "badges", i] })}>
            <span class="lbl">${this._cardLabel(b)}</span>${this._rowButtons(["views", vi, "badges", i], badges.length)}
          </div>`,
        )}
        <button
          class="small"
          @click=${() =>
            this._mutate((c) => {
              const view = c.views[vi];
              if (!Array.isArray(view.badges)) view.badges = [];
              view.badges.push(clone(this._caps!.forms.badge_defaults.entity));
              this._sel = { kind: "badge", path: ["views", vi, "badges", view.badges.length - 1] };
            }, 300)}
        >
          + Badge
        </button>
      </div>

      ${this._containers(v, vi).map(({ title, path }, ci, all) => {
        const cards: Cfg[] = getAt(cfg, path) ?? [];
        return html`<div class="group">
          <div class="group-head">
            ${title}
            ${Array.isArray(v?.sections) && all.length > 1
              ? html`<button
                  class="mini danger"
                  title="Abschnitt entfernen"
                  @click=${() => {
                    if (cards.length && !confirm("Abschnitt mit allen Karten entfernen?")) return;
                    this._remove(["views", vi, "sections", ci]);
                  }}
                >
                  ✕
                </button>`
              : nothing}
          </div>
          ${cards.map((c, i) => {
            const p = [...path, i];
            const ok = !!this._specOf(c);
            return html`<div class="item ${this._isSel("card", p) ? "sel" : ""} ${ok ? "" : "bad"}" @click=${() => (this._sel = { kind: "card", path: p })}>
              <span class="lbl">${this._cardLabel(c)}</span>${this._rowButtons(p, cards.length)}
            </div>`;
          })}
          <select
            class="add"
            .value=${""}
            @change=${(e: Event) => {
              const s = e.target as HTMLSelectElement;
              if (s.value) this._addCard(path, s.value);
              s.value = "";
            }}
          >
            <option value="">+ Karte …</option>
            ${types.map((t) => html`<option value=${t}>${t}</option>`)}
          </select>
        </div>`;
      })}
      ${Array.isArray(v?.sections)
        ? html`<button class="small" @click=${() => this._mutate((c) => c.views[vi].sections.push({ type: "grid", cards: [] }), 300)}>+ Abschnitt</button>`
        : nothing}
    `;
  }

  private _renderInspector(): TemplateResult {
    const sel = this._sel;
    if (!sel) return html`<div class="hint">Karte, Badge oder Ansicht wählen.</div>`;
    const obj = getAt(this._cfg, sel.path);
    if (obj == null) return html`<div class="hint">Auswahl nicht mehr vorhanden.</div>`;
    if (sel.kind === "view") {
      return html`<h3>Ansicht</h3>
        ${this._form(obj, VIEW_SCHEMA, (v) => this._setAt(sel.path, { ...obj, ...prune(v) }))}`;
    }
    if (sel.kind === "badge") {
      const spec = this._caps!.badges[obj.type ?? "entity"];
      if (!spec) return html`<div class="msg error">Badge-Typ „${obj.type}“ kann das Display nicht.</div>`;
      return html`<h3>Badge</h3>
        ${this._form(obj, this._schemaFor(spec, "badge"), (v) => this._setAt(sel.path, prune({ ...v, type: obj.type ?? "entity" })))}`;
    }
    const spec = this._specOf(obj);
    if (!spec)
      return html`<h3>${obj.type}</h3>
        <div class="msg error">Diese Karte kann das Display nicht darstellen. Im HA-Editor ersetzen oder hier entfernen.</div>`;
    const keepType = (v: Cfg): Cfg => prune({ ...v, type: obj.type, ...(obj.card_type ? { card_type: obj.card_type } : {}) });
    const go = obj.grid_options ?? {};
    return html`<h3>${obj.type === "custom:bubble-card" ? `Bubble ${obj.card_type ?? "button"}` : obj.type}</h3>
      ${this._form(obj, this._schemaFor(spec, obj.type), (v) => this._setAt(sel.path, keepType({ ...v, features: obj.features, grid_options: obj.grid_options })))}
      ${spec.keys.includes("features") ? this._renderFeatures(obj, sel.path) : nothing}
      ${Array.isArray(obj.cards) ? html`<div class="hint">Enthält ${obj.cards.length} Karte(n) – Bearbeiten der inneren Karten folgt.</div>` : nothing}
      <h4>Größe im Abschnitt</h4>
      <div class="widths">
        ${WIDTHS.map(
          ([v, l]) => html`<button
            class="small ${(go.columns ?? 6) === v || (v === 12 && go.columns === "full") ? "primary" : ""}"
            @click=${() => this._setAt([...sel.path, "grid_options"], { ...go, columns: v })}
          >
            ${l}
          </button>`,
        )}
        <label
          >Zeilen
          <input
            type="number"
            min="1"
            max="12"
            .value=${String(go.rows ?? "")}
            placeholder="auto"
            @change=${(e: Event) => {
              const n = parseInt((e.target as HTMLInputElement).value, 10);
              const next = { ...go };
              if (Number.isFinite(n) && n > 0) next.rows = n;
              else delete next.rows;
              this._setAt([...sel.path, "grid_options"], next);
            }}
        /></label>
      </div>`;
  }

  private _renderFeatures(card: Cfg, path: PathT): TemplateResult {
    const feats: Cfg[] = Array.isArray(card.features) ? card.features : [];
    const types = this._featureTypesFor(card.entity);
    const fp = [...path, "features"];
    return html`<h4>Funktionen</h4>
      ${feats.map((f, i) => {
        const schema = this._featureSchema(f.type, card.entity);
        const known = f.type in this._caps!.features;
        return html`<div class="feature ${known ? "" : "bad"}">
          <div class="feature-head"><b>${f.type}</b>${known ? nothing : html` – kann das Display nicht`}${this._rowButtons([...fp, i], feats.length)}</div>
          ${known && schema.length ? this._form(f, schema, (v) => this._setAt([...fp, i], prune({ ...v, type: f.type }))) : nothing}
        </div>`;
      })}
      <select
        class="add"
        .value=${""}
        @change=${(e: Event) => {
          const s = e.target as HTMLSelectElement;
          const t = s.value;
          s.value = "";
          if (!t) return;
          this._mutate((c) => {
            const cardObj = getAt(c, path);
            if (!Array.isArray(cardObj.features)) cardObj.features = [];
            cardObj.features.push({ type: t });
          }, 300);
        }}
      >
        <option value="">+ Funktion …</option>
        ${types.map((t) => html`<option value=${t}>${t}</option>`)}
      </select>`;
  }

  private _renderSetup(dev: Device): TemplateResult {
    const exists = dev.dashboard && this._dashboards.some((d) => d.url_path === dev.dashboard);
    return html`<section class="box">
      <h3>Dashboard für ${dev.name}</h3>
      <p>${dev.dashboard && !exists ? html`Das Display ist auf „${dev.dashboard}“ eingestellt, das es in HA nicht gibt.` : html`Das Display hat noch kein Dashboard.`}</p>
      <div class="row">
        <input .value=${this._newTitle} placeholder="Titel" @input=${(e: Event) => (this._newTitle = (e.target as HTMLInputElement).value)} />
        <button class="primary" ?disabled=${this._busy || !this._newTitle.trim()} @click=${() => this._create()}>Neu anlegen und zuweisen</button>
      </div>
      <div class="row">
        <select @change=${(e: Event) => (this._assignPath = (e.target as HTMLSelectElement).value)}>
          <option value="">– vorhandenes Dashboard –</option>
          ${this._dashboards.map((d) => html`<option value=${d.url_path}>${d.title} (${d.url_path})</option>`)}
        </select>
        <button ?disabled=${this._busy || !this._assignPath} @click=${() => this._assign(this._assignPath)}>Zuweisen</button>
      </div>
    </section>`;
  }

  protected render(): TemplateResult {
    const dev = this._dev();
    const dash = dev ? this._dashboards.find((d) => d.url_path === dev.dashboard) : undefined;
    return html`
      <div class="bar">
        <select @change=${(e: Event) => void this._selectDevice((e.target as HTMLSelectElement).value)}>
          ${this._devices.map(
            (d) => html`<option value=${d.device_id} ?selected=${d.device_id === this._deviceId}>${d.online ? "●" : "○"} ${d.name}</option>`,
          )}
        </select>
        ${dash
          ? html`<span class="dash">Dashboard: <b>${dash.title}</b> (${dash.url_path})</span>
              <select
                title="Anderes Dashboard zuweisen"
                @change=${(e: Event) => {
                  const s = e.target as HTMLSelectElement;
                  const v = s.value;
                  s.value = "";
                  if (v && confirm(`Dem Display „${v}“ zuweisen?`)) void this._assign(v);
                }}
              >
                <option value="">Zuweisung ändern …</option>
                ${this._dashboards.filter((d) => d.url_path !== dash.url_path).map((d) => html`<option value=${d.url_path}>${d.title}</option>`)}
              </select>`
          : nothing}
        <span class="spacer"></span>
        ${this._cfg
          ? html`<button ?disabled=${!this._dirty() || this._busy} @click=${this._discard}>Verwerfen</button>
              <button class="primary" ?disabled=${!this._dirty() || this._busy} @click=${this._save}>Speichern</button>`
          : nothing}
      </div>
      ${this._msg ? html`<div class="msg ${this._msg.kind}" @click=${() => (this._msg = undefined)}>${this._msg.text}</div>` : nothing}
      ${!this._caps
        ? html`<div class="hint">Lädt …</div>`
        : !dev
          ? html`<div class="hint">Noch kein Display angemeldet. Die App meldet sich beim Start bei HA an.</div>`
          : !this._cfg
            ? this._busy
              ? html`<div class="hint">Lädt …</div>`
              : this._renderSetup(dev)
            : html`<div class="main ${this.narrow ? "narrow" : ""}">
                <section class="box tree">${this._renderTree()}</section>
                <section class="box inspector">${this._renderInspector()}</section>
                <section class="box preview">
                  <div class="pv-head">
                    <span>Echtbild ${this._dirty() ? "(ungespeichert)" : ""}</span>
                    <button class="small" ?disabled=${this._pvBusy} @click=${() => this._schedulePreview(0)}>${this._pvBusy ? "rendert …" : "Neu"}</button>
                  </div>
                  ${this._pvErr ? html`<div class="msg error">${this._pvErr}</div>` : nothing}
                  ${this._preview
                    ? html`<img class="${this._pvBusy ? "busy" : ""}" src=${this._preview.url} style="aspect-ratio:${this._preview.w}/${this._preview.h}" alt="Echtbild" />`
                    : nothing}
                </section>
              </div>`}
    `;
  }

  static styles = css`
    :host { display: block; }
    .bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }
    .bar .spacer { flex: 1; }
    .dash { opacity: 0.85; }
    .main { display: grid; grid-template-columns: minmax(240px, 1fr) minmax(300px, 1.3fr) minmax(260px, 1fr); gap: 12px; align-items: start; }
    .main.narrow { grid-template-columns: 1fr; }
    .box {
      background: var(--card-background-color, #1c1c1c); border-radius: 12px; padding: 12px;
      border: 1px solid var(--divider-color, #333);
    }
    .preview { position: sticky; top: 8px; }
    .preview img { display: block; width: 100%; height: auto; border-radius: 10px; margin-top: 8px; }
    .preview img.busy { opacity: 0.6; }
    .pv-head { display: flex; justify-content: space-between; align-items: center; }
    .views { display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 8px; }
    .tab { border-radius: 8px 8px 0 0; }
    .tab.active { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); }
    .view-head { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
    .group { border-top: 1px solid var(--divider-color, #333); padding: 8px 0; }
    .group-head { font-weight: 600; font-size: 13px; opacity: 0.8; margin-bottom: 6px; display: flex; justify-content: space-between; }
    .item {
      display: flex; align-items: center; gap: 6px; padding: 6px 8px; border-radius: 8px; cursor: pointer; margin-bottom: 4px;
      background: var(--secondary-background-color, #2a2a2a);
    }
    .item.sel { outline: 2px solid var(--primary-color, #03a9f4); }
    .item.bad, .feature.bad { border-left: 3px solid var(--error-color, #f44336); }
    .item .lbl { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 13px; }
    .row-btns { display: inline-flex; gap: 2px; }
    .feature { border: 1px solid var(--divider-color, #333); border-radius: 8px; padding: 6px 8px; margin-bottom: 6px; }
    .feature-head { display: flex; align-items: center; gap: 6px; }
    .feature-head b { flex: 1; font-size: 13px; }
    .widths { display: flex; gap: 6px; align-items: center; flex-wrap: wrap; }
    .widths input { width: 60px; margin-left: 4px; }
    h3 { margin: 0 0 8px; font-size: 16px; }
    h4 { margin: 14px 0 6px; font-size: 14px; }
    .hint { opacity: 0.7; font-size: 13px; padding: 4px 0; }
    .msg { padding: 8px 10px; border-radius: 8px; margin: 6px 0; cursor: pointer; font-size: 13px; }
    .msg.error { background: rgba(244, 67, 54, 0.18); }
    .msg.ok { background: rgba(76, 175, 80, 0.18); }
    .msg.info { background: rgba(3, 169, 244, 0.15); }
    .row { display: flex; gap: 8px; margin: 8px 0; flex-wrap: wrap; }
    button, select, input {
      font: inherit; font-size: 13px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 8px; padding: 6px 10px;
    }
    button { cursor: pointer; }
    button:disabled { opacity: 0.45; cursor: default; }
    button.primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button.danger { color: var(--error-color, #f44336); }
    button.small { padding: 4px 8px; font-size: 12px; }
    button.mini { padding: 1px 6px; font-size: 12px; border-radius: 6px; }
    select.add { width: 100%; margin-top: 4px; }
  `;
}

if (!customElements.get("hapanel-editor")) customElements.define("hapanel-editor", HaPanelEditor);
