import { LitElement, css, html, nothing, type TemplateResult } from "lit";

/*
 * Panel-Builder, Modus „Bauen“: das Dashboard des Displays in HAs eigenem Editor (eingebettet in Displaybreite,
 * 1:1 HA), daneben eine Prüfliste gegen die Fähigkeiten der App und das Echtbild vom Display.
 * Nach jedem Speichern in HA (lovelace_updated) wird neu geprüft. Keine Eingriffe in HAs Oberfläche.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
type Cfg = any;
type PathT = (string | number)[];
type Level = "ok" | "superfluous" | "partial" | "unsupported";

interface Finding {
  level: Level;
  message: string;
  target: PathT | null;
  where: string;
  default: boolean;
  replacement?: Record<string, unknown>;
}

interface TreeNode {
  kind: string;
  path: PathT;
  where: string;
  label: string;
  level: Level;
  findings: Finding[];
  children: TreeNode[];
}

interface Analysis {
  app_version: string;
  tree: TreeNode;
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

interface Entry {
  node: TreeNode;
  findings: Finding[];
}

const LEVEL_TEXT: Record<Level, string> = {
  ok: "geht",
  partial: "teilweise",
  superfluous: "überflüssig",
  unsupported: "geht nicht",
};

/** Höhe der HA-Kopfleiste, die es in der App nicht gibt. */
const HA_HEADER = 56;

const errText = (e: unknown): string =>
  (e as { message?: string })?.message ?? (typeof e === "string" ? e : JSON.stringify(e));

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

export class HaPanelEditor extends LitElement {
  declare hass: any;
  declare narrow: boolean;
  declare private _devices: Device[];
  declare private _dashboards: Dashboard[];
  declare private _deviceId: string;
  declare private _cfg?: Cfg;
  declare private _analysis?: Analysis;
  declare private _viewIdx: number;
  declare private _frameSrc: string;
  declare private _busy: boolean;
  declare private _msg?: { kind: "ok" | "error" | "info"; text: string };
  declare private _preview?: { url: string; w: number; h: number; at: number };
  declare private _pvBusy: boolean;
  declare private _pvErr?: string;
  declare private _newTitle: string;
  declare private _assignPath: string;
  declare private _showAll: boolean;

  static properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    _devices: { state: true },
    _dashboards: { state: true },
    _deviceId: { state: true },
    _cfg: { state: true },
    _analysis: { state: true },
    _viewIdx: { state: true },
    _frameSrc: { state: true },
    _busy: { state: true },
    _msg: { state: true },
    _preview: { state: true },
    _pvBusy: { state: true },
    _pvErr: { state: true },
    _newTitle: { state: true },
    _assignPath: { state: true },
    _showAll: { state: true },
  };

  private _started = false;
  private _pvTimer?: number;
  private _pvAgain = false;
  private _unsub?: () => void;
  private _poll?: number;
  private _reTimer?: number;

  constructor() {
    super();
    this._devices = [];
    this._dashboards = [];
    this._deviceId = "";
    this._viewIdx = 0;
    this._frameSrc = "";
    this._busy = false;
    this._pvBusy = false;
    this._newTitle = "";
    this._assignPath = "";
    this._showAll = false;
  }

  protected updated(): void {
    if (this.hass && !this._started) {
      this._started = true;
      void this._init();
    }
  }

  connectedCallback(): void {
    super.connectedCallback();
    this._poll = window.setInterval(() => this._trackView(), 1000);
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    if (this._pvTimer) clearTimeout(this._pvTimer);
    if (this._poll) clearInterval(this._poll);
    this._unsub?.();
    this._unsub = undefined;
    this._started = false;
  }

  // ------------------------------------------------------------ Laden

  private async _init(): Promise<void> {
    try {
      const [devices, dashboards] = await Promise.all([
        this.hass.callWS({ type: "hapanel/devices" }) as Promise<Device[]>,
        this.hass.callWS({ type: "lovelace/dashboards/list" }) as Promise<Dashboard[]>,
      ]);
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
      this._unsub = await this.hass.connection.subscribeEvents((ev: any) => {
        if (ev?.data?.url_path && ev.data.url_path === this._dev()?.dashboard) {
          if (this._reTimer) clearTimeout(this._reTimer);
          this._reTimer = window.setTimeout(() => void this._reload(), 500);
        }
      }, "lovelace_updated");
    } catch (e) {
      this._msg = { kind: "error", text: `Laden fehlgeschlagen: ${errText(e)}` };
    }
  }

  private _dev(): Device | undefined {
    return this._devices.find((d) => d.device_id === this._deviceId);
  }

  private _hasDash(dev?: Device): boolean {
    return !!dev?.dashboard && this._dashboards.some((d) => d.url_path === dev.dashboard);
  }

  private async _selectDevice(id: string): Promise<void> {
    this._deviceId = id;
    try {
      localStorage.setItem("hapanel-editor-device", id);
    } catch {
      /* ohne Speicher */
    }
    this._cfg = undefined;
    this._analysis = undefined;
    this._viewIdx = 0;
    this._preview = undefined;
    this._pvErr = undefined;
    const dev = this._dev();
    this._newTitle = dev ? `Panel ${dev.name.split(" · ")[0]}` : "";
    this._assignPath = "";
    this._frameSrc = this._hasDash(dev) ? `/${dev!.dashboard}/0` : "";
    if (this._hasDash(dev)) await this._reload();
  }

  /** Konfiguration holen, prüfen, Echtbild anstoßen. */
  private async _reload(): Promise<void> {
    const dev = this._dev();
    if (!dev || !this._hasDash(dev)) return;
    try {
      let cfg: Cfg;
      try {
        cfg = await this.hass.callWS({ type: "lovelace/config", url_path: dev.dashboard, force: true });
      } catch (e) {
        if ((e as { code?: string })?.code !== "config_not_found") throw e;
        cfg = { views: [] };
      }
      this._cfg = cfg;
      this._analysis = await this.hass.callWS({ type: "hapanel/analyze", config: cfg, url_path: dev.dashboard });
      this._schedulePreview(100);
    } catch (e) {
      this._msg = { kind: "error", text: `Prüfen fehlgeschlagen: ${errText(e)}` };
    }
  }

  /** Welche Ansicht zeigt HA gerade? Aus der Adresse im eingebetteten Fenster (keine HA-Interna). */
  private _trackView(): void {
    const frame = this.renderRoot?.querySelector("iframe") as HTMLIFrameElement | null;
    const views: Cfg[] = this._cfg?.views ?? [];
    if (!frame || !views.length) return;
    let part = "";
    try {
      part = decodeURIComponent(frame.contentWindow?.location.pathname.split("/")[2] ?? "");
    } catch {
      return;
    }
    if (!part) return;
    let idx = views.findIndex((v) => v.path === part);
    if (idx < 0 && /^\d+$/.test(part)) idx = parseInt(part, 10);
    if (idx >= 0 && idx < views.length && idx !== this._viewIdx) {
      this._viewIdx = idx;
      this._schedulePreview(300);
    }
  }

  // ------------------------------------------------------------ Dashboard anlegen / zuweisen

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
      await this.hass.callWS({
        type: "lovelace/config/save",
        url_path: url,
        config: { views: [{ title: "Start", type: "sections", sections: [{ type: "grid", cards: [] }] }] },
      });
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
      await this._selectDevice(dev.device_id);
    } catch (e) {
      this._msg = { kind: "error", text: `Zuweisen fehlgeschlagen: ${errText(e)}` };
    }
  }

  // ------------------------------------------------------------ Beheben

  private async _fix(f: Finding, mode: "replace" | "remove"): Promise<void> {
    const dev = this._dev();
    if (!dev || !this._cfg || !f.target) return;
    this._busy = true;
    try {
      const res = await this.hass.callWS({
        type: "hapanel/apply",
        config: this._cfg,
        targets: mode === "remove" ? [f.target] : [],
        replace: mode === "replace" && f.replacement ? [{ path: f.target, card: f.replacement }] : [],
      });
      await this.hass.callWS({
        type: "hapanel/backup/save",
        url_path: dev.dashboard,
        config: this._cfg,
        title: this._dashboards.find((d) => d.url_path === dev.dashboard)?.title ?? dev.dashboard,
        reason: mode === "remove" ? "vor Entfernen im Builder" : "vor Ersetzen im Builder",
      });
      await this.hass.callWS({ type: "lovelace/config/save", url_path: dev.dashboard, config: res.config });
      this._msg = { kind: "ok", text: mode === "remove" ? "Entfernt (Sicherung angelegt)." : "Als Kachel ersetzt (Sicherung angelegt)." };
      // HA lädt das eingebettete Dashboard über lovelace_updated selbst neu
    } catch (e) {
      this._msg = { kind: "error", text: `Beheben fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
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
      this._pvErr = "Display nicht verbunden – kein Echtbild.";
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

  // ------------------------------------------------------------ Prüfliste

  /** Einträge mit Befunden; ohne „alle“ nur die aktuelle Ansicht und Dashboard-weite Punkte. */
  private _entries(): Entry[] {
    const out: Entry[] = [];
    const walk = (n: TreeNode): void => {
      const own = n.findings.filter((f) => f.level !== "ok");
      if (own.length) out.push({ node: n, findings: own });
      n.children.forEach(walk);
    };
    if (this._analysis) walk(this._analysis.tree);
    if (this._showAll) return out;
    return out.filter((e) => e.node.path[0] !== "views" || e.node.path[1] === this._viewIdx);
  }

  private _renderList(): TemplateResult {
    if (!this._analysis) return html`<div class="hint">Prüft …</div>`;
    const entries = this._entries();
    return html`<div class="list-head">
        <b>Prüfliste</b>
        <label><input type="checkbox" .checked=${this._showAll} @change=${(e: Event) => (this._showAll = (e.target as HTMLInputElement).checked)} /> alle Ansichten</label>
      </div>
      <div class="hint">Gegen HA Panel ${this._analysis.app_version}. Aktualisiert sich nach jedem Speichern in HA.</div>
      ${entries.length
        ? entries.map(
            (e) => html`<div class="entry">
              <div class="entry-head"><span class="dot ${e.node.level}"></span><b>${e.node.label}</b><span class="lvl">${LEVEL_TEXT[e.node.level]}</span></div>
              ${e.findings.map(
                (f) => html`<div class="finding">
                  <span class="dot ${f.level}"></span>
                  <span class="txt">${f.message}</span>
                  ${f.target && f.replacement
                    ? html`<button class="small primary" ?disabled=${this._busy} @click=${() => this._fix(f, "replace")}>Als Kachel</button>`
                    : nothing}
                  ${f.target && f.level !== "partial"
                    ? html`<button class="small" ?disabled=${this._busy} @click=${() => this._fix(f, "remove")}>Entfernen</button>`
                    : nothing}
                </div>`,
              )}
            </div>`,
          )
        : html`<div class="msg ok">Keine Einschränkungen${this._showAll ? "" : " in dieser Ansicht"}.</div>`}`;
  }

  // ------------------------------------------------------------ Darstellung

  private _renderSetup(dev: Device): TemplateResult {
    return html`<section class="box setup">
      <h3>Dashboard für ${dev.name}</h3>
      <p>
        ${dev.dashboard
          ? html`Das Display ist auf „${dev.dashboard}“ eingestellt, das es in HA nicht als Dashboard gibt.`
          : html`Das Display hat noch kein Dashboard.`}
      </p>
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

  private _frameSize(dev: Device): { w: number; h: number } {
    const den = dev.density || 1.5;
    return { w: Math.round(dev.width / den), h: Math.min(Math.round(dev.height / den) + HA_HEADER, Math.round(window.innerHeight * 0.85)) };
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
                  if (v === "__new") {
                    dev!.dashboard = "";
                    this._devices = [...this._devices];
                    this._frameSrc = "";
                    this._cfg = undefined;
                    return;
                  }
                  if (v && confirm(`Dem Display „${v}“ zuweisen?`)) void this._assign(v);
                }}
              >
                <option value="">Zuweisung ändern …</option>
                <option value="__new">Neues Dashboard anlegen …</option>
                ${this._dashboards.filter((d) => d.url_path !== dash.url_path).map((d) => html`<option value=${d.url_path}>${d.title}</option>`)}
              </select>`
          : nothing}
      </div>
      ${this._msg ? html`<div class="msg ${this._msg.kind}" @click=${() => (this._msg = undefined)}>${this._msg.text}</div>` : nothing}
      ${!dev
        ? html`<div class="hint">Noch kein Display angemeldet. Die App meldet sich beim Start bei HA an.</div>`
        : !this._hasDash(dev)
          ? this._renderSetup(dev)
          : (() => {
              const f = this._frameSize(dev);
              return html`<div class="main ${this.narrow ? "narrow" : ""}">
                <div class="frame-col">
                  <div class="hint">HA-Editor in Displaybreite (${f.w} px). Bearbeiten über ⋮ → „Dashboard bearbeiten“.</div>
                  <iframe src=${this._frameSrc} style="width:${f.w}px;height:${f.h}px" title="HA-Dashboard"></iframe>
                </div>
                <section class="box side">
                  ${this._renderList()}
                  <div class="pv-head">
                    <b>Echtbild</b>
                    <button class="small" ?disabled=${this._pvBusy} @click=${() => this._schedulePreview(0)}>${this._pvBusy ? "rendert …" : "Neu"}</button>
                  </div>
                  ${this._pvErr ? html`<div class="msg error">${this._pvErr}</div>` : nothing}
                  ${this._preview
                    ? html`<img class="${this._pvBusy ? "busy" : ""}" src=${this._preview.url} style="aspect-ratio:${this._preview.w}/${this._preview.h}" alt="Echtbild" />`
                    : nothing}
                </section>
              </div>`;
            })()}
    `;
  }

  static styles = css`
    :host { display: block; }
    .bar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 12px; }
    .dash { opacity: 0.85; }
    .main { display: flex; gap: 16px; align-items: flex-start; }
    .main.narrow { flex-direction: column; }
    .frame-col { flex: none; }
    iframe { display: block; border: 1px solid var(--divider-color, #444); border-radius: 12px; background: var(--primary-background-color, #111); }
    .side { flex: 1; min-width: 280px; max-width: 520px; position: sticky; top: 8px; max-height: calc(100vh - 120px); overflow: auto; }
    .box { background: var(--card-background-color, #1c1c1c); border-radius: 12px; padding: 12px; border: 1px solid var(--divider-color, #333); }
    .setup { max-width: 640px; }
    .list-head, .pv-head { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
    .pv-head { margin-top: 16px; }
    .side img { display: block; width: 100%; height: auto; border-radius: 10px; margin-top: 8px; }
    .side img.busy { opacity: 0.6; }
    .entry { border-top: 1px solid var(--divider-color, #333); padding: 8px 0; }
    .entry-head { display: flex; align-items: center; gap: 6px; font-size: 13px; }
    .entry-head b { flex: 1; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .lvl { opacity: 0.7; font-size: 12px; }
    .finding { display: flex; align-items: baseline; gap: 6px; font-size: 12px; margin: 4px 0 0 4px; }
    .finding .txt { flex: 1; }
    .dot { width: 9px; height: 9px; border-radius: 50%; flex: none; display: inline-block; }
    .dot.ok { background: var(--success-color, #4caf50); }
    .dot.partial { background: var(--warning-color, #ff9800); }
    .dot.superfluous { background: var(--disabled-color, #9e9e9e); }
    .dot.unsupported { background: var(--error-color, #f44336); }
    h3 { margin: 0 0 8px; font-size: 16px; }
    .hint { opacity: 0.7; font-size: 12px; padding: 4px 0; }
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
    button.small { padding: 3px 8px; font-size: 12px; }
  `;
}

if (!customElements.get("hapanel-editor")) customElements.define("hapanel-editor", HaPanelEditor);
