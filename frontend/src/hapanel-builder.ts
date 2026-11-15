import { LitElement, css, html, nothing, type PropertyValues, type TemplateResult } from "lit";
import { DashboardOverlay, type Mark } from "./overlay";
import "./editor";

/*
 * Panel-Builder: prüft ein Dashboard gegen die Fähigkeiten von HA Panel, zeigt es so,
 * wie es aufgebaut ist, und holt ein Echtbild vom Display (dieselbe Darstellung wie dort).
 */

type Level = "ok" | "superfluous" | "partial" | "unsupported";
type PathT = (string | number)[];

interface Finding {
  level: Level;
  message: string;
  target: PathT | null;
  where: string;
  default: boolean;
  /** Ersatzkarte (Kachel) statt Entfernen */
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
  summary: {
    cards: number;
    cards_by_level: Record<Level, number>;
    findings: number;
    removable: number;
    level: Level;
  };
}

interface Dashboard {
  url_path: string;
  title: string;
  mode: string;
}

interface Backup {
  id: string;
  url_path: string;
  title: string;
  created: string;
  reason: string;
}

interface Device {
  device_id: string;
  name: string;
  model: string;
  width: number;
  height: number;
  density: number;
  app_version: string;
  dashboard: string;
  online: boolean;
  last_seen?: string;
}

interface Preview {
  url: string;
  width: number;
  height: number;
  ms: number;
  at: number;
  view: number;
}

interface Hass {
  callWS<T>(msg: Record<string, unknown>): Promise<T>;
  connection: {
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    subscribeEvents(cb: (ev: any) => void, type: string): Promise<() => void>;
  };
}

interface Shot {
  label: string;
  url: string;
  width: number;
  height: number;
}

/** Höhe der HA-Kopfleiste (Ansichts-Tabs), die es in der App nicht gibt. */
const HA_HEADER = 56;

const LEVEL_TEXT: Record<Level, string> = {
  ok: "geht",
  superfluous: "überflüssig",
  partial: "teilweise",
  unsupported: "geht nicht",
};

const errText = (e: unknown): string =>
  (e as { message?: string })?.message ?? (typeof e === "string" ? e : JSON.stringify(e));

/** navigation_path-Ziele auf ein neues Dashboard umschreiben. */
function renameNavigation(obj: unknown, from: string, to: string): unknown {
  if (Array.isArray(obj)) return obj.map((v) => renameNavigation(v, from, to));
  if (obj && typeof obj === "object") {
    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(obj as Record<string, unknown>)) {
      if (k === "navigation_path" && typeof v === "string" && (v === `/${from}` || v.startsWith(`/${from}/`))) {
        out[k] = `/${to}` + v.slice(from.length + 1);
      } else out[k] = renameNavigation(v, from, to);
    }
    return out;
  }
  return obj;
}

// eslint-disable-next-line @typescript-eslint/no-explicit-any
type Cfg = any;

const isPopup = (c: Cfg): boolean => c?.type === "custom:bubble-card" && c?.card_type === "pop-up";

/** Kartengröße wie in HA Panel (Cards.lp): Spalten 1..12, Zeilen 0 = automatisch. */
function cardSize(c: Cfg): { cols: number; rows: number } {
  const t = c?.type;
  const go = c?.grid_options ?? {};
  const colsDef = t === "tile" ? 6 : t === "button" || t === "shortcut" ? 3 : 12;
  const cols = typeof go.columns === "number" ? go.columns : go.columns === "full" ? 12 : colsDef;
  const bottom = c?.features?.length ?? 0;
  const rowsDef = t === "tile" && (bottom === 0 || c?.features_position === "inline") ? 1 : 0;
  const rows = typeof go.rows === "number" ? go.rows : go.rows === "auto" ? 0 : rowsDef;
  return { cols: Math.min(12, Math.max(1, cols)), rows: Math.max(0, rows) };
}

class HaPanelBuilder extends LitElement {
  declare hass: Hass;
  declare narrow: boolean;
  declare private _dashboards: Dashboard[];
  declare private _selected: string;
  declare private _analysis?: Analysis;
  declare private _snapshot: string;
  declare private _choice: Record<string, boolean>;
  declare private _busy: boolean;
  declare private _message?: { kind: "ok" | "error" | "info"; text: string };
  declare private _backups: Backup[];
  declare private _newTitle: string;
  declare private _newPath: string;
  declare private _devices: Device[];
  declare private _device: string;
  declare private _viewIdx: number;
  declare private _sel?: string;
  declare private _preview?: Preview;
  declare private _previewBusy: boolean;
  declare private _previewError?: string;
  declare private _previewStale: boolean;
  declare private _mode: "ha" | "schema";
  declare private _tab: "build" | "check";
  declare private _interactive: boolean;
  declare private _haEdit: boolean;
  declare private _hover?: { where: string; x: number; y: number };
  declare private _layerMsg?: string;
  declare private _gallery: Shot[];
  declare private _galleryBusy: boolean;

  static properties = {
    _mode: { state: true },
    _tab: { state: true },
    _interactive: { state: true },
    _haEdit: { state: true },
    _hover: { state: true },
    _layerMsg: { state: true },
    _gallery: { state: true },
    _galleryBusy: { state: true },
    hass: { attribute: false },
    narrow: { type: Boolean },
    panel: { attribute: false },
    _dashboards: { state: true },
    _selected: { state: true },
    _analysis: { state: true },
    _choice: { state: true },
    _busy: { state: true },
    _message: { state: true },
    _backups: { state: true },
    _newTitle: { state: true },
    _newPath: { state: true },
    _devices: { state: true },
    _device: { state: true },
    _viewIdx: { state: true },
    _sel: { state: true },
    _preview: { state: true },
    _previewBusy: { state: true },
    _previewError: { state: true },
    _previewStale: { state: true },
  };

  private _config: Cfg = null;
  private _loaded = false;
  private _nodes = new Map<string, TreeNode>();
  private _pvTimer?: number;
  private _overlay?: DashboardOverlay;
  private _overlayFor = "";
  private _frameUrl = "";
  private _unsubUpdated?: () => void;
  private _reTimer?: number;

  constructor() {
    super();
    this._dashboards = [];
    this._selected = "";
    this._snapshot = "";
    this._choice = {};
    this._busy = false;
    this._backups = [];
    this._newTitle = "";
    this._newPath = "";
    this._devices = [];
    this._device = "";
    this._viewIdx = 0;
    this._previewBusy = false;
    this._previewStale = false;
    this._mode = "ha";
    this._tab = "build";
    this._interactive = false;
    this._haEdit = false;
    this._gallery = [];
    this._galleryBusy = false;
  }

  protected updated(changed: PropertyValues): void {
    if (this.hass && !this._loaded) {
      this._loaded = true;
      void this._loadDashboards();
      void this._loadDevices();
      void this.hass.connection
        .subscribeEvents((ev) => {
          if (ev?.data?.url_path === this._selected && this._analysis) {
            if (this._reTimer) clearTimeout(this._reTimer);
            this._reTimer = window.setTimeout(() => void this._analyze(true), 600);
          }
        }, "lovelace_updated")
        .then((u) => (this._unsubUpdated = u))
        .catch(() => undefined);
    }
    this._syncOverlay();
    this._overlayHost();
    if (changed.has("_hover")) {
      const tip = this.renderRoot.querySelector(".hover-tip") as HTMLElement | null;
      if (tip) this._placeTip(tip);
    }
    if (changed.has("_analysis") || changed.has("_choice") || changed.has("_sel")) this._pushMarks();
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    if (this._pvTimer) clearTimeout(this._pvTimer);
    this._overlay?.stop();
    this._overlay = undefined;
    this._overlayFor = "";
    this._unsubUpdated?.();
    this._unsubUpdated = undefined;
    this._loaded = false;
  }

  // ------------------------------------------------------------ Befund-Schicht über dem HA-Dashboard

  private _syncOverlay(): void {
    const frame = this.renderRoot.querySelector("iframe.ha") as HTMLIFrameElement | null;
    if (!frame || this._mode !== "ha") {
      if (this._overlay && !frame) {
        this._overlay.stop();
        this._overlay = undefined;
        this._overlayFor = "";
      }
      return;
    }
    if (this._overlay && this._overlayFor === this._selected) return;
    this._overlay?.stop();
    this._overlay = new DashboardOverlay(
      frame,
      (where) => {
        this._sel = where;
      },
      (view) => {
        if (view !== this._viewIdx) {
          this._viewIdx = view;
          this._sel = undefined;
          this._gallery = [];
          this._schedulePreview(0);
        }
      },
      (ok, text) => (this._layerMsg = ok ? undefined : text),
      (edit) => (this._haEdit = edit),
    );
    this._overlayFor = this._selected;
    this._overlay.start();
    this._overlayHost();
    this._pushMarks();
  }

  private _pushMarks(): void {
    if (!this._overlay) return;
    const marks = new Map<string, Mark>();
    for (const [where, n] of this._nodes) {
      if (n.kind !== "card" && n.kind !== "badge") continue;
      let count = 0;
      const walk = (x: TreeNode): void => {
        count += x.findings.filter((f) => f.level !== "ok").length;
        x.children.forEach(walk);
      };
      walk(n);
      marks.set(where, {
        level: n.level,
        removed: this._removed(n),
        replaced: n.findings.some((f) => f.replacement && f.where === n.where && this._choice[f.where]),
        count,
        label: n.label,
      });
    }
    this._overlay.selected = this._sel;
    this._overlay.setMarks(marks);
  }

  /** Größe des HA-Dashboards = Displaygröße in dp (HA rechnet dann dieselben Spalten) plus HA-Kopfleiste,
   *  die die App nicht hat. Passt das nicht in den Platz, wird das Ganze maßstäblich verkleinert. */
  private _frameSize(): { w: number; h: number; s: number } {
    const d = this._dev();
    const den = d && d.density ? d.density : 1.5;
    const w = d ? Math.round(d.width / den) : 480;
    const h = (d ? Math.round(d.height / den) : 960) + HA_HEADER;
    const s = Math.min(1, (window.innerHeight * 0.8) / h);
    return { w, h, s: Math.round(s * 1000) / 1000 };
  }

  // Schutzschicht im Prüfmodus: fängt alle Eingaben über dem Dashboard ab, HA bekommt nichts davon.
  private _drag?: { x: number; y: number; moved: boolean };

  private _framePoint(e: MouseEvent, s: number): { x: number; y: number } {
    const r = (e.currentTarget as HTMLElement).parentElement!.getBoundingClientRect();
    return { x: (e.clientX - r.left) / s, y: (e.clientY - r.top) / s };
  }

  private _shieldDown(e: PointerEvent): void {
    (e.currentTarget as HTMLElement).setPointerCapture(e.pointerId);
    this._drag = { x: e.clientX, y: e.clientY, moved: false };
  }

  private _overlayHost(): void {
    const o = this._overlay;
    if (!o) return;
    const host = this.renderRoot.querySelector(".marks") as HTMLElement | null;
    const s = this._frameSize().s;
    if (host && (o.host !== host || o.scale !== s)) {
      o.host = host;
      o.scale = s;
      o.draw();
    }
  }

  private _setHover(h?: { where: string; x: number; y: number }): void {
    if (!h) {
      if (this._hover) this._hover = undefined;
      return;
    }
    if (this._hover?.where !== h.where) {
      this._hover = h;
      return;
    }
    // gleiche Karte: nur die Position nachführen, ohne neu zu rendern
    this._hover.x = h.x;
    this._hover.y = h.y;
    const tip = this.renderRoot.querySelector(".hover-tip") as HTMLElement | null;
    if (tip) this._placeTip(tip);
  }

  private _placeTip(tip: HTMLElement): void {
    const h = this._hover;
    if (!h) return;
    const w = tip.offsetWidth || 300;
    const left = h.x + 16 + w > window.innerWidth ? h.x - 16 - w : h.x + 16;
    tip.style.left = `${Math.max(4, left)}px`;
    tip.style.top = `${Math.min(h.y + 16, window.innerHeight - (tip.offsetHeight || 80) - 4)}px`;
  }

  private _renderHover() {
    const h = this._hover;
    const n = h ? this._nodes.get(h.where) : undefined;
    if (!h || !n) return nothing;
    const own = n.findings.filter((f) => f.level !== "ok");
    const kids: Finding[] = [];
    const walk = (x: TreeNode): void => {
      x.children.forEach((c) => {
        kids.push(...c.findings.filter((f) => f.level !== "ok"));
        walk(c);
      });
    };
    walk(n);
    const all = [...own, ...kids];
    const replaced = n.findings.some((f) => f.replacement && f.where === n.where && this._choice[f.where]);
    const removed = this._removed(n);
    return html`<div class="hover-tip">
      <div class="tip-head"><span class="tag ${n.level}">${LEVEL_TEXT[n.level]}</span> <b>${n.label}</b></div>
      ${replaced ? html`<div class="tip-note">wird auf dem Display als Kachel dargestellt</div>` : nothing}
      ${removed ? html`<div class="tip-note">wird entfernt</div>` : nothing}
      ${all.length
        ? html`<ul>
            ${all.slice(0, 8).map((f) => html`<li><span class="dot ${f.level}"></span>${f.message}</li>`)}
            ${all.length > 8 ? html`<li>… ${all.length - 8} weitere – antippen für Details</li>` : nothing}
          </ul>`
        : html`<div class="tip-note">Keine Einschränkungen.</div>`}
    </div>`;
  }

  private _shieldMove(e: PointerEvent, s: number): void {
    const d = this._drag;
    if (!d) {
      const p = this._framePoint(e, s);
      const where = this._overlay?.hit(p.x, p.y);
      this._setHover(where ? { where, x: e.clientX, y: e.clientY } : undefined);
      return;
    }
    const dx = d.x - e.clientX, dy = d.y - e.clientY;
    if (!d.moved && Math.hypot(dx, dy) < 6) return;
    d.moved = true;
    this._setHover(undefined);
    d.x = e.clientX;
    d.y = e.clientY;
    const p = this._framePoint(e, s);
    this._overlay?.scroll(p.x, p.y, dx / s, dy / s);
  }

  private _shieldUp(e: PointerEvent, s: number): void {
    const d = this._drag;
    this._drag = undefined;
    if (!d || d.moved) return;
    const p = this._framePoint(e, s);
    const where = this._overlay?.hit(p.x, p.y);
    if (where) this._sel = where;
  }

  private _shieldWheel(e: WheelEvent, s: number): void {
    e.preventDefault();
    const p = this._framePoint(e, s);
    this._overlay?.scroll(p.x, p.y, e.deltaX, e.deltaY);
  }

  private _frameSrc(): string {
    const vc = this._get(["views", this._viewIdx]) ?? {};
    return `/${this._selected}/${vc.path ?? this._viewIdx}`;
  }

  // ------------------------------------------------------------ Daten

  private async _loadDashboards(): Promise<void> {
    try {
      const list = await this.hass.callWS<Dashboard[]>({ type: "lovelace/dashboards/list" });
      this._dashboards = list.filter((d) => d.mode === "storage").sort((a, b) => a.title.localeCompare(b.title));
      const remembered = this._remember();
      if (remembered && this._dashboards.some((d) => d.url_path === remembered)) this._selected = remembered;
    } catch (e) {
      this._message = { kind: "error", text: `Dashboards konnten nicht geladen werden: ${errText(e)}` };
    }
  }

  private _remember(value?: string): string | null {
    try {
      if (value !== undefined) localStorage.setItem("hapanel-builder.dashboard", value);
      return localStorage.getItem("hapanel-builder.dashboard");
    } catch {
      return null;
    }
  }

  private async _fetchConfig(): Promise<unknown> {
    return this.hass.callWS({ type: "lovelace/config", url_path: this._selected, force: true });
  }

  private async _analyze(keep = false): Promise<void> {
    if (!this._selected) return;
    const old = keep ? this._choice : undefined;
    this._busy = true;
    this._message = undefined;
    try {
      this._remember(this._selected);
      this._config = await this._fetchConfig();
      this._snapshot = JSON.stringify(this._config);
      this._analysis = await this.hass.callWS<Analysis>({
        type: "hapanel/analyze",
        url_path: this._selected,
        config: this._config,
      });
      const choice: Record<string, boolean> = {};
      this._walkFindings(this._analysis.tree, (f) => {
        if (f.target) choice[f.where] = old && f.where in old ? old[f.where] : f.default;
      });
      this._choice = choice;
      this._nodes = new Map();
      this._index(this._analysis.tree);
      const nViews = this._views().length;
      if (this._viewIdx >= nViews) this._viewIdx = 0;
      if (!keep || (this._sel && !this._nodes.has(this._sel))) this._sel = undefined;
      if (!keep) {
        this._frameUrl = this._frameSrc();
        this._gallery = [];
      }
      await this._loadBackups();
      await this._loadDevices();
      this._schedulePreview(0);
    } catch (e) {
      this._analysis = undefined;
      this._message = { kind: "error", text: `Prüfung fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }

  private async _loadBackups(): Promise<void> {
    try {
      this._backups = await this.hass.callWS<Backup[]>({ type: "hapanel/backup/list", url_path: this._selected });
    } catch {
      this._backups = [];
    }
  }

  private _walkFindings(node: TreeNode, f: (x: Finding) => void): void {
    node.findings.forEach(f);
    node.children.forEach((c) => this._walkFindings(c, f));
  }

  private _targets(): PathT[] {
    const out: PathT[] = [];
    if (!this._analysis) return out;
    this._walkFindings(this._analysis.tree, (f) => {
      if (f.target && !f.replacement && this._choice[f.where]) out.push(f.target);
    });
    return out;
  }

  /** Markierte Ersatzregeln: Karte wird als Kachel dargestellt statt entfernt. */
  private _replacements(): { path: PathT; card: Record<string, unknown> }[] {
    const out: { path: PathT; card: Record<string, unknown> }[] = [];
    if (!this._analysis) return out;
    this._walkFindings(this._analysis.tree, (f) => {
      if (f.target && f.replacement && this._choice[f.where]) out.push({ path: f.target, card: f.replacement });
    });
    return out;
  }

  private _changeCount(): number {
    return this._targets().length + this._replacements().length;
  }

  private async _cleaned(): Promise<unknown> {
    const res = await this.hass.callWS<{ config: unknown }>({
      type: "hapanel/apply",
      config: this._config,
      targets: this._targets(),
      replace: this._replacements(),
    });
    return res.config;
  }

  private async _applyInPlace(): Promise<void> {
    const n = this._changeCount();
    if (!n) return;
    const title = this._dashboards.find((d) => d.url_path === this._selected)?.title ?? this._selected;
    if (!confirm(`${n} Änderung(en) in „${title}“ speichern?\nVorher wird eine Sicherung angelegt.`)) return;
    this._busy = true;
    try {
      const fresh = await this._fetchConfig();
      if (JSON.stringify(fresh) !== this._snapshot) {
        this._message = { kind: "error", text: "Das Dashboard wurde seit der Prüfung geändert. Bitte neu prüfen." };
        return;
      }
      await this.hass.callWS({
        type: "hapanel/backup/save",
        url_path: this._selected,
        title,
        reason: "Vor Bereinigung",
        config: fresh,
      });
      const cleaned = await this._cleaned();
      await this.hass.callWS({ type: "lovelace/config/save", url_path: this._selected, config: cleaned });
      await this._analyze();
      this._message = { kind: "ok", text: `${n} Änderung(en) gespeichert. Sicherung angelegt.` };
    } catch (e) {
      this._message = { kind: "error", text: `Speichern fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }

  private async _saveAsNew(): Promise<void> {
    const path = this._newPath.trim();
    const title = this._newTitle.trim() || path;
    if (!/^[a-z0-9_]+-[a-z0-9_-]+$/.test(path)) {
      this._message = { kind: "error", text: "URL-Pfad: nur Kleinbuchstaben, Ziffern, _ und -, mit mindestens einem Bindestrich." };
      return;
    }
    if (this._dashboards.some((d) => d.url_path === path)) {
      this._message = { kind: "error", text: `Dashboard „${path}“ existiert bereits.` };
      return;
    }
    this._busy = true;
    try {
      const cleaned = renameNavigation(await this._cleaned(), this._selected, path);
      await this.hass.callWS({
        type: "lovelace/dashboards/create",
        url_path: path,
        title,
        icon: "mdi:tablet-dashboard",
        show_in_sidebar: false,
        require_admin: false,
        mode: "storage",
      });
      await this.hass.callWS({ type: "lovelace/config/save", url_path: path, config: cleaned });
      await this._loadDashboards();
      this._message = { kind: "ok", text: `Dashboard „${title}“ (${path}) angelegt.` };
      this._newPath = "";
      this._newTitle = "";
    } catch (e) {
      this._message = { kind: "error", text: `Anlegen fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }

  private async _restore(b: Backup): Promise<void> {
    if (!confirm(`Sicherung vom ${this._date(b.created)} wiederherstellen?\nDer aktuelle Stand wird vorher ebenfalls gesichert.`)) return;
    this._busy = true;
    try {
      const current = await this._fetchConfig();
      const { config } = await this.hass.callWS<{ config: unknown }>({ type: "hapanel/backup/get", backup_id: b.id });
      await this.hass.callWS({
        type: "hapanel/backup/save",
        url_path: this._selected,
        title: b.title,
        reason: "Vor Wiederherstellung",
        config: current,
      });
      await this.hass.callWS({ type: "lovelace/config/save", url_path: this._selected, config });
      await this._analyze();
      this._message = { kind: "ok", text: "Sicherung wiederhergestellt." };
    } catch (e) {
      this._message = { kind: "error", text: `Wiederherstellen fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }


  // ------------------------------------------------------------ Struktur

  private _index(n: TreeNode): void {
    this._nodes.set(n.where, n);
    n.children.forEach((c) => this._index(c));
  }

  private _get(path: PathT): Cfg {
    let o: Cfg = this._config;
    for (const k of path) {
      if (o == null) return undefined;
      o = o[k as never];
    }
    return o;
  }

  private _views(): TreeNode[] {
    return this._analysis?.tree.children.filter((c) => c.kind === "view") ?? [];
  }

  /** Karte/Badge wird beim Anwenden entfernt? */
  private _removed(n: TreeNode): boolean {
    return n.findings.some((f) => f.target && !f.replacement && f.where === n.where && this._choice[f.where]);
  }

  private _setChoice(where: string, value: boolean): void {
    this._choice = { ...this._choice, [where]: value };
    this._schedulePreview(1500);
  }

  private _setAll(level: Level | "all", value: boolean): void {
    if (!this._analysis) return;
    const choice = { ...this._choice };
    this._walkFindings(this._analysis.tree, (f) => {
      if (f.target && (level === "all" || f.level === level)) choice[f.where] = value;
    });
    this._choice = choice;
    this._schedulePreview(1500);
  }

  // ------------------------------------------------------------ Echtbild

  private async _loadDevices(): Promise<void> {
    try {
      this._devices = await this.hass.callWS<Device[]>({ type: "hapanel/devices" });
    } catch {
      this._devices = [];
      return;
    }
    if (this._devices.some((d) => d.device_id === this._device)) return;
    let remembered: string | null = null;
    try {
      remembered = localStorage.getItem("hapanel-builder.device");
    } catch {
      /* ohne Speicher */
    }
    const pick =
      this._devices.find((d) => d.device_id === remembered) ??
      this._devices.find((d) => d.online && d.dashboard === this._selected) ??
      this._devices.find((d) => d.online) ??
      this._devices[0];
    this._device = pick?.device_id ?? "";
  }

  private _dev(): Device | undefined {
    return this._devices.find((d) => d.device_id === this._device);
  }

  private _schedulePreview(ms: number): void {
    if (this._pvTimer) clearTimeout(this._pvTimer);
    if (!this._analysis || !this._device) return;
    this._previewStale = true;
    this._pvTimer = window.setTimeout(() => void this._loadPreview(), ms);
  }

  private async _loadPreview(): Promise<void> {
    if (!this._analysis || !this._device) return;
    if (this._previewBusy) {
      this._schedulePreview(800);
      return;
    }
    this._previewBusy = true;
    this._previewError = undefined;
    const view = this._viewIdx;
    try {
      await this._loadDevices();
      const dev = this._dev();
      if (!dev?.online) throw new Error("Das Display ist gerade nicht mit HA verbunden.");
      const draft = await this._cleaned();
      const res = await this.hass.callWS<{ image: string; width: number; height: number; duration_ms?: number }>({
        type: "hapanel/preview",
        device_id: this._device,
        config: draft,
        view,
        scale: 0.5,
        quality: 80,
        full: true,
      });
      this._preview = {
        url: `data:image/jpeg;base64,${res.image}`,
        width: res.width,
        height: res.height,
        ms: res.duration_ms ?? 0,
        at: Date.now(),
        view,
      };
      this._previewStale = view !== this._viewIdx;
    } catch (e) {
      this._previewError = errText(e);
    } finally {
      this._previewBusy = false;
    }
  }

  // ------------------------------------------------------------ Darstellung

  /** Weitere Echtbilder: Pop-ups der Ansicht bzw. alle Ansichten (jeweils volle Höhe). */
  private async _loadGallery(all: boolean): Promise<void> {
    if (!this._analysis || !this._device || this._galleryBusy) return;
    this._galleryBusy = true;
    this._gallery = [];
    this._previewError = undefined;
    try {
      const draft = await this._cleaned();
      const jobs: { label: string; view: number; popup?: string }[] = [];
      const views = this._views().filter((x) => all || x.path[1] === this._viewIdx);
      for (const v of views) {
        const idx = v.path[1] as number;
        const vc = this._get(v.path) ?? {};
        const name = vc.title ?? vc.path ?? `Ansicht ${idx + 1}`;
        if (all) jobs.push({ label: name, view: idx });
        for (const pn of this._popups(v)) {
          const c = this._get(pn.path);
          if (c?.hash) jobs.push({ label: `${name} · Pop-up ${c.hash}`, view: idx, popup: String(c.hash) });
        }
      }
      if (!jobs.length) this._previewError = "Diese Ansicht hat keine Pop-ups.";
      for (const j of jobs) {
        try {
          const res = await this.hass.callWS<{ image: string; width: number; height: number }>({
            type: "hapanel/preview",
            device_id: this._device,
            config: draft,
            view: j.view,
            scale: 0.5,
            quality: 80,
            full: true,
            popup: j.popup ?? "",
          });
          this._gallery = [...this._gallery, { label: j.label, url: `data:image/jpeg;base64,${res.image}`, width: res.width, height: res.height }];
        } catch (e) {
          this._gallery = [...this._gallery, { label: `${j.label} – ${errText(e)}`, url: "", width: 1, height: 1 }];
        }
      }
    } catch (e) {
      this._previewError = errText(e);
    } finally {
      this._galleryBusy = false;
    }
  }

  private _date(iso: string): string {
    try {
      return new Date(iso).toLocaleString("de-DE", { dateStyle: "short", timeStyle: "short" });
    } catch {
      return iso;
    }
  }

  private _toggleMenu(): void {
    this.dispatchEvent(new Event("hass-toggle-menu", { bubbles: true, composed: true }));
  }

  private _finding(f: Finding, prefix?: string): TemplateResult {
    const box = f.target
      ? html`<input
          type="checkbox"
          .checked=${!!this._choice[f.where]}
          @change=${(e: Event) => this._setChoice(f.where, (e.target as HTMLInputElement).checked)}
          title=${f.replacement ? "Beim Anwenden als Kachel darstellen" : "Beim Anwenden entfernen"}
        />`
      : html`<span class="nobox"></span>`;
    return html`<li class="finding">
      <label>${box}<span class="dot ${f.level}"></span
        ><span>${prefix ? html`<b>${prefix}:</b> ` : nothing}${f.message}</span></label
      >
    </li>`;
  }

  /** Befunde eines Knotens und seiner Kinder (mit Bezeichnung der Kinder). */
  private _findingsDeep(n: TreeNode, top = true): TemplateResult[] {
    const own = n.findings.map((f) => this._finding(f, top ? undefined : n.label));
    return [...own, ...n.children.flatMap((c) => this._findingsDeep(c, false))];
  }

  private _select(n: TreeNode, e?: Event): void {
    e?.stopPropagation();
    this._sel = this._sel === n.where ? undefined : n.where;
  }

  private _cls(n: TreeNode): string {
    return [
      "lvl-" + n.level,
      this._removed(n) ? "removed" : "",
      this._sel === n.where ? "selected" : "",
    ].join(" ");
  }

  private _cardBox(n: TreeNode, nested = false): TemplateResult | typeof nothing {
    const c = this._get(n.path);
    if (isPopup(c)) return nothing;
    const { cols, rows } = cardSize(c);
    const style = nested ? "" : `grid-column: span ${cols};${rows ? `grid-row: span ${rows};` : ""}`;
    const cond = Array.isArray(c?.visibility) && c.visibility.length > 0;
    const kids = n.children.filter((k) => k.kind === "card");
    const t = c?.type;
    const inner =
      kids.length === 0
        ? nothing
        : t === "horizontal-stack"
          ? html`<div class="stack h">${kids.map((k) => this._cardBox(k, true))}</div>`
          : t === "grid"
            ? html`<div class="stack g" style="grid-template-columns:repeat(${c?.columns ?? 3},1fr)">
                ${kids.map((k) => this._cardBox(k, true))}
              </div>`
            : html`<div class="stack v">${kids.map((k) => this._cardBox(k, true))}</div>`;
    const count = n.findings.filter((f) => f.level !== "ok").length;
    return html`<div class="card ${this._cls(n)}" style=${style} @click=${(e: Event) => this._select(n, e)}>
      <div class="ctitle">
        <span class="dot ${n.level}"></span>
        <span class="clabel">${n.label}</span>
        ${cond ? html`<span class="badge" title="Sichtbarkeitsbedingung">bedingt</span>` : nothing}
        ${count ? html`<span class="badge">${count}</span>` : nothing}
      </div>
      ${inner}
    </div>`;
  }

  /** Pop-ups einer Ansicht einsammeln (sie nehmen auf dem Display keinen Platz ein). */
  private _popups(n: TreeNode, out: TreeNode[] = []): TreeNode[] {
    for (const c of n.children) {
      if (c.kind === "card" && isPopup(this._get(c.path))) out.push(c);
      else this._popups(c, out);
    }
    return out;
  }

  private _renderView(v: TreeNode): TemplateResult {
    const vc = this._get(v.path) ?? {};
    const header = v.children.find((c) => c.kind === "header");
    const badges = v.children.find((c) => c.kind === "badges");
    const footer = v.children.find((c) => c.kind === "footer");
    const sections = v.children.filter((c) => c.kind === "section");
    const badgesTop = vc?.header?.badges_position === "top";
    // Abschnitte wie HA (und HA Panel) aus der Breite des gewählten Displays
    const dev = this._dev();
    const wDp = dev ? Math.round(dev.width / (dev.density || 1)) : 480;
    const gap = wDp <= 600 ? 8 : 32;
    const spans = (vc.sections ?? []).map((s: Cfg) => Math.max(1, s?.column_span ?? 1));
    const spanSum = spans.reduce((a: number, b: number) => a + b, 0);
    const fit = Math.min(Math.max(1, Math.floor((wDp + gap) / (320 + gap))), Math.max(1, vc.max_columns ?? 4));
    const colCount = spanSum > 0 ? Math.min(fit, spanSum) : 1;
    const badgeRow = badges
      ? html`<div class="badges">
          ${badges.children.map(
            (b) => html`<span class="pill ${this._cls(b)}" @click=${(e: Event) => this._select(b, e)}
              ><span class="dot ${b.level}"></span>${b.label.replace(/^Badge /, "")}</span
            >`,
          )}
        </div>`
      : nothing;
    const headerCard = header?.children.find((c) => c.kind === "card");
    const popups = this._popups(v);
    return html`
      <div class="viewhint">
        Raster für ${dev ? dev.name : "480 dp Breite"} · ${wDp} dp · ${colCount} Spalte${colCount > 1 ? "n" : ""}
      </div>
      ${badgesTop ? badgeRow : nothing}
      ${headerCard ? html`<div class="headercard">${this._cardBox(headerCard, true)}</div>` : nothing}
      ${badgesTop ? nothing : badgeRow}
      <div class="sections" style="grid-template-columns:repeat(${colCount},minmax(0,1fr))">
        ${sections.map((s) => {
          const sc = this._get(s.path) ?? {};
          const span = Math.min(colCount, Math.max(1, sc.column_span ?? 1));
          const own = s.findings.filter((f) => f.level !== "ok").length;
          return html`<div class="section ${this._sel === s.where ? "selected" : ""}" style="grid-column: span ${span}">
            ${own || (sc.visibility?.length ?? 0)
              ? html`<div class="shead" @click=${(e: Event) => this._select(s, e)}>
                  <span class="dot ${s.findings.length ? s.level : "ok"}"></span>${s.label}
                  ${sc.visibility?.length ? html`<span class="badge">bedingt</span>` : nothing}
                </div>`
              : nothing}
            <div class="grid">${s.children.map((c) => this._cardBox(c))}</div>
          </div>`;
        })}
      </div>
      ${footer
        ? html`<div class="footer">
            <div class="flabel">Fußzeile</div>
            ${footer.children.filter((c) => c.kind === "card").map((c) => this._cardBox(c, true))}
          </div>`
        : nothing}
      ${popups.length
        ? html`<div class="popups">
            <div class="flabel">Pop-ups (erscheinen auf Tipp)</div>
            ${popups.map(
              (p) => html`<div class="section popup ${this._cls(p)}">
                <div class="shead" @click=${(e: Event) => this._select(p, e)}>
                  <span class="dot ${p.level}"></span>${p.label}
                </div>
                <div class="grid">${p.children.map((c) => this._cardBox(c))}</div>
              </div>`,
            )}
          </div>`
        : nothing}
    `;
  }

  private _renderGeneral(v: TreeNode): TemplateResult | typeof nothing {
    const root = this._analysis!.tree;
    const items: TemplateResult[] = [
      ...root.findings.map((f) => this._finding(f, "Dashboard")),
      ...v.findings.map((f) => this._finding(f, "Ansicht")),
      ...v.children
        .filter((c) => c.kind === "header" || c.kind === "footer" || c.kind === "badges")
        .flatMap((c) => c.findings.map((f) => this._finding(f, c.label))),
    ];
    if (!items.length) return nothing;
    return html`<div class="general"><div class="flabel">Dashboard und Ansicht</div><ul>${items}</ul></div>`;
  }

  private _renderDetail(): TemplateResult | typeof nothing {
    const n = this._sel ? this._nodes.get(this._sel) : undefined;
    if (!n) return html`<p class="hint">Karte, Badge oder Abschnitt antippen, um Details zu sehen.</p>`;
    const items = this._findingsDeep(n);
    return html`<div class="detail">
      <div class="dhead">
        <span class="tag ${n.level}">${LEVEL_TEXT[n.level]}</span>
        <b>${n.label}</b>
        <code>${n.where}</code>
        <button class="icon small" @click=${() => (this._sel = undefined)} title="Schließen">✕</button>
      </div>
      ${items.length ? html`<ul>${items}</ul>` : html`<p class="hint">Keine Hinweise – wird so dargestellt.</p>`}
    </div>`;
  }

  private _renderPreview(): TemplateResult {
    const dev = this._dev();
    const p = this._preview;
    const ageS = p ? Math.round((Date.now() - p.at) / 1000) : 0;
    return html`<section class="card-box preview">
      <h2>Echtbild</h2>
      <div class="row">
        <select
          .value=${this._device}
          @change=${(e: Event) => {
            this._device = (e.target as HTMLSelectElement).value;
            try {
              localStorage.setItem("hapanel-builder.device", this._device);
            } catch {
              /* ohne Speicher */
            }
            this._preview = undefined;
            this._schedulePreview(0);
          }}
        >
          ${this._devices.length
            ? this._devices.map(
                (d) => html`<option value=${d.device_id} ?selected=${d.device_id === this._device}>
                  ${d.online ? "●" : "○"} ${d.name}
                </option>`,
              )
            : html`<option value="">– kein Display angemeldet –</option>`}
        </select>
        <button ?disabled=${!dev || this._previewBusy || !this._analysis} @click=${() => this._schedulePreview(0)}>
          Neu laden
        </button>
      </div>
      ${dev
        ? html`<p class="hint">
            ${dev.model} · ${dev.width}×${dev.height} px · Dichte ${dev.density} · App ${dev.app_version}
            ${dev.online ? "" : " · nicht verbunden"}
          </p>`
        : html`<p class="hint">Displays erscheinen hier, sobald HA Panel ab Version 0.8 mit HA verbunden ist.</p>`}
      ${this._previewError ? html`<div class="msg error">${this._previewError}</div>` : nothing}
      <div class="shot ${this._previewBusy || this._previewStale ? "stale" : ""}">
        ${p
          ? html`<img src=${p.url} alt="Echtbild vom Display" style="aspect-ratio:${p.width}/${p.height}" />`
          : html`<div class="empty">${this._previewBusy ? "Display rendert …" : "Noch kein Bild"}</div>`}
        ${this._previewBusy ? html`<div class="spinner">Display rendert …</div>` : nothing}
      </div>
      ${p
        ? html`<p class="hint">
            Entwurf, Ansicht ${p.view + 1}, volle Höhe · gerendert in ${(p.ms / 1000).toFixed(1)} s · vor ${ageS} s
            ${this._previewStale && !this._previewBusy ? " · wird aktualisiert" : ""}
          </p>`
        : nothing}
      <div class="row wrap">
        <button ?disabled=${!dev || this._galleryBusy || !this._analysis} @click=${() => this._loadGallery(false)}>
          Pop-ups dieser Ansicht
        </button>
        <button ?disabled=${!dev || this._galleryBusy || !this._analysis} @click=${() => this._loadGallery(true)}>
          Alle Ansichten
        </button>
        ${this._galleryBusy ? html`<span class="hint">Display rendert ${this._gallery.length + 1}. Bild …</span>` : nothing}
      </div>
      ${this._gallery.map(
        (g) => html`<div class="gallery-item">
          <p class="hint"><b>${g.label}</b></p>
          ${g.url ? html`<img src=${g.url} alt=${g.label} style="aspect-ratio:${g.width}/${g.height}" />` : nothing}
        </div>`,
      )}
    </section>`;
  }

  private _head(): TemplateResult {
    const a = this._analysis;
    return html`<div class="toolbar">
      ${this.narrow ? html`<button class="icon" @click=${this._toggleMenu} title="Menü">☰</button>` : nothing}
      <h1>Panel-Builder</h1>
      <span class="tabs-top">
        <button class="small ${this._tab === "build" ? "primary" : ""}" @click=${() => (this._tab = "build")}>Bauen</button>
        <button class="small ${this._tab === "check" ? "primary" : ""}" @click=${() => (this._tab = "check")}>Prüfen</button>
      </span>
      ${a && this._tab === "check" ? html`<span class="ver">geprüft gegen HA Panel ${a.app_version}</span>` : nothing}
    </div>`;
  }

  protected render(): TemplateResult {
    if (this._tab === "build")
      return html`${this._head()}
        <div class="content"><hapanel-editor .hass=${this.hass} .narrow=${this.narrow}></hapanel-editor></div>`;
    const a = this._analysis;
    const views = this._views();
    const v = views.find((x) => x.path[1] === this._viewIdx) ?? views[0];
    const selectedCount = this._changeCount();
    return html`
      ${this._head()}
      <div class="content">
        <section class="card-box">
          <div class="row">
            <select
              .value=${this._selected}
              @change=${(e: Event) => {
                this._selected = (e.target as HTMLSelectElement).value;
                this._analysis = undefined;
                this._preview = undefined;
              }}
            >
              <option value="" ?selected=${!this._selected}>– Dashboard auswählen –</option>
              ${this._dashboards.map(
                (d) => html`<option value=${d.url_path} ?selected=${d.url_path === this._selected}>
                  ${d.title} (${d.url_path})
                </option>`,
              )}
            </select>
            <button class="primary" ?disabled=${!this._selected || this._busy} @click=${() => this._analyze()}>
              ${a ? "Neu prüfen" : "Prüfen"}
            </button>
          </div>
          ${a
            ? html`<div class="chips">
                <span class="chip">${a.summary.cards} Karten</span>
                ${(["ok", "partial", "superfluous", "unsupported"] as Level[]).map(
                  (l) => html`<span class="chip"><span class="dot ${l}"></span>${a.summary.cards_by_level[l]} ${LEVEL_TEXT[l]}</span>`,
                )}
                <span class="chip">${selectedCount} Änderung(en) markiert</span>
                <button class="small" @click=${() => this._setAll("superfluous", true)}>Überflüssiges markieren</button>
                <button class="small" @click=${() => this._setAll("all", false)}>Keine</button>
              </div>`
            : html`<p class="hint">
                Zeigt das Dashboard so, wie es aufgebaut ist, markiert was HA Panel nicht darstellen kann, und holt
                ein Echtbild vom Display.
              </p>`}
        </section>

        ${this._message ? html`<div class="msg ${this._message.kind}">${this._message.text}</div>` : nothing}

        ${a && v
          ? html`<div class="main">
              <div class="left">
                <section class="card-box">
                  <div class="row">
                    <button class="small ${this._mode === "ha" ? "primary" : ""}" @click=${() => (this._mode = "ha")}>HA-Dashboard</button>
                    <button class="small ${this._mode === "schema" ? "primary" : ""}" @click=${() => (this._mode = "schema")}>Schema</button>
                    ${this._mode === "ha"
                      ? html`<button
                            class="small ${this._interactive ? "primary" : ""}"
                            title="Aus: Antippen wählt die Karte aus und löst nichts aus. Im HA-Bearbeitungsmodus wirkt das Antippen immer wie gewohnt."
                            @click=${() => {
                              this._interactive = !this._interactive;
                            }}
                          >
                            Bedienen: ${this._interactive ? "an" : "aus"}
                          </button>
                          <span class="hint">Prüfen: Antippen wählt aus, nichts wird ausgelöst. Ansichten wechseln und Bearbeiten über die HA-Kopfleiste; im Bearbeitungsmodus reagiert das Dashboard normal.</span>`
                      : nothing}
                  </div>
                  ${this._mode === "ha"
                    ? html`${this._layerMsg ? html`<div class="msg info">${this._layerMsg}</div>` : nothing}
                        ${(() => {
                          const f = this._frameSize();
                          return html`<div class="frame-wrap" style="width:${f.w * f.s}px;height:${f.h * f.s}px">
                            <iframe
                              class="ha"
                              src=${this._frameUrl || this._frameSrc()}
                              style="width:${f.w}px;height:${f.h}px;transform:scale(${f.s})"
                              title="HA-Dashboard"
                            ></iframe>
                            <div class="marks" style="clip-path:inset(${HA_HEADER * f.s}px 0 0 0)"></div>
                            ${this._interactive || this._haEdit
                              ? nothing
                              : html`<div
                                  class="shield"
                                  style="top:${HA_HEADER * f.s}px"
                                  @pointerdown=${(e: PointerEvent) => this._shieldDown(e)}
                                  @pointermove=${(e: PointerEvent) => this._shieldMove(e, f.s)}
                                  @pointerup=${(e: PointerEvent) => this._shieldUp(e, f.s)}
                                  @wheel=${(e: WheelEvent) => this._shieldWheel(e, f.s)}
                                  @pointerleave=${() => this._setHover(undefined)}
                                ></div>`}
                            ${this._renderHover()}
                          </div>`;
                        })()}`
                    : html`<div class="tabs">
                    ${views.map((x) => {
                      const vc = this._get(x.path) ?? {};
                      return html`<button
                        class="tab ${x === v ? "active" : ""}"
                        @click=${() => {
                          this._viewIdx = x.path[1] as number;
                          this._sel = undefined;
                          this._schedulePreview(0);
                        }}
                      >
                        <span class="dot ${x.level}"></span>${vc.title ?? vc.path ?? `Ansicht ${(x.path[1] as number) + 1}`}${vc.subview
                          ? html`<span class="sub">Unteransicht</span>`
                          : nothing}
                      </button>`;
                    })}
                  </div>
                  <div class="dash">${this._renderView(v)}</div>`}
                  <div class="legend">
                    ${(["ok", "partial", "superfluous", "unsupported"] as Level[]).map(
                      (l) => html`<span><span class="dot ${l}"></span>${LEVEL_TEXT[l]}</span>`,
                    )}
                    <span><span class="removed-sample"></span>wird entfernt</span>
                    <span><span class="replaced-sample"></span>wird als Kachel dargestellt</span>
                  </div>
                </section>
                <section class="card-box">${this._renderDetail()} ${this._renderGeneral(v)}</section>
              </div>
              <div class="right">${this._renderPreview()}</div>
            </div>

            <section class="card-box">
              <h2>Anwenden</h2>
              <p class="hint">${selectedCount} Änderung(en) ausgewählt. Vor dem Speichern wird eine Sicherung angelegt.</p>
              <div class="row wrap">
                <button class="primary" ?disabled=${!selectedCount || this._busy} @click=${this._applyInPlace}>
                  In diesem Dashboard speichern
                </button>
                <input
                  placeholder="Titel"
                  .value=${this._newTitle}
                  @input=${(e: Event) => (this._newTitle = (e.target as HTMLInputElement).value)}
                />
                <input
                  placeholder="url-pfad (z. B. panel-kueche)"
                  .value=${this._newPath}
                  @input=${(e: Event) => (this._newPath = (e.target as HTMLInputElement).value)}
                />
                <button ?disabled=${!this._newPath || this._busy} @click=${this._saveAsNew}>Als neues Dashboard</button>
              </div>
            </section>

            <section class="card-box">
              <h2>Sicherungen</h2>
              ${this._backups.length
                ? html`<ul class="backups">
                    ${this._backups.map(
                      (b) => html`<li>
                        <span>${this._date(b.created)} · ${b.reason}</span>
                        <button ?disabled=${this._busy} @click=${() => this._restore(b)}>Wiederherstellen</button>
                      </li>`,
                    )}
                  </ul>`
                : html`<p class="hint">Noch keine Sicherung für dieses Dashboard.</p>`}
            </section>`
          : nothing}
      </div>
    `;
  }

  static styles = css`
    .frame-wrap { overflow: hidden; margin-top: 8px; position: relative; }
    .marks { position: absolute; inset: 0; pointer-events: none; }
    .hover-tip {
      position: fixed; z-index: 10; max-width: 320px; pointer-events: none; padding: 8px 10px; border-radius: 10px; font-size: 12px;
      background: var(--card-background-color, #222); color: var(--primary-text-color, #eee); box-shadow: 0 4px 16px rgba(0,0,0,.35);
      border: 1px solid var(--divider-color, #444);
    }
    .hover-tip .tip-head { display: flex; gap: 6px; align-items: center; margin-bottom: 4px; }
    .hover-tip .tip-note { opacity: .8; margin: 2px 0; }
    .hover-tip ul { margin: 4px 0 0; padding: 0; list-style: none; }
    .hover-tip li { display: flex; gap: 6px; align-items: baseline; margin: 2px 0; }
    .hover-tip li .dot { flex: none; transform: translateY(-1px); }
    .shield { position: absolute; left: 0; right: 0; bottom: 0; cursor: pointer; touch-action: none; }
    iframe.ha { display: block; transform-origin: 0 0; border: 1px solid var(--divider-color, #444); border-radius: 12px; background: var(--primary-background-color, #111); }
    .replaced-sample { display: inline-block; width: 14px; height: 10px; border: 2px dashed #f44336; border-radius: 3px; margin-right: 4px; vertical-align: middle; }
    .gallery-item img { width: 100%; border-radius: 8px; border: 1px solid var(--divider-color, #444); }
    :host {
      display: block;
      min-height: 100vh;
      background: var(--primary-background-color);
      color: var(--primary-text-color);
      font-family: var(--ha-font-family-body, Roboto, sans-serif);
      --ok: var(--success-color, #4caf50);
      --partial: var(--warning-color, #ff9800);
      --superfluous: var(--disabled-color, #9e9e9e);
      --unsupported: var(--error-color, #f44336);
    }
    .tabs-top { display: inline-flex; gap: 6px; margin-left: 12px; }
    .toolbar {
      display: flex;
      align-items: center;
      gap: 12px;
      height: var(--header-height, 56px);
      padding: 0 16px;
      background: var(--app-header-background-color, var(--primary-color));
      color: var(--app-header-text-color, #fff);
    }
    h1 { font-size: 20px; font-weight: 400; margin: 0; }
    .ver { margin-left: auto; font-size: 12px; opacity: 0.8; }
    .content { max-width: 1400px; margin: 0 auto; padding: 16px; display: flex; flex-direction: column; gap: 16px; }
    .card-box {
      background: var(--card-background-color);
      border-radius: var(--ha-card-border-radius, 12px);
      border: 1px solid var(--divider-color);
      padding: 16px;
    }
    h2 { margin: 0 0 12px; font-size: 18px; font-weight: 500; }
    .row { display: flex; gap: 8px; align-items: center; }
    .row.wrap { flex-wrap: wrap; }
    select, input:not([type]) {
      flex: 1; min-width: 160px; padding: 8px; border-radius: 6px;
      border: 1px solid var(--divider-color); background: var(--secondary-background-color);
      color: var(--primary-text-color); font-size: 14px;
    }
    button {
      padding: 8px 14px; border-radius: 6px; border: 1px solid var(--divider-color);
      background: var(--secondary-background-color); color: var(--primary-text-color); cursor: pointer; font-size: 14px;
    }
    button.small { padding: 4px 10px; font-size: 13px; }
    button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
    button:disabled { opacity: 0.5; cursor: default; }
    button.icon { background: none; border: none; color: inherit; font-size: 20px; padding: 4px 8px; }
    button.icon.small { font-size: 14px; margin-left: auto; }
    .hint { color: var(--secondary-text-color); font-size: 13px; margin: 8px 0 0; }
    .msg { padding: 10px 14px; border-radius: 8px; }
    .msg.ok { background: rgba(76, 175, 80, 0.15); }
    .msg.error { background: rgba(244, 67, 54, 0.15); margin-top: 8px; }
    .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; align-items: center; }
    .chip { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 12px; font-size: 13px; background: var(--secondary-background-color); }
    .dot { width: 9px; height: 9px; border-radius: 50%; flex: none; display: inline-block; }
    .dot.ok, .tag.ok { background: var(--ok); }
    .dot.partial, .tag.partial { background: var(--partial); }
    .dot.superfluous, .tag.superfluous { background: var(--superfluous); }
    .dot.unsupported, .tag.unsupported { background: var(--unsupported); }
    .tag { color: #fff; font-size: 11px; padding: 2px 8px; border-radius: 10px; white-space: nowrap; }

    .main { display: grid; grid-template-columns: minmax(0, 1fr) 380px; gap: 16px; align-items: start; }
    .left { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
    .right { position: sticky; top: 8px; }
    @media (max-width: 1000px) { .main { grid-template-columns: 1fr; } .right { position: static; } }

    .tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
    .tab { display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; border-radius: 16px; font-size: 13px; }
    .tab.active { border-color: var(--primary-color); color: var(--primary-color); font-weight: 500; }
    .tab .sub { font-size: 10px; opacity: 0.7; }
    .viewhint { font-size: 11px; color: var(--secondary-text-color); margin-bottom: 8px; }
    .dash { background: var(--primary-background-color); border-radius: 12px; padding: 10px; max-width: 520px; margin: 0 auto; }
    .badges { display: flex; flex-wrap: wrap; justify-content: center; gap: 6px; margin: 4px 0 8px; }
    .pill { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 14px; font-size: 12px; cursor: pointer;
      background: var(--card-background-color); border: 1px solid var(--divider-color); }
    .headercard { margin-bottom: 8px; }
    .sections { display: grid; gap: 8px; }
    .section { border-radius: 8px; }
    .section.selected { outline: 2px solid var(--primary-color); }
    .shead { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--secondary-text-color); margin: 4px 0; cursor: pointer; }
    .grid { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); grid-auto-rows: minmax(30px, auto); gap: 5px; }
    .card {
      position: relative; box-sizing: border-box; min-height: 30px; border-radius: 8px; padding: 5px 7px; cursor: pointer; font-size: 11px;
      background: var(--card-background-color); border: 1px solid var(--divider-color); border-left: 4px solid var(--ok); overflow: hidden;
    }
    .card.lvl-partial { border-left-color: var(--partial); }
    .card.lvl-superfluous { border-left-color: var(--superfluous); }
    .card.lvl-unsupported { border-left-color: var(--unsupported); background: rgba(244, 67, 54, 0.08); }
    .card.selected, .pill.selected { outline: 2px solid var(--primary-color); }
    .card.removed, .pill.removed { opacity: 0.45; background-image: repeating-linear-gradient(135deg, transparent 0 6px, rgba(127,127,127,.15) 6px 12px); }
    .card.removed .clabel { text-decoration: line-through; }
    .ctitle { display: flex; align-items: center; gap: 5px; min-width: 0; }
    .clabel { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; flex: 1; min-width: 0; }
    .badge { font-size: 10px; padding: 0 5px; border-radius: 8px; background: var(--secondary-background-color); color: var(--secondary-text-color); flex: none; }
    .stack { display: flex; gap: 4px; margin-top: 4px; }
    .stack.v { flex-direction: column; }
    .stack.h > * { flex: 1; min-width: 0; }
    .stack.g { display: grid; }
    .footer, .popups, .general { margin-top: 12px; }
    .flabel { font-size: 11px; color: var(--secondary-text-color); margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.04em; }
    .popup { border: 1px dashed var(--divider-color); padding: 6px; margin-bottom: 8px; }
    .legend { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 10px; font-size: 11px; color: var(--secondary-text-color); }
    .legend span { display: inline-flex; align-items: center; gap: 4px; }
    .removed-sample { width: 14px; height: 9px; border-radius: 2px; background-image: repeating-linear-gradient(135deg, transparent 0 3px, rgba(127,127,127,.5) 3px 6px); }

    .detail .dhead { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
    .detail code { font-size: 11px; color: var(--secondary-text-color); }
    ul { list-style: none; margin: 6px 0; padding: 0; }
    li.finding { padding: 3px 0; font-size: 13px; }
    li.finding label { display: flex; gap: 8px; align-items: flex-start; }
    li.finding .dot { margin-top: 5px; }
    .nobox { width: 13px; flex: none; }

    .preview .shot { position: relative; margin-top: 10px; background: #000; border-radius: 10px; overflow: hidden; }
    .preview .shot img { display: block; width: 100%; height: auto; }
    .preview .shot.stale img { opacity: 0.55; }
    .preview .empty { aspect-ratio: 1 / 2; display: flex; align-items: center; justify-content: center; color: #aaa; font-size: 13px; }
    .preview .spinner { position: absolute; top: 10px; left: 50%; transform: translateX(-50%); background: rgba(0,0,0,.7); color: #fff;
      padding: 4px 12px; border-radius: 12px; font-size: 12px; }
    .backups li { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 4px 0; }
  `;
}

if (!customElements.get("hapanel-builder")) customElements.define("hapanel-builder", HaPanelBuilder);
