import { LitElement, css, html, nothing, type TemplateResult } from "lit";
import "./checklist";
import { errText, translator, type Translator } from "./i18n";

/*
 * Wanddisplay-Vergleich: das zugewiesene HA-Dashboard (ohne HA-Kopfleiste, in Displaygröße) neben einem
 * Screenshot des echten Displays. Wechselt man im Dashboard Ansicht, Unteransicht oder Pop-up, schaltet das
 * Display mit; nach jedem Antippen wird ein neuer Screenshot geholt.
 * Prüfung und Bereinigung laufen über die Integration (Reparaturen), Zuweisung über die Auswahl-Entität.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */

interface Device {
  device_id: string;
  name: string;
  width: number;
  height: number;
  density: number;
  app_version: string;
  dashboard: string;
  target?: string;
  online: boolean;
  /** ab App 0.27: Theme aus dem Profil des Display-Benutzers */
  theme?: { theme: string; mode: "light" | "dark" | "auto"; effective: string; dark: boolean; system_dark?: boolean } | null;
  /** ab Integration 0.16.0: Entitäten (Schlüssel → entity_id), HA-Gerät, ShellyElevate-Zuordnung */
  entities?: Record<string, string>;
  ha_device_id?: string | null;
  elevate?: { status?: string | null; entry?: string | null; device_id?: string | null };
}

/**
 * HAs Karten-Hilfen (window.loadCardHelpers) gibt es erst, wenn Lovelace geladen ist – in einer eigenen Seite nicht.
 * Übliches Vorgehen eigener Panels: Lovelace über HAs partial-panel-resolver nachladen (HA-intern; bricht es nach
 * einem Update, zeigt der Reiter den Hinweis auf die Geräteseite).
 */
async function cardHelpers(): Promise<any> {
  const w = window as any;
  if (!w.loadCardHelpers) {
    try {
      await Promise.race([customElements.whenDefined("partial-panel-resolver"), new Promise((r) => setTimeout(r, 3000))]);
      const ppr: any = document.createElement("partial-panel-resolver");
      ppr.hass = { panels: { tmp: { url_path: "tmp", component_name: "lovelace" } } };
      try {
        await ppr._updateRoutes();
      } catch {
        // routerOptions ist zu diesem Zeitpunkt schon gesetzt; der Rest braucht ein echtes hass
      }
      await ppr.routerOptions?.routes?.tmp?.load?.();
      await Promise.race([customElements.whenDefined("hui-view"), new Promise((r) => setTimeout(r, 5000))]);
    } catch {
      // Rückfall: Hinweis im Reiter
    }
  }
  return w.loadCardHelpers ? w.loadCardHelpers() : undefined;
}

/** Reiter „Display“: Gruppen mit den Schlüsseln der Entitäten (unique_id ohne Gerätekennung). */
const DISPLAY_GROUPS: [string, string[]][] = [
  ["grp_view", ["dashboard", "night_mode", "density"]],
  ["grp_screen", ["screen", "screen_saver", "screen_saver_delay", "wake_on_touch", "wake_on_proximity", "screen_wake", "screen_sleep"]],
  ["grp_brightness", ["auto_brightness", "min_brightness", "lux_dark", "lux_bright"]],
  ["grp_state", ["connected", "problems", "app_ram", "app_cpu", "ram", "loadavg"]],
  ["grp_diag", ["debug_prefetch"]],
];

interface ViewInfo {
  idx: number;
  title: string;
  path: string;
  subview: boolean;
  popups: string[];
}

/** Pop-up-Kennungen (Bubble Card) in einer Kartenliste, auch verschachtelt. */
function collectPopups(cards: any[], out: string[]): void {
  for (const c of cards ?? []) {
    if (!c || typeof c !== "object") continue;
    if (c.type === "custom:bubble-card" && c.card_type === "pop-up" && typeof c.hash === "string") out.push(c.hash.replace(/^#/, ""));
    if (Array.isArray(c.cards)) collectPopups(c.cards, out);
    if (c.card && typeof c.card === "object") collectPopups([c.card], out);
  }
}

interface Shot {
  url: string;
  w: number;
  h: number;
  at: number;
}

const KIOSK_CSS = `
  .header, .toolbar { display: none !important; }
  #view, hui-view-container { padding-top: 0 !important; margin-top: 0 !important; }
  :host { --header-height: 0px !important; }
`;


/** Element im Shadow-DOM suchen (begrenzte Tiefe). */
function deepFind(root: any, tag: string, depth = 0): any {
  // ohne instanceof: Elemente im iframe gehören zu einem anderen Fenster
  if (depth > 30 || !root) return undefined;
  const kids: any[] = [];
  if (root.shadowRoot) kids.push(root.shadowRoot);
  kids.push(...Array.from(root.children ?? []));
  for (const k of kids) {
    if (k.localName === tag) return k;
    const found = deepFind(k, tag, depth + 1);
    if (found) return found;
  }
  return undefined;
}

export class HaPanelCompare extends LitElement {
  declare hass: any;
  declare narrow: boolean;
  declare private _devices: Device[];
  declare private _deviceId: string;
  declare private _src: string;
  declare private _outside: boolean;
  declare private _sync: boolean;
  declare private _shot?: Shot;
  declare private _busy: boolean;
  declare private _err?: string;
  declare private _loc: string;
  declare private _views: ViewInfo[];
  declare private _side: "check" | "shot" | "display";
  declare private _themes: Record<string, any>;
  private _themeDefaults = { light: "default", dark: "" };
  declare private _themeBusy: boolean;
  private _editReq?: { path: (string | number)[]; tries: number; fired: number };

  static properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    _devices: { state: true },
    _themes: { state: true },
    _themeBusy: { state: true },
    _deviceId: { state: true },
    _src: { state: true },
    _outside: { state: true },
    _sync: { state: true },
    _shot: { state: true },
    _busy: { state: true },
    _err: { state: true },
    _loc: { state: true },
    _views: { state: true },
    _side: { state: true },
  };

  private _started = false;
  private _poll?: number;
  private _shotTimer?: number;
  private _shotAgain = false;
  private _hooked?: Window;
  /** Reiter „Display“: HAs Entitätenkarten (loadCardHelpers), außerhalb von Lit in .cards eingehängt */
  private _cards: any[] = [];
  private _cardsKey = "";
  private _cardsBuilding = false;

  /** Texte in der Sprache des HA-Benutzers (folgt einem Sprachwechsel beim nächsten Rendern). */
  private get _t(): Translator {
    return translator(this.hass);
  }

  constructor() {
    super();
    this._devices = [];
    this._themes = {};
    this._themeBusy = false;
    this._deviceId = "";
    this._src = "";
    this._outside = false;
    this._sync = true;
    this._busy = false;
    this._loc = "";
    this._views = [];
    this._side = "check";
  }

  protected updated(): void {
    if (this.hass && !this._started) {
      this._started = true;
      void this._init();
    }
    const dev = this._dev();
    if (dev) void this._syncCards(dev);
  }

  /** Entitätenkarten im Reiter „Display“ anlegen (bei Wechsel von Display, Sprache, Entitäten) bzw. hass weitergeben. */
  private async _syncCards(dev: Device): Promise<void> {
    const host = this.renderRoot?.querySelector(".cards") as HTMLElement | null;
    if (!host) return;
    const t = this._t;
    const groups = DISPLAY_GROUPS.map(([k, keys]) => [k, keys.map((x) => dev.entities?.[x]).filter((e): e is string => !!e)] as const)
      .filter(([, ents]) => ents.length);
    const key = `${dev.device_id}|${t.lang}|${JSON.stringify(groups)}`;
    if (key === this._cardsKey && host.childElementCount) {
      for (const c of this._cards) c.hass = this.hass;
      return;
    }
    if (this._cardsBuilding) return;
    this._cardsBuilding = true;
    try {
      if (!groups.length) {
        host.textContent = t("display_no_entities");
        this._cards = [];
      } else {
        const helpers = await cardHelpers();
        if (!helpers) throw new Error("loadCardHelpers");
        const cards = await Promise.all(
          groups.map(([k, ents]) => helpers.createCardElement({ type: "entities", title: t(k as any), entities: ents })),
        );
        for (const c of cards) c.hass = this.hass;
        host.replaceChildren(...cards);
        this._cards = cards;
      }
      this._cardsKey = key;
    } catch {
      host.textContent = t("cards_unavailable");
      this._cards = [];
      this._cardsKey = key;
    } finally {
      this._cardsBuilding = false;
    }
  }

  /** Innerhalb von HA navigieren (wie HAs navigate()). */
  private _navigateHa(path: string): void {
    history.pushState(null, "", path);
    window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
  }

  /** Reiter „Display“: Theme, ShellyElevate-Zuordnung, Verweise; darunter die Entitätenkarten. */
  private _renderDisplay(dev: Device): TemplateResult {
    const t = this._t;
    const el = dev.elevate;
    const st = el?.status || "none";
    const bad = st === "conflicts" || st === "unreadable";
    return html`<div class="drow">${this._renderTheme(dev)}</div>
      ${el
        ? html`<div class="drow">
            <span>${t("se_label")}</span>
            <span class=${bad ? "warn" : "meta"}>${t(("se_" + st) as any)}${el.entry ? ` · ${el.entry}` : ""}</span>
            ${el.device_id ? html`<button @click=${() => this._navigateHa(`/config/devices/device/${el.device_id}`)}>${t("open_se_device")}</button>` : nothing}
            ${bad ? html`<button @click=${() => this._navigateHa("/config/repairs")}>${t("open_repairs")}</button>` : nothing}
          </div>`
        : nothing}
      ${dev.ha_device_id
        ? html`<div class="drow"><button @click=${() => this._navigateHa(`/config/devices/device/${dev.ha_device_id}`)}>${t("open_device")}</button></div>`
        : nothing}
      <div class="cards"></div>`;
  }

  connectedCallback(): void {
    super.connectedCallback();
    this._poll = window.setInterval(() => this._watch(), 500);
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    if (this._poll) clearInterval(this._poll);
    if (this._shotTimer) clearTimeout(this._shotTimer);
    this._started = false;
  }

  private async _init(): Promise<void> {
    try {
      this._devices = await this.hass.callWS({ type: "hapanel/devices" });
      try {
        const th: any = await this.hass.callWS({ type: "frontend/get_themes" });
        this._themes = th?.themes ?? {};
        this._themeDefaults = { light: th?.default_theme || "default", dark: th?.default_dark_theme || "" };
      } catch {
        this._themes = {};
      }
      let remembered = "";
      try {
        remembered = localStorage.getItem("hapanel-compare-device") ?? "";
      } catch {
        /* ohne Speicher */
      }
      // ?device=<id> (Link aus den HA-Reparaturen) hat Vorrang vor der zuletzt gewählten Auswahl
      const wanted = new URLSearchParams(location.search).get("device") ?? "";
      const dev =
        this._devices.find((d) => d.device_id === wanted) ??
        this._devices.find((d) => d.device_id === remembered) ??
        this._devices.find((d) => d.online) ??
        this._devices[0];
      if (dev) this._select(dev.device_id);
    } catch (e) {
      this._err = this._t("devices_failed", { err: errText(e, this._t) });
    }
  }

  /** Theme bzw. Modus fürs Display setzen; die App schreibt ins Profil ihres Benutzers und meldet den neuen Stand. */
  private async _setTheme(dev: Device, theme: string, mode: string): Promise<void> {
    this._themeBusy = true;
    try {
      await this.hass.callWS({ type: "hapanel/device/set_theme", device_id: dev.device_id, theme, mode });
      await new Promise((r) => setTimeout(r, 600));
      this._devices = await this.hass.callWS({ type: "hapanel/devices" });
    } catch (e) {
      this._err = this._t("theme_failed", { err: errText(e, this._t) });
    } finally {
      this._themeBusy = false;
    }
  }

  /**
   * Hat das Theme einen Hell/Dunkel-Umschalter? Wie HA (ha-pick-theme-row): HA-Standard-Theme, „Standard“ mit
   * Standard-Hell- und -Dunkel-Theme, oder ein Theme mit beiden Modi. Sonst gibt es keinen Modus.
   */
  private _hasModes(theme: string): boolean {
    const resolved = theme || this._themeDefaults.light;
    if (resolved === "default") return true;
    if (!theme && this._themeDefaults.dark) return true;
    const m = this._themes[resolved]?.modes;
    return !!m && "light" in m && "dark" in m;
  }

  private _renderTheme(dev: Device): TemplateResult | typeof nothing {
    const t = this._t;
    const st = dev.theme;
    if (!st) return html`<span class="meta">${t("theme_old_app")}</span>`;
    const names = Object.keys(this._themes).sort((a, b) => a.localeCompare(b));
    const cur = st.theme || "";
    const cardMod = cur && Object.keys(this._themes[cur] ?? {}).some((k) => k.startsWith("card-mod"));
    const off = !dev.online || this._themeBusy;
    return html`<label class="theme">${t("theme")}
        <select ?disabled=${off} @change=${(e: Event) => {
          const n = (e.target as HTMLSelectElement).value;
          this._setTheme(dev, n, this._hasModes(n) ? st.mode : "auto");
        }}>
          <option value="" ?selected=${cur === ""}>${t("theme_default")}</option>
          ${names.map((n) => html`<option value=${n} ?selected=${n === cur}>${n}</option>`)}
          ${cur && !names.includes(cur) ? html`<option value=${cur} selected>${cur}</option>` : nothing}
        </select>
        ${this._hasModes(cur)
          ? html`<select ?disabled=${off} @change=${(e: Event) => this._setTheme(dev, cur, (e.target as HTMLSelectElement).value)}>
              ${(["auto", "light", "dark"] as const).map((m) => html`<option value=${m} ?selected=${m === st.mode}>${t(`mode_${m}`)}</option>`)}
            </select>`
          : nothing}</label>
      ${st.effective !== (cur || "default") || (st.mode === "auto")
        ? html`<span class="meta" title=${st.mode === "auto" && this._hasModes(cur) ? t("theme_auto_hint") : ""}>${t("theme_effective", { theme: st.effective === "default" ? t("theme_default") : st.effective, mode: t(st.dark ? "mode_dark" : "mode_light") })}</span>`
        : nothing}
      ${cardMod ? html`<span class="meta warn" title=${t("theme_cardmod")}>⚠ ${t("theme_cardmod_short")}</span>` : nothing}`;
  }

  private _dev(): Device | undefined {
    return this._devices.find((d) => d.device_id === this._deviceId);
  }

  private _dash(dev?: Device): string {
    return dev?.target || dev?.dashboard || "";
  }

  private _select(id: string): void {
    this._deviceId = id;
    try {
      localStorage.setItem("hapanel-compare-device", id);
    } catch {
      /* ohne Speicher */
    }
    this._shot = undefined;
    this._err = undefined;
    this._loc = "";
    this._home();
    this._scheduleShot(300);
  }

  private _showShot(): void {
    this._side = "shot";
    this._scheduleShot(0);
  }

  /** Aus der Prüfliste: im Vergleich die Ansicht im HA-Bearbeitungsmodus öffnen und den Karteneditor aufrufen. */
  private _openEditor(view: number, path?: (string | number)[]): void {
    const dash = this._dash(this._dev());
    if (!dash) return;
    this._loc = "";
    this._hooked = undefined;
    void this._loadViews();
    this._src = `/${dash}/${view}?edit=1&hapanel=${Date.now()}`;
    this._editReq = path ? { path, tries: 0, fired: 0 } : undefined;
  }

  /** Editor im eingebetteten Dashboard öffnen: HA-Bearbeitungselement (Karte/Badge) mit längstem passendem Pfad. */
  private _openCardEditor(doc: any, win: any): void {
    const req = this._editReq;
    if (!req) return;
    if (++req.tries > 60) {
      this._editReq = undefined;
      this._err = this._t("editor_failed");
      return;
    }
    const root = deepFind(doc, "hui-root");
    if (!root?.lovelace) return;
    if (!root.lovelace.editMode) {
      root.lovelace.setEditMode?.(true);
      return;
    }
    if (deepFind(doc, "hui-dialog-edit-card") || deepFind(doc, "hui-dialog-edit-badge")) {
      this._editReq = undefined;
      return;
    }
    const cands: any[] = [];
    const walk = (n: any, d = 0): void => {
      if (!n || d > 40) return;
      if (n.localName === "hui-card-edit-mode" || n.localName === "hui-badge-edit-mode") cands.push(n);
      if (n.shadowRoot) walk(n.shadowRoot, d + 1);
      for (const c of Array.from(n.children ?? [])) walk(c, d + 1);
    };
    walk(root);
    let el: any;
    for (const c of cands) {
      const cp: unknown[] = Array.isArray(c.path) ? c.path : [];
      if (cp.length && cp.length <= req.path.length && cp.every((x, i) => x === req.path[i]) && (!el || cp.length > el.path.length)) el = c;
    }
    if (!el) {
      // kein Einzeleditor (z. B. Ansichtseinstellung): Bearbeitungsmodus genügt, sobald HA die Elemente gerendert hat
      if (cands.length && req.tries > 6) this._editReq = undefined;
      return;
    }
    // alle ~1,5 s erneut auslösen, bis der Dialog offen ist (HA rendert verzögert)
    if (req.fired && req.tries % 3) return;
    req.fired++;
    el.scrollIntoView?.({ block: "center" });
    const ev = el.localName === "hui-badge-edit-mode" ? "ll-edit-badge" : "ll-edit-card";
    el.dispatchEvent(new win.CustomEvent(ev, { detail: { path: el.path }, bubbles: true, composed: true }));
  }


  /** Ansichten und Pop-ups des Dashboards für die Leiste laden (die HA-Tabs sind ausgeblendet). */
  private async _loadViews(): Promise<void> {
    const dash = this._dash(this._dev());
    this._views = [];
    if (!dash) return;
    try {
      const cfg = await this.hass.callWS({ type: "lovelace/config", url_path: dash });
      this._views = (cfg?.views ?? []).map((v: any, idx: number) => {
        const pops: string[] = [];
        collectPopups(v.cards ?? [], pops);
        for (const sec of v.sections ?? []) collectPopups(sec.cards ?? [], pops);
        if (v.header?.card) collectPopups([v.header.card], pops);
        return { idx, title: v.title || v.path || this._t("view_n", { n: idx + 1 }), path: v.path ?? String(idx), subview: !!v.subview, popups: [...new Set(pops)] };
      });
    } catch {
      /* ohne Leiste */
    }
  }

  /** Im eingebetteten Dashboard wechseln wie HA selbst (Adresse + location-changed). */
  private _go(path: string, hash = ""): void {
    const win = this._frame()?.contentWindow as any;
    const dash = this._dash(this._dev());
    if (!win || !dash) return;
    try {
      const target = `/${dash}/${path}`;
      if (win.location.pathname !== target) {
        win.history.pushState(null, "", target);
        win.dispatchEvent(new win.CustomEvent("location-changed", { detail: { replace: false } }));
      }
      // Bubble Card öffnet Pop-ups über den Hash; leerer Hash schließt sie
      if (hash) win.location.hash = `#${hash}`;
      else if (win.location.hash) win.history.pushState(null, "", target);
      if (!hash && win.location.hash === "") win.dispatchEvent(new win.HashChangeEvent("hashchange"));
    } catch {
      /* Wechsel nicht möglich */
    }
  }

  private _curView(): ViewInfo | undefined {
    const part = this._loc.split("#")[0].split("/")[2] ?? "";
    return this._views.find((v) => v.path === part) ?? this._views.find((v) => String(v.idx) === part) ?? this._views[0];
  }

  private _home(): void {
    void this._loadViews();
    const dash = this._dash(this._dev());
    // neue Adresse erzwingt Neuladen, auch wenn sie gleich bleibt
    this._src = dash ? `/${dash}?hapanel=${Date.now()}` : "";
    this._outside = false;
  }

  private _frame(): HTMLIFrameElement | null {
    return this.renderRoot?.querySelector("iframe") ?? null;
  }

  /** Läuft alle 500 ms: Kopfleiste ausblenden, Adresse beobachten, Antippen mitbekommen. */
  private _watch(): void {
    const frame = this._frame();
    const dash = this._dash(this._dev());
    if (!frame || !dash) return;
    let win: Window | null = null;
    let path = "";
    try {
      win = frame.contentWindow;
      path = `${win?.location.pathname ?? ""}${win?.location.hash ?? ""}`;
    } catch {
      return;
    }
    if (!win || !path || path === "blank") return;
    this._kiosk(frame);
    try {
      this._openCardEditor(frame.contentDocument, win);
    } catch {
      /* dann bleibt es beim Bearbeitungsmodus */
    }
    if (win !== this._hooked) {
      this._hooked = win;
      // nur zuhören, nichts abfangen: nach dem Antippen ändert sich ggf. Sichtbarkeit/Zustand
      win.addEventListener("click", () => this._scheduleShot(1200), { capture: true, passive: true });
    }
    const inside = path.startsWith(`/${dash}`);
    if (inside !== !this._outside) this._outside = !inside;
    if (!inside || path === this._loc) return;
    this._loc = path;
    if (this._sync) void this._navigate(path);
  }

  private _kiosk(frame: HTMLIFrameElement): void {
    try {
      const doc = frame.contentDocument;
      if (!doc) return;
      const root = deepFind(doc, "hui-root");
      const sr = root?.shadowRoot;
      if (!sr) return;
      let st = sr.getElementById("hapanel-kiosk");
      if (!st) {
        st = doc.createElement("style");
        st.id = "hapanel-kiosk";
        sr.appendChild(st);
      }
      // im Bearbeitungsmodus bleibt HAs Kopfleiste sichtbar (Fertig, Hinzufügen …)
      const css = root.lovelace?.editMode ? "" : KIOSK_CSS;
      if (st.textContent !== css) st.textContent = css;
    } catch {
      /* ohne Ausblenden geht es auch */
    }
  }

  private async _navigate(path: string): Promise<void> {
    const dev = this._dev();
    if (!dev?.online) {
      this._err = this._t("not_connected");
      return;
    }
    try {
      await this.hass.callWS({ type: "hapanel/device/navigate", device_id: dev.device_id, path });
      this._scheduleShot(700);
    } catch (e) {
      this._err = this._t("navigate_failed", { err: errText(e, this._t) });
      this._scheduleShot(300);
    }
  }

  private _scheduleShot(ms: number): void {
    if (this._side !== "shot") return; // Screenshots nur, wenn rechts das Echtbild gezeigt wird
    if (this._shotTimer) clearTimeout(this._shotTimer);
    this._shotTimer = window.setTimeout(() => void this._takeShot(), ms);
  }

  private async _takeShot(): Promise<void> {
    const dev = this._dev();
    if (!dev) return;
    if (this._busy) {
      this._shotAgain = true;
      return;
    }
    this._busy = true;
    this._err = undefined;
    try {
      const res = await this.hass.callWS({ type: "hapanel/preview", device_id: dev.device_id, source: "screen", scale: 0.5, quality: 80 });
      this._shot = { url: `data:image/jpeg;base64,${res.image}`, w: res.width, h: res.height, at: Date.now() };
    } catch (e) {
      this._err = this._t("screenshot_failed", { err: errText(e, this._t) });
    } finally {
      this._busy = false;
      if (this._shotAgain) {
        this._shotAgain = false;
        this._scheduleShot(200);
      }
    }
  }

  private _size(dev: Device): { w: number; h: number; s: number } {
    const den = dev.density || 1.5;
    const w = Math.round(dev.width / den);
    const h = Math.round(dev.height / den);
    const s = Math.min(1, (window.innerHeight - 290) / h);
    return { w, h, s: Math.max(0.4, Math.round(s * 1000) / 1000) };
  }

  private _renderNav(): TemplateResult | typeof nothing {
    if (!this._views.length) return nothing;
    const t = this._t;
    const cur = this._curView();
    const hash = this._loc.split("#")[1] ?? "";
    return html`<div class="nav">
      ${this._views.map(
        (v) => html`<button class="${cur?.idx === v.idx ? "on" : ""} ${v.subview ? "sub" : ""}" title=${t(v.subview ? "subview" : "view")} @click=${() => this._go(v.path)}>
          ${v.subview ? "↳ " : ""}${v.title}
        </button>`,
      )}
    </div>
    ${cur?.popups.length
      ? html`<div class="nav pops">
          <span class="lbl">${t("popups")}</span>
          ${cur.popups.map((h) => html`<button class=${hash === h ? "on" : ""} @click=${() => this._go(cur.path, h)}>#${h}</button>`)}
          ${hash ? html`<button @click=${() => this._go(cur.path)}>${t("close")}</button>` : nothing}
        </div>`
      : nothing}`;
  }

  protected render(): TemplateResult {
    const t = this._t;
    const dev = this._dev();
    const f = dev ? this._size(dev) : undefined;
    const side = (key: "check" | "shot" | "display", label: string, go: () => void) =>
      html`<button class=${this._side === key ? "on" : ""} @click=${go}>${label}</button>`;
    return html`
      <header class="card head">
        ${this.narrow
          ? html`<button class="icon" title=${t("menu")} @click=${() => this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }))}>☰</button>`
          : nothing}
        <h1>${t("title")}</h1>
        <select class="dev" @change=${(e: Event) => this._select((e.target as HTMLSelectElement).value)}>
          ${this._devices.map((d) => html`<option value=${d.device_id} ?selected=${d.device_id === this._deviceId}>${d.name.split(" · ")[0]}</option>`)}
        </select>
        ${dev
          ? html`<span class="chip ${dev.online ? "ok" : "off"}">${t(dev.online ? "state_online" : "state_offline")}</span>
              <span class="meta">${this._dash(dev) || t("no_dashboard")} · ${t("app_version", { version: dev.app_version })}</span>`
          : nothing}
        <span class="spacer"></span>
        ${dev
          ? html`<label class="switch"><input type="checkbox" .checked=${this._sync} @change=${(e: Event) => (this._sync = (e.target as HTMLInputElement).checked)} /> ${t("sync")}</label>`
          : nothing}
      </header>
      ${this._err ? html`<div class="msg" @click=${() => (this._err = undefined)}>${this._err}</div>` : nothing}
      ${!dev
        ? html`<div class="card hint">${t("no_device")}</div>`
        : !this._dash(dev)
          ? html`<div class="card hint">${t("no_assigned")}</div><section class="card"><div class="disp">${this._renderDisplay(dev)}</div></section>`
          : html`<div class="pair">
              <section class="card col">
                <div class="card-head">
                  <h2>${t("ha_dashboard")}</h2>
                  <span class="spacer"></span>
                  ${this._outside ? html`<button class="primary" @click=${() => this._home()}>${t("back")}</button>` : nothing}
                </div>
                ${this._renderNav()}
                <div class="box" style="width:${f!.w * f!.s}px;height:${f!.h * f!.s}px">
                  <iframe src=${this._src} style="width:${f!.w}px;height:${f!.h}px;transform:scale(${f!.s})" title=${t("ha_dashboard")}></iframe>
                </div>
              </section>
              <section class="card col side">
                <div class="card-head">
                  <span class="seg">
                    ${side("check", t("tab_checklist"), () => (this._side = "check"))}
                    ${side("shot", t("tab_screen"), () => this._showShot())}
                    ${side("display", t("tab_display"), () => (this._side = "display"))}
                  </span>
                  <span class="spacer"></span>
                  ${this._side === "shot"
                    ? html`${this._shot ? html`<span class="meta">${new Date(this._shot.at).toLocaleTimeString(t.lang)}</span>` : nothing}
                        <button ?disabled=${this._busy} @click=${() => this._takeShot()}>${t(this._busy ? "screenshot_busy" : "screenshot")}</button>`
                    : nothing}
                </div>
                ${this._side === "check"
                  ? html`<div class="list" style="height:${f!.h * f!.s}px">
                      <hapanel-checklist
                        .hass=${this.hass}
                        .deviceId=${dev.device_id}
                        @open-editor=${(e: CustomEvent) => this._openEditor(e.detail.view, e.detail.path)}
                      ></hapanel-checklist>
                    </div>`
                  : this._side === "display"
                    ? html`<div class="list disp" style="height:${f!.h * f!.s}px">${this._renderDisplay(dev)}</div>`
                    : html`<div class="box shot" style="width:${f!.w * f!.s}px;height:${f!.h * f!.s}px">
                        ${this._shot ? html`<img class=${this._busy ? "busy" : ""} src=${this._shot.url} alt=${t("screenshot_alt")} />` : html`<div class="hint">${t("no_screenshot")}</div>`}
                      </div>`}
              </section>
            </div>`}
    `;
  }

  /* Maße nach HA: Grundschrift 16 px, Bedienelemente mindestens 40 px hoch, Abstände 8/16 px, Karten wie ha-card. */
  static styles = css`
    :host {
      display: block; min-height: 100vh; box-sizing: border-box; padding: 16px;
      background: var(--primary-background-color); color: var(--primary-text-color);
      font-family: var(--ha-font-family-body, Roboto, sans-serif); font-size: 16px; line-height: 1.4;
    }
    .card {
      background: var(--ha-card-background, var(--card-background-color, #1c1c1c));
      border: var(--ha-card-border-width, 1px) solid var(--ha-card-border-color, var(--divider-color, #333));
      border-radius: var(--ha-card-border-radius, 12px); padding: 16px; box-sizing: border-box; margin-bottom: 16px;
    }
    .head { display: flex; flex-wrap: wrap; gap: 12px 16px; align-items: center; }
    h1 { font-size: 24px; font-weight: 400; margin: 0 8px 0 0; }
    h2 { font-size: 18px; font-weight: 500; margin: 0; }
    .meta { color: var(--secondary-text-color); font-size: 15px; }
    .spacer { flex: 1; }
    .chip { font-size: 14px; font-weight: 500; padding: 4px 12px; border-radius: 16px; }
    .chip.ok { background: rgba(76, 175, 80, 0.2); color: var(--success-color, #4caf50); }
    .chip.off { background: rgba(158, 158, 158, 0.2); color: var(--secondary-text-color); }
    .pair { display: flex; gap: 16px; flex-wrap: wrap; align-items: flex-start; }
    .col { margin-bottom: 0; }
    .side { flex: 1; min-width: 380px; }
    .card-head { display: flex; flex-wrap: wrap; gap: 12px; align-items: center; margin-bottom: 12px; min-height: 40px; }
    .list { overflow: auto; border-radius: 10px; border: 1px solid var(--divider-color, #444); padding: 0 16px; box-sizing: border-box; }
    .box { position: relative; overflow: hidden; border-radius: 10px; border: 1px solid var(--divider-color, #444); background: #000; }
    iframe { border: 0; transform-origin: 0 0; display: block; background: var(--primary-background-color); }
    .shot img { display: block; width: 100%; height: 100%; object-fit: contain; object-position: top; }
    .shot img.busy { opacity: 0.6; }
    .hint { color: var(--secondary-text-color); font-size: 16px; padding: 16px; }
    .msg { padding: 12px 16px; border-radius: 10px; margin: 0 0 16px; background: rgba(244, 67, 54, 0.18); cursor: pointer; }
    .nav { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 12px; align-items: center; }
    .nav button.on, .seg button.on, button.primary {
      background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent;
    }
    .nav button.sub { font-style: italic; }
    .nav .lbl { color: var(--secondary-text-color); font-size: 15px; }
    .seg { display: inline-flex; border: 1px solid var(--divider-color, #444); border-radius: 10px; overflow: hidden; }
    .seg button { border: 0; border-radius: 0; min-width: 110px; }
    .seg button + button { border-left: 1px solid var(--divider-color, #444); }
    button, select {
      font: inherit; font-size: 15px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 10px; padding: 8px 16px; min-height: 40px; cursor: pointer;
    }
    select.dev { font-size: 17px; min-width: 220px; }
    button.icon { min-width: 40px; padding: 8px; }
    button:disabled { opacity: 0.45; cursor: default; }
    label { font-size: 15px; }
    label.switch { display: inline-flex; gap: 8px; align-items: center; cursor: pointer; }
    label.switch input { width: 20px; height: 20px; }
    label.theme { display: inline-flex; flex-wrap: wrap; gap: 8px; align-items: center; }
    .warn { color: var(--warning-color, #ffa600); }
    .disp { padding: 16px; }
    .drow { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; font-size: 16px; margin-bottom: 16px; }
    .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 16px; align-items: start; }
  `;
}

if (!customElements.get("hapanel-builder")) customElements.define("hapanel-builder", HaPanelCompare);
