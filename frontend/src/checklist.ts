import { LitElement, css, html, nothing, type PropertyValues, type TemplateResult } from "lit";

/*
 * Prüfliste eines Displays: alle Befunde des zugewiesenen Dashboards (Fehler, Warnungen, Hinweise),
 * je Befund eine Aktion: als Kachel darstellen, entfernen oder ignorieren. Angewendet wird gesammelt
 * (Sicherung vorher); Ignorieren gilt, bis man es wieder aufhebt, und wirkt auch auf Sensor und Reparaturen.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
type Level = "ok" | "superfluous" | "partial" | "unsupported";
type PathT = (string | number)[];
type Action = "" | "replace" | "remove" | "ignore";

interface Finding {
  level: Level;
  message: string;
  target: PathT | null;
  where: string;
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

interface Report {
  dashboard: string;
  title: string;
  checked?: string;
  error?: string;
  analysis?: { app_version: string; tree: TreeNode };
  ignored: string[];
}

interface Row {
  view: string;
  node: TreeNode;
  f: Finding;
  key: string;
}

const LEVEL: Record<Level, { text: string; cls: string; order: number }> = {
  unsupported: { text: "Fehler", cls: "err", order: 0 },
  partial: { text: "Warnung", cls: "warn", order: 1 },
  superfluous: { text: "Hinweis", cls: "info", order: 2 },
  ok: { text: "ok", cls: "ok", order: 3 },
};

const keyOf = (f: Finding): string => `${f.where}|${f.message}`;

/** Elemente im Shadow-DOM suchen (ohne instanceof: anderes Fenster). */
function deepAll(root: any, tag: string, out: any[] = [], depth = 0): any[] {
  if (!root || depth > 30) return out;
  const kids: any[] = [];
  if (root.shadowRoot) kids.push(root.shadowRoot);
  kids.push(...Array.from(root.children ?? []));
  for (const k of kids) {
    if (k.localName === tag) out.push(k);
    deepAll(k, tag, out, depth + 1);
  }
  return out;
}

/** Kartenelement im HA-Editor zu einem Kartenpfad [Ansicht, Abschnitt, Karte] bzw. [Ansicht, Karte]. */
function findCardEl(root: any, cardPath: number[]): any {
  if (cardPath.length === 3) {
    const sec = deepAll(root, "hui-section").find((x) => {
      const p = Array.isArray(x.path) ? x.path[x.path.length - 1] : x.index;
      return p === cardPath[1];
    });
    const grid = sec ? deepAll(sec, "hui-grid-section")[0] : undefined;
    return grid?.cards?.[cardPath[2]];
  }
  const view = deepAll(root, "hui-masonry-view")[0] ?? deepAll(root, "hui-panel-view")[0];
  return view?.cards?.[cardPath[1]];
}

const errText = (e: unknown): string =>
  (e as { message?: string })?.message ?? (typeof e === "string" ? e : JSON.stringify(e));

export class HaPanelChecklist extends LitElement {
  declare hass: any;
  declare deviceId: string;
  declare private _report?: Report;
  declare private _choice: Record<string, Action>;
  declare private _busy: boolean;
  declare private _msg?: { kind: "ok" | "error"; text: string };
  declare private _showInfo: boolean;
  declare private _showIgnored: boolean;

  static properties = {
    hass: { attribute: false },
    deviceId: { type: String },
    _report: { state: true },
    _choice: { state: true },
    _busy: { state: true },
    _msg: { state: true },
    _showInfo: { state: true },
    _showIgnored: { state: true },
  };

  private _unsub?: () => void;
  private _timer?: number;

  constructor() {
    super();
    this.deviceId = "";
    this._choice = {};
    this._busy = false;
    this._showInfo = true;
    this._showIgnored = false;
  }

  connectedCallback(): void {
    super.connectedCallback();
    void this._subscribe();
  }

  disconnectedCallback(): void {
    super.disconnectedCallback();
    this._unsub?.();
    this._unsub = undefined;
  }

  protected updated(changed: PropertyValues): void {
    if (changed.has("deviceId") && this.deviceId && this.hass) {
      this._choice = {};
      void this._load();
    }
    if (changed.has("hass") && !this._unsub) void this._subscribe();
  }

  /** Nach jeder Änderung am Dashboard neu laden (die Integration prüft dann schon neu). */
  private async _subscribe(): Promise<void> {
    if (!this.hass || this._unsub) return;
    try {
      this._unsub = await this.hass.connection.subscribeEvents((ev: any) => {
        if (ev?.data?.url_path && ev.data.url_path === this._report?.dashboard) {
          if (this._timer) clearTimeout(this._timer);
          this._timer = window.setTimeout(() => void this._load(), 1200);
        }
      }, "lovelace_updated");
    } catch {
      /* ohne Live-Aktualisierung */
    }
  }

  private async _load(refresh = false): Promise<void> {
    try {
      this._report = await this.hass.callWS({ type: "hapanel/report", device_id: this.deviceId, refresh });
    } catch (e) {
      this._msg = { kind: "error", text: `Prüfliste konnte nicht geladen werden: ${errText(e)}` };
    }
  }

  private _rows(): Row[] {
    const out: Row[] = [];
    const tree = this._report?.analysis?.tree;
    if (!tree) return out;
    const walk = (n: TreeNode, view: string): void => {
      for (const f of n.findings) if (f.level !== "ok") out.push({ view, node: n, f, key: keyOf(f) });
      n.children.forEach((c) => walk(c, view));
    };
    for (const f of tree.findings) if (f.level !== "ok") out.push({ view: "Dashboard", node: tree, f, key: keyOf(f) });
    tree.children.forEach((v) => walk(v, v.label));
    return out;
  }

  private _actions(f: Finding): [Action, string][] {
    const out: [Action, string][] = [["", "– keine –"]];
    if (f.target && f.replacement) out.push(["replace", "Als Kachel darstellen"]);
    if (f.target) out.push(["remove", "Entfernen"]);
    out.push(["ignore", "Ignorieren"]);
    return out;
  }

  private _pending(): Row[] {
    return this._rows().filter((r) => this._choice[r.key]);
  }

  private async _apply(): Promise<void> {
    const rep = this._report;
    const rows = this._pending();
    if (!rep || !rows.length) return;
    const fixes = rows.filter((r) => this._choice[r.key] === "replace" || this._choice[r.key] === "remove");
    if (fixes.length && !confirm(`${fixes.length} Änderung(en) am Dashboard „${rep.title}“ speichern?\nVorher wird eine Sicherung angelegt.`)) return;
    this._busy = true;
    try {
      const ign = rows.filter((r) => this._choice[r.key] === "ignore").map((r) => r.key);
      if (ign.length) await this.hass.callWS({ type: "hapanel/ignore", url_path: rep.dashboard, keys: ign, ignored: true });
      if (fixes.length) {
        await this.hass.callWS({
          type: "hapanel/fix",
          url_path: rep.dashboard,
          remove: fixes.filter((r) => this._choice[r.key] === "remove").map((r) => r.f.target),
          replace: fixes.filter((r) => this._choice[r.key] === "replace").map((r) => ({ path: r.f.target, card: r.f.replacement })),
        });
      }
      this._choice = {};
      this._msg = { kind: "ok", text: `${rows.length} Aktion(en) ausgeführt${fixes.length ? " (Sicherung angelegt)" : ""}.` };
      await this._load(true);
    } catch (e) {
      this._msg = { kind: "error", text: `Anwenden fehlgeschlagen: ${errText(e)}` };
    } finally {
      this._busy = false;
    }
  }

  /** Dashboard im HA-Editor in neuem Tab öffnen, auf der Ansicht der Karte; Karteneditor wenn möglich direkt öffnen. */
  private _openEditor(n: TreeNode): void {
    const rep = this._report;
    if (!rep) return;
    const p = n.path;
    const vi = p[0] === "views" && typeof p[1] === "number" ? p[1] : 0;
    let cardPath: number[] | undefined;
    if (p[0] === "views" && p[2] === "sections" && p[4] === "cards" && typeof p[3] === "number" && typeof p[5] === "number") cardPath = [vi, p[3], p[5]];
    else if (p[0] === "views" && p[2] === "cards" && typeof p[3] === "number") cardPath = [vi, p[3]];
    const w = window.open(`/${rep.dashboard}/${vi}?edit=1`, "_blank");
    if (!w || !cardPath) return;
    let tries = 0;
    const timer = window.setInterval(() => {
      if (++tries > 40) {
        clearInterval(timer);
        return;
      }
      try {
        const root = deepAll(w.document, "hui-root")[0];
        if (!root?.lovelace?.editMode) return;
        const el = findCardEl(root, cardPath!);
        if (!el) return;
        clearInterval(timer);
        (el.firstElementChild ?? el).scrollIntoView?.({ block: "center" });
        el.dispatchEvent(new (w as any).CustomEvent("ll-edit-card", { detail: { path: cardPath }, bubbles: true, composed: true }));
      } catch {
        /* dann bleibt es beim Bearbeitungsmodus der Ansicht */
      }
    }, 500);
  }

  private async _unignore(keys: string[]): Promise<void> {
    const rep = this._report;
    if (!rep) return;
    try {
      await this.hass.callWS({ type: "hapanel/ignore", url_path: rep.dashboard, keys, ignored: false });
      await this._load(true);
    } catch (e) {
      this._msg = { kind: "error", text: errText(e) };
    }
  }

  private _row(r: Row, ignored: boolean): TemplateResult {
    const lv = LEVEL[r.f.level];
    return html`<div class="row ${lv.cls} ${ignored ? "ignored" : ""}">
      <span class="chip ${lv.cls}">${lv.text}</span>
      <div class="txt">
        <div class="lbl">${r.node.label}</div>
        <div class="message">${r.f.message}</div>
      </div>
      <button class="small" title="Im HA-Editor öffnen (neuer Tab)" @click=${() => this._openEditor(r.node)}>✎ Editor</button>
      ${ignored
        ? html`<button class="small" @click=${() => this._unignore([r.key])}>Wieder anzeigen</button>`
        : html`<select
            .value=${this._choice[r.key] ?? ""}
            @change=${(e: Event) => (this._choice = { ...this._choice, [r.key]: (e.target as HTMLSelectElement).value as Action })}
          >
            ${this._actions(r.f).map(([v, t]) => html`<option value=${v} ?selected=${(this._choice[r.key] ?? "") === v}>${t}</option>`)}
          </select>`}
    </div>`;
  }

  protected render(): TemplateResult {
    const rep = this._report;
    if (!rep) return html`<div class="hint">Lädt …</div>`;
    if (rep.error) return html`<div class="msg error">${rep.error}</div>`;
    const ign = new Set(rep.ignored);
    const all = this._rows().sort((a, b) => LEVEL[a.f.level].order - LEVEL[b.f.level].order);
    const open = all.filter((r) => !ign.has(r.key) && (this._showInfo || r.f.level !== "superfluous"));
    const ignored = all.filter((r) => ign.has(r.key));
    const count = (lv: Level): number => all.filter((r) => !ign.has(r.key) && r.f.level === lv).length;
    const views = [...new Set(open.map((r) => r.view))];
    const pending = this._pending().length;
    return html`
      <div class="head">
        <span class="chip err">${count("unsupported")} Fehler</span>
        <span class="chip warn">${count("partial")} Warnungen</span>
        <span class="chip info">${count("superfluous")} Hinweise</span>
        <span class="meta">„${rep.title}“ · geprüft gegen HA Panel ${rep.analysis?.app_version} · ${rep.checked ? new Date(rep.checked).toLocaleString() : ""}</span>
        <span class="spacer"></span>
        <label><input type="checkbox" .checked=${this._showInfo} @change=${(e: Event) => (this._showInfo = (e.target as HTMLInputElement).checked)} /> Hinweise zeigen</label>
        <button class="small" ?disabled=${this._busy} @click=${() => this._load(true)}>Neu prüfen</button>
        <button class="primary" ?disabled=${this._busy || !pending} @click=${this._apply}>${pending ? `${pending} Aktion(en) anwenden` : "Anwenden"}</button>
      </div>
      ${this._msg ? html`<div class="msg ${this._msg.kind}" @click=${() => (this._msg = undefined)}>${this._msg.text}</div>` : nothing}
      ${open.length
        ? views.map(
            (v) => html`<section class="group">
              <h3>${v}</h3>
              ${open.filter((r) => r.view === v).map((r) => this._row(r, false))}
            </section>`,
          )
        : html`<div class="msg ok">Keine offenen Befunde.</div>`}
      ${ignored.length
        ? html`<section class="group">
            <h3 class="toggle" @click=${() => (this._showIgnored = !this._showIgnored)}>${this._showIgnored ? "▾" : "▸"} Ignoriert (${ignored.length})</h3>
            ${this._showIgnored
              ? html`${ignored.map((r) => this._row(r, true))}
                  <button class="small" @click=${() => this._unignore(ignored.map((r) => r.key))}>Alle wieder anzeigen</button>`
              : nothing}
          </section>`
        : nothing}
    `;
  }

  static styles = css`
    :host { display: block; max-width: 1000px; }
    .head { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; position: sticky; top: 0; z-index: 1;
      background: var(--primary-background-color); padding: 6px 0; }
    .meta { opacity: 0.7; font-size: 12px; }
    .spacer { flex: 1; }
    .group { margin: 12px 0; }
    h3 { font-size: 14px; font-weight: 600; margin: 0 0 6px; opacity: 0.85; }
    h3.toggle { cursor: pointer; }
    .row { display: flex; align-items: center; gap: 10px; padding: 8px 10px; border-radius: 10px; margin-bottom: 6px;
      background: var(--card-background-color, #1c1c1c); border: 1px solid var(--divider-color, #333); }
    .row.ignored { opacity: 0.55; }
    .txt { flex: 1; min-width: 0; }
    .lbl { font-size: 13px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .message { font-size: 12px; opacity: 0.85; }
    .chip { font-size: 11px; font-weight: 600; padding: 2px 8px; border-radius: 10px; white-space: nowrap; color: #fff; }
    .chip.err { background: var(--error-color, #f44336); }
    .chip.warn { background: var(--warning-color, #ff9800); }
    .chip.info { background: var(--disabled-color, #757575); }
    .hint { opacity: 0.7; font-size: 13px; padding: 12px 0; }
    .msg { padding: 8px 10px; border-radius: 8px; margin: 6px 0; cursor: pointer; font-size: 13px; }
    .msg.error { background: rgba(244, 67, 54, 0.18); }
    .msg.ok { background: rgba(76, 175, 80, 0.18); }
    button, select {
      font: inherit; font-size: 13px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 8px; padding: 6px 10px; cursor: pointer;
    }
    button:disabled { opacity: 0.45; cursor: default; }
    button.primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button.small { padding: 4px 8px; font-size: 12px; }
    label { font-size: 13px; }
  `;
}

if (!customElements.get("hapanel-checklist")) customElements.define("hapanel-checklist", HaPanelChecklist);
