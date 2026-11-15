import { LitElement, css, html, nothing, type TemplateResult } from "lit";

/* Panel-Builder: prüft ein Dashboard gegen die Fähigkeiten von HA Panel und bereinigt es. */

type Level = "ok" | "superfluous" | "partial" | "unsupported";
type PathT = (string | number)[];

interface Finding {
  level: Level;
  message: string;
  target: PathT | null;
  where: string;
  default: boolean;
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

interface Hass {
  callWS<T>(msg: Record<string, unknown>): Promise<T>;
  user?: { is_admin: boolean };
}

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
  declare private _onlyIssues: boolean;
  declare private _backups: Backup[];
  declare private _newTitle: string;
  declare private _newPath: string;

  static properties = {
    hass: { attribute: false },
    narrow: { type: Boolean },
    panel: { attribute: false },
    _dashboards: { state: true },
    _selected: { state: true },
    _analysis: { state: true },
    _choice: { state: true },
    _busy: { state: true },
    _message: { state: true },
    _onlyIssues: { state: true },
    _backups: { state: true },
    _newTitle: { state: true },
    _newPath: { state: true },
  };

  private _config: unknown = null;
  private _loaded = false;

  constructor() {
    super();
    this._dashboards = [];
    this._selected = "";
    this._snapshot = "";
    this._choice = {};
    this._busy = false;
    this._onlyIssues = true;
    this._backups = [];
    this._newTitle = "";
    this._newPath = "";
  }

  protected updated(): void {
    if (this.hass && !this._loaded) {
      this._loaded = true;
      void this._loadDashboards();
    }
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

  private async _analyze(): Promise<void> {
    if (!this._selected) return;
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
        if (f.target) choice[f.where] = f.default;
      });
      this._choice = choice;
      await this._loadBackups();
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
      if (f.target && this._choice[f.where]) out.push(f.target);
    });
    return out;
  }

  private async _cleaned(): Promise<unknown> {
    const res = await this.hass.callWS<{ config: unknown }>({
      type: "hapanel/apply",
      config: this._config,
      targets: this._targets(),
    });
    return res.config;
  }

  private async _applyInPlace(): Promise<void> {
    const n = this._targets().length;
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

  // ------------------------------------------------------------ Darstellung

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

  private _setAll(level: Level | "all", value: boolean): void {
    if (!this._analysis) return;
    const choice = { ...this._choice };
    this._walkFindings(this._analysis.tree, (f) => {
      if (f.target && (level === "all" || f.level === level)) choice[f.where] = value;
    });
    this._choice = choice;
  }

  private _finding(f: Finding): TemplateResult {
    const box = f.target
      ? html`<input
          type="checkbox"
          .checked=${!!this._choice[f.where]}
          @change=${(e: Event) => {
            this._choice = { ...this._choice, [f.where]: (e.target as HTMLInputElement).checked };
          }}
          title="Entfernen"
        />`
      : html`<span class="nobox"></span>`;
    return html`<li class="finding">
      <label>${box}<span class="dot ${f.level}"></span><span>${f.message}</span></label>
      ${f.target ? html`<code>${f.where}</code>` : nothing}
    </li>`;
  }

  private _node(n: TreeNode, depth = 0): TemplateResult | typeof nothing {
    if (this._onlyIssues && n.level === "ok" && depth > 0) return nothing;
    const children = n.children.map((c) => this._node(c, depth + 1));
    const body = html`
      ${n.findings.length ? html`<ul>${n.findings.map((f) => this._finding(f))}</ul>` : nothing}
      ${children}
    `;
    if (depth === 0) return body;
    const open = n.kind === "view" || n.level === "unsupported" || n.level === "partial";
    return html`<details class="node ${n.kind}" ?open=${open}>
      <summary>
        <span class="tag ${n.level}">${LEVEL_TEXT[n.level]}</span>
        <span class="label">${n.label}</span>
      </summary>
      <div class="inner">${body}</div>
    </details>`;
  }

  protected render(): TemplateResult {
    const a = this._analysis;
    const selected = this._targets().length;
    return html`
      <div class="toolbar">
        ${this.narrow
          ? html`<button class="icon" @click=${this._toggleMenu} title="Menü">☰</button>`
          : nothing}
        <h1>Panel-Builder</h1>
        ${a ? html`<span class="ver">geprüft gegen HA Panel ${a.app_version}</span>` : nothing}
      </div>
      <div class="content">
        <section class="card">
          <h2>Dashboard</h2>
          <div class="row">
            <select
              .value=${this._selected}
              @change=${(e: Event) => {
                this._selected = (e.target as HTMLSelectElement).value;
                this._analysis = undefined;
              }}
            >
              <option value="" ?selected=${!this._selected}>– auswählen –</option>
              ${this._dashboards.map(
                (d) => html`<option value=${d.url_path} ?selected=${d.url_path === this._selected}>
                  ${d.title} (${d.url_path})
                </option>`,
              )}
            </select>
            <button class="primary" ?disabled=${!this._selected || this._busy} @click=${this._analyze}>
              ${a ? "Neu prüfen" : "Prüfen"}
            </button>
          </div>
          <p class="hint">
            Zeigt je Karte und Option, was HA Panel darstellen kann. Markierte Punkte werden beim Anwenden entfernt.
          </p>
        </section>

        ${this._message
          ? html`<div class="msg ${this._message.kind}">${this._message.text}</div>`
          : nothing}

        ${a
          ? html`
              <section class="card">
                <h2>Ergebnis</h2>
                <div class="chips">
                  <span class="chip">${a.summary.cards} Karten</span>
                  ${(["ok", "partial", "superfluous", "unsupported"] as Level[]).map(
                    (l) => html`<span class="chip"><span class="dot ${l}"></span>${a.summary.cards_by_level[l]} ${LEVEL_TEXT[l]}</span>`,
                  )}
                  <span class="chip">${a.summary.findings} Hinweise</span>
                </div>
                <div class="row wrap">
                  <label class="switch">
                    <input
                      type="checkbox"
                      .checked=${this._onlyIssues}
                      @change=${(e: Event) => (this._onlyIssues = (e.target as HTMLInputElement).checked)}
                    />
                    Nur Abweichungen zeigen
                  </label>
                  <button @click=${() => this._setAll("all", true)}>Alle markieren</button>
                  <button @click=${() => this._setAll("all", false)}>Keine</button>
                  <button @click=${() => this._setAll("superfluous", true)}>Überflüssiges markieren</button>
                </div>
                <div class="tree">${this._node(a.tree)}</div>
              </section>

              <section class="card">
                <h2>Anwenden</h2>
                <p class="hint">${selected} Änderung(en) ausgewählt.</p>
                <div class="row wrap">
                  <button class="primary" ?disabled=${!selected || this._busy} @click=${this._applyInPlace}>
                    In diesem Dashboard speichern
                  </button>
                </div>
                <h3>Oder als neues Dashboard</h3>
                <div class="row wrap">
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
                  <button ?disabled=${!this._newPath || this._busy} @click=${this._saveAsNew}>Anlegen</button>
                </div>
              </section>

              <section class="card">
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
              </section>
            `
          : nothing}
      </div>
    `;
  }

  static styles = css`
    :host {
      display: block;
      min-height: 100vh;
      background: var(--primary-background-color);
      color: var(--primary-text-color);
      font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif);
    }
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
    .content { max-width: 1000px; margin: 0 auto; padding: 16px; display: flex; flex-direction: column; gap: 16px; }
    .card {
      background: var(--card-background-color);
      border-radius: var(--ha-card-border-radius, 12px);
      border: 1px solid var(--divider-color);
      padding: 16px;
    }
    h2 { margin: 0 0 12px; font-size: 18px; font-weight: 500; }
    h3 { margin: 16px 0 8px; font-size: 15px; font-weight: 500; }
    .row { display: flex; gap: 8px; align-items: center; }
    .row.wrap { flex-wrap: wrap; margin: 8px 0; }
    select, input:not([type]), input[type="text"] {
      flex: 1;
      min-width: 160px;
      padding: 8px;
      border-radius: 6px;
      border: 1px solid var(--divider-color);
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
      font-size: 14px;
    }
    button {
      padding: 8px 14px;
      border-radius: 6px;
      border: 1px solid var(--divider-color);
      background: var(--secondary-background-color);
      color: var(--primary-text-color);
      cursor: pointer;
      font-size: 14px;
    }
    button.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
    button:disabled { opacity: 0.5; cursor: default; }
    button.icon { background: none; border: none; color: inherit; font-size: 20px; padding: 4px 8px; }
    .hint { color: var(--secondary-text-color); font-size: 13px; margin: 8px 0 0; }
    .msg { padding: 10px 14px; border-radius: 8px; }
    .msg.ok { background: rgba(76, 175, 80, 0.15); }
    .msg.error { background: rgba(244, 67, 54, 0.15); }
    .msg.info { background: rgba(33, 150, 243, 0.15); }
    .chips { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 8px; }
    .chip {
      display: inline-flex; align-items: center; gap: 6px;
      padding: 4px 10px; border-radius: 12px; font-size: 13px;
      background: var(--secondary-background-color);
    }
    .dot { width: 10px; height: 10px; border-radius: 50%; flex: none; display: inline-block; }
    .dot.ok, .tag.ok { background: var(--success-color, #4caf50); }
    .dot.partial, .tag.partial { background: var(--warning-color, #ff9800); }
    .dot.superfluous, .tag.superfluous { background: var(--disabled-color, #9e9e9e); }
    .dot.unsupported, .tag.unsupported { background: var(--error-color, #f44336); }
    .tag { color: #fff; font-size: 11px; padding: 2px 8px; border-radius: 10px; white-space: nowrap; }
    .switch { display: inline-flex; align-items: center; gap: 6px; font-size: 14px; margin-right: 8px; }
    details.node { border-left: 2px solid var(--divider-color); margin: 4px 0 4px 4px; padding-left: 8px; }
    details.view { border-left-color: var(--primary-color); }
    summary { cursor: pointer; display: flex; align-items: center; gap: 8px; padding: 4px 0; list-style: none; }
    summary::-webkit-details-marker { display: none; }
    summary::before { content: "▸"; color: var(--secondary-text-color); }
    details[open] > summary::before { content: "▾"; }
    .label { font-size: 14px; overflow-wrap: anywhere; }
    .inner { padding-left: 4px; }
    ul { list-style: none; margin: 4px 0; padding: 0; }
    li.finding { padding: 3px 0; font-size: 13px; }
    li.finding label { display: flex; gap: 8px; align-items: flex-start; }
    li.finding .dot { margin-top: 4px; }
    li.finding code { display: block; margin-left: 46px; color: var(--secondary-text-color); font-size: 11px; overflow-wrap: anywhere; }
    .nobox { width: 13px; flex: none; }
    .backups li { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 4px 0; }
  `;
}

if (!customElements.get("hapanel-builder")) customElements.define("hapanel-builder", HaPanelBuilder);
