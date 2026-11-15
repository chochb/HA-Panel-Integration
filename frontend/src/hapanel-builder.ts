import { LitElement, css, html, nothing, type TemplateResult } from "lit";
import "./checklist";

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
}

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

const errText = (e: unknown): string =>
  (e as { message?: string })?.message ?? (typeof e === "string" ? e : JSON.stringify(e));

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
  declare private _tab: "compare" | "check";
  declare private _views: ViewInfo[];
  declare private _side: "check" | "shot";
  private _editReq?: { path: (string | number)[]; tries: number; fired: number };

  static properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    _devices: { state: true },
    _deviceId: { state: true },
    _src: { state: true },
    _outside: { state: true },
    _sync: { state: true },
    _shot: { state: true },
    _busy: { state: true },
    _err: { state: true },
    _loc: { state: true },
    _tab: { state: true },
    _views: { state: true },
    _side: { state: true },
  };

  private _started = false;
  private _poll?: number;
  private _shotTimer?: number;
  private _shotAgain = false;
  private _hooked?: Window;

  constructor() {
    super();
    this._devices = [];
    this._deviceId = "";
    this._src = "";
    this._outside = false;
    this._sync = true;
    this._busy = false;
    this._loc = "";
    this._tab = "compare";
    this._views = [];
    this._side = "check";
  }

  protected updated(): void {
    if (this.hass && !this._started) {
      this._started = true;
      void this._init();
    }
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
      let remembered = "";
      try {
        remembered = localStorage.getItem("hapanel-compare-device") ?? "";
      } catch {
        /* ohne Speicher */
      }
      const dev = this._devices.find((d) => d.device_id === remembered) ?? this._devices.find((d) => d.online) ?? this._devices[0];
      if (dev) this._select(dev.device_id);
    } catch (e) {
      this._err = `Displays konnten nicht geladen werden: ${errText(e)}`;
    }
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

  private _setTab(t: "compare" | "check"): void {
    this._tab = t;
    if (t === "compare") {
      this._loc = "";
      this._hooked = undefined;
      this._home();
      this._scheduleShot(300);
    }
  }

  private _showShot(): void {
    this._side = "shot";
    this._scheduleShot(0);
  }

  /** Aus der Prüfliste: im Vergleich die Ansicht im HA-Bearbeitungsmodus öffnen und den Karteneditor aufrufen. */
  private _openEditor(view: number, path?: (string | number)[]): void {
    const dash = this._dash(this._dev());
    if (!dash) return;
    this._tab = "compare";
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
      this._err = "Editor konnte nicht geöffnet werden – Element bitte im Bearbeitungsmodus anklicken.";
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
        return { idx, title: v.title || v.path || `Ansicht ${idx + 1}`, path: v.path ?? String(idx), subview: !!v.subview, popups: [...new Set(pops)] };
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
      this._err = "Display nicht verbunden.";
      return;
    }
    try {
      await this.hass.callWS({ type: "hapanel/device/navigate", device_id: dev.device_id, path });
      this._scheduleShot(700);
    } catch (e) {
      this._err = `Display konnte nicht umschalten: ${errText(e)}`;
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
      this._err = `Screenshot fehlgeschlagen: ${errText(e)}`;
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
    const s = Math.min(1, (window.innerHeight - 170) / h);
    return { w, h, s: Math.max(0.4, Math.round(s * 1000) / 1000) };
  }

  private _renderNav(): TemplateResult | typeof nothing {
    if (!this._views.length) return nothing;
    const cur = this._curView();
    const hash = this._loc.split("#")[1] ?? "";
    return html`<div class="nav">
      ${this._views.map(
        (v) => html`<button class="${cur?.idx === v.idx ? "on" : ""} ${v.subview ? "sub" : ""}" title=${v.subview ? "Unteransicht" : "Ansicht"} @click=${() => this._go(v.path)}>
          ${v.subview ? "↳ " : ""}${v.title}
        </button>`,
      )}
    </div>
    ${cur?.popups.length
      ? html`<div class="nav pops">
          <span class="lbl">Pop-ups:</span>
          ${cur.popups.map((h) => html`<button class=${hash === h ? "on" : ""} @click=${() => this._go(cur.path, h)}>#${h}</button>`)}
          ${hash ? html`<button @click=${() => this._go(cur.path)}>schließen</button>` : nothing}
        </div>`
      : nothing}`;
  }

  protected render(): TemplateResult {
    const dev = this._dev();
    const f = dev ? this._size(dev) : undefined;
    return html`
      <div class="toolbar">
        ${this.narrow
          ? html`<button class="menu" title="Menü" @click=${() => this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }))}>☰</button>`
          : nothing}
        <h1>Wanddisplays</h1>
        <select @change=${(e: Event) => this._select((e.target as HTMLSelectElement).value)}>
          ${this._devices.map((d) => html`<option value=${d.device_id} ?selected=${d.device_id === this._deviceId}>${d.online ? "●" : "○"} ${d.name.split(" · ")[0]}</option>`)}
        </select>
        ${dev ? html`<span class="meta">${this._dash(dev) || "kein Dashboard"} · App ${dev.app_version}</span>` : nothing}
        <span class="tabs">
          <button class=${this._tab === "compare" ? "on" : ""} @click=${() => this._setTab("compare")}>Vergleich</button>
          <button class=${this._tab === "check" ? "on" : ""} @click=${() => this._setTab("check")}>Prüfliste</button>
        </span>
        <span class="spacer"></span>
        ${this._tab === "compare"
          ? html`<label><input type="checkbox" .checked=${this._sync} @change=${(e: Event) => (this._sync = (e.target as HTMLInputElement).checked)} /> Display mitschalten</label>
              ${this._side === "shot"
                ? html`<button ?disabled=${!dev || this._busy} @click=${() => this._takeShot()}>${this._busy ? "Screenshot …" : "Screenshot"}</button>`
                : nothing}`
          : nothing}
      </div>
      ${this._err ? html`<div class="msg" @click=${() => (this._err = undefined)}>${this._err}</div>` : nothing}
      ${dev && this._tab === "check"
        ? html`<hapanel-checklist
            .hass=${this.hass}
            .deviceId=${dev.device_id}
            @open-editor=${(e: CustomEvent) => this._openEditor(e.detail.view, e.detail.path)}
          ></hapanel-checklist>`
        : !dev
        ? html`<div class="hint">Noch kein Display angemeldet.</div>`
        : !this._dash(dev)
          ? html`<div class="hint">Dem Display ist kein Dashboard zugewiesen (Gerät → Auswahl „Dashboard“).</div>`
          : html`${this._renderNav()}<div class="pair">
              <div class="col">
                <div class="cap">
                  HA-Dashboard
                  ${this._outside ? html`<button class="back" @click=${() => this._home()}>← Zurück zum Dashboard</button>` : nothing}
                </div>
                <div class="box" style="width:${f!.w * f!.s}px;height:${f!.h * f!.s}px">
                  <iframe src=${this._src} style="width:${f!.w}px;height:${f!.h}px;transform:scale(${f!.s})" title="HA-Dashboard"></iframe>
                </div>
              </div>
              <div class="col side">
                <div class="cap">
                  <span class="tabs">
                    <button class=${this._side === "check" ? "on" : ""} @click=${() => (this._side = "check")}>Prüfliste</button>
                    <button class=${this._side === "shot" ? "on" : ""} @click=${() => this._showShot()}>Echtbild</button>
                  </span>
                  ${this._side === "shot" && this._shot ? html`<span class="age">${new Date(this._shot.at).toLocaleTimeString()}</span>` : nothing}
                </div>
                ${this._side === "check"
                  ? html`<div class="list" style="height:${f!.h * f!.s}px">
                      <hapanel-checklist
                        .hass=${this.hass}
                        .deviceId=${dev.device_id}
                        @open-editor=${(e: CustomEvent) => this._openEditor(e.detail.view, e.detail.path)}
                      ></hapanel-checklist>
                    </div>`
                  : html`<div class="box shot" style="width:${f!.w * f!.s}px;height:${f!.h * f!.s}px">
                      ${this._shot ? html`<img class=${this._busy ? "busy" : ""} src=${this._shot.url} alt="Screenshot vom Display" />` : html`<div class="hint">Noch kein Screenshot.</div>`}
                    </div>`}
              </div>
            </div>`}
    `;
  }

  static styles = css`
    :host {
      display: block; min-height: 100vh; box-sizing: border-box; padding: 0 16px 16px;
      background: var(--primary-background-color); color: var(--primary-text-color);
      font-family: var(--ha-font-family-body, Roboto, sans-serif);
    }
    .toolbar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; height: auto; min-height: var(--header-height, 56px); }
    h1 { font-size: 20px; font-weight: 400; margin: 0 8px 0 0; }
    .meta { opacity: 0.75; font-size: 13px; }
    .spacer { flex: 1; }
    .pair { display: flex; gap: 24px; flex-wrap: wrap; align-items: flex-start; }
    .cap { display: flex; gap: 10px; align-items: center; font-size: 13px; opacity: 0.85; margin-bottom: 6px; min-height: 30px; }
    .age { opacity: 0.7; }
    .side { flex: 1; min-width: 340px; }
    .side .tabs { margin-left: 0; }
    .list { overflow: auto; border-radius: 12px; border: 1px solid var(--divider-color, #444); padding: 0 12px; box-sizing: border-box; }
    .box { position: relative; overflow: hidden; border-radius: 12px; border: 1px solid var(--divider-color, #444); background: #000; }
    iframe { border: 0; transform-origin: 0 0; display: block; background: var(--primary-background-color); }
    .shot img { display: block; width: 100%; height: 100%; object-fit: contain; object-position: top; }
    .shot img.busy { opacity: 0.6; }
    .hint { opacity: 0.7; font-size: 13px; padding: 12px; }
    .msg { padding: 8px 10px; border-radius: 8px; margin: 6px 0; background: rgba(244, 67, 54, 0.18); cursor: pointer; font-size: 13px; }
    .nav { display: flex; flex-wrap: wrap; gap: 6px; margin: 4px 0 8px; align-items: center; }
    .nav button { padding: 4px 10px; font-size: 12px; }
    .nav button.on { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    .nav button.sub { font-style: italic; }
    .nav .lbl { font-size: 12px; opacity: 0.7; }
    .tabs { display: inline-flex; gap: 4px; margin-left: 8px; }
    .tabs button.on { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button, select {
      font: inherit; font-size: 13px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 8px; padding: 6px 10px; cursor: pointer;
    }
    button:disabled { opacity: 0.45; cursor: default; }
    button.back { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    label { font-size: 13px; }
  `;
}

if (!customElements.get("hapanel-builder")) customElements.define("hapanel-builder", HaPanelCompare);
