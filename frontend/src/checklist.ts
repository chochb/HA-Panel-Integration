import { LitElement, css, html, nothing, type PropertyValues, type TemplateResult } from "lit";
import { errText, translator, type Translator } from "./i18n";

/*
 * Prüfliste eines Displays: alle Befunde des zugewiesenen Dashboards (Fehler, Warnungen, Hinweise),
 * je Befund eine Aktion: als Kachel darstellen, entfernen oder ignorieren. Angewendet wird gesammelt
 * (Sicherung vorher); Ignorieren gilt, bis man es wieder aufhebt, und wirkt auch auf Sensor und Reparaturen.
 */

/* eslint-disable @typescript-eslint/no-explicit-any */
type Level = "ok" | "superfluous" | "partial" | "unsupported";
type PathT = (string | number)[];
type Action = "" | "replace" | "remove" | "remove_node" | "ignore";

/** Elemente, die sich als Ganzes entfernen lassen (wie WHOLE_KINDS in issues.py). */
const WHOLE_KINDS = ["card", "badge"];

interface Finding {
  level: Level;
  message: string;
  target: PathT | null;
  where: string;
  replacement?: Record<string, unknown>;
  hint?: string;
  /** Sprachunabhängige Kennung (ab Integration 0.6), sonst Ort + Text. */
  key?: string;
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

const LEVEL: Record<Level, { cls: string; order: number }> = {
  unsupported: { cls: "err", order: 0 },
  partial: { cls: "warn", order: 1 },
  superfluous: { cls: "info", order: 2 },
  ok: { cls: "ok", order: 3 },
};

const keyOf = (f: Finding): string => f.key ?? `${f.where}|${f.message}`;

const uniquePaths = (paths: PathT[]): PathT[] => [...new Map(paths.map((p) => [JSON.stringify(p), p])).values()];

/** Wert an einem Konfigurationspfad. */
const at = (cfg: any, path: PathT): any => path.reduce((o, k) => (o == null ? undefined : o[k as any]), cfg);

const isPopup = (c: any): boolean => c?.type === "custom:bubble-card" && c?.card_type === "pop-up";

/** Sichtbarkeitsbedingungen wie HA auswerten (state, numeric_state, user, and/or/not, Altformat). undefined = nicht bestimmbar. */
function condOk(hass: any, c: any): boolean | undefined {
  if (!c || typeof c !== "object") return undefined;
  const type = c.condition ?? (c.entity ? "state" : undefined);
  const st = c.entity ? hass?.states?.[c.entity]?.state : undefined;
  const list = (v: any): string[] => (Array.isArray(v) ? v.map(String) : v == null ? [] : [String(v)]);
  switch (type) {
    case "state":
      if (st === undefined) return undefined;
      if (c.state != null) return list(c.state).includes(st);
      if (c.state_not != null) return !list(c.state_not).includes(st);
      return undefined;
    case "numeric_state": {
      const n = Number(st);
      if (Number.isNaN(n)) return undefined;
      if (c.above != null && !(n > Number(c.above))) return false;
      if (c.below != null && !(n < Number(c.below))) return false;
      return true;
    }
    case "user":
      return list(c.users).includes(hass?.user?.id);
    case "and":
    case "or":
    case "not": {
      const r = (c.conditions ?? []).map((x: any) => condOk(hass, x));
      if (r.includes(undefined)) return undefined;
      if (type === "and") return r.every(Boolean);
      if (type === "or") return r.some(Boolean);
      return !r.every(Boolean);
    }
    default:
      return undefined; // screen u. a. hängt vom Display ab
  }
}

/** Zustand so anzeigen wie HA (übersetzt, z. B. „Ein“ statt on); ohne formatEntityState (ältere HA) roh. */
function stateText(hass: any, entity: string, state: unknown): string {
  const obj = hass?.states?.[entity];
  try {
    if (obj && typeof hass?.formatEntityState === "function") return String(hass.formatEntityState(obj, String(state)));
  } catch {
    /* roh */
  }
  return String(state);
}

/** Bedingung lesbar machen, z. B. „Gute Nacht ist Ein“. */
function condText(hass: any, t: Translator, c: any): string {
  const name = (e: string): string => hass?.states?.[e]?.attributes?.friendly_name ?? e;
  const type = c?.condition ?? (c?.entity ? "state" : "");
  if (type === "state") {
    const states = [c.state ?? c.state_not].flat().map((v: unknown) => stateText(hass, c.entity, v));
    return t(c.state != null ? "cond_is" : "cond_is_not", { entity: name(c.entity), state: states.join(" / ") });
  }
  if (type === "numeric_state") return `${name(c.entity)}${c.above != null ? ` > ${c.above}` : ""}${c.below != null ? ` < ${c.below}` : ""}`;
  if (type === "user") return t("cond_user");
  if (type === "and" || type === "or" || type === "not") {
    return t(type === "and" ? "cond_and" : type === "or" ? "cond_or" : "cond_not", { list: (c.conditions ?? []).map((x: any) => condText(hass, t, x)).join("; ") });
  }
  return String(type);
}



export class HaPanelChecklist extends LitElement {
  declare hass: any;
  declare deviceId: string;
  declare private _report?: Report;
  declare private _choice: Record<string, Action>;
  declare private _busy: boolean;
  declare private _msg?: { kind: "ok" | "error"; text: string };
  declare private _showInfo: boolean;
  declare private _showIgnored: boolean;
  declare private _cfg?: any;

  static properties = {
    hass: { attribute: false },
    deviceId: { type: String },
    _report: { state: true },
    _choice: { state: true },
    _busy: { state: true },
    _msg: { state: true },
    _showInfo: { state: true },
    _showIgnored: { state: true },
    _cfg: { state: true },
  };

  private _unsub?: () => void;
  private _timer?: number;
  /** Sprache, in der die angezeigten Meldungen geladen wurden (Neuladen bei Sprachwechsel). */
  private _lang?: string;

  /** Rohe Profilsprache aus HA; die Integration bildet sie selbst auf ihre Sprachdateien ab. */
  private _userLang(): string {
    return String(this.hass?.locale?.language ?? this.hass?.language ?? "en");
  }

  /** Texte in der Sprache des HA-Benutzers (folgt einem Sprachwechsel beim nächsten Rendern). */
  private get _t(): Translator {
    return translator(this.hass);
  }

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
    if (changed.has("hass") && this._report && this._lang !== this._userLang()) void this._load();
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
      // Meldungen in der Sprache des Benutzers (die Integration prüft in der Systemsprache und übersetzt bei Bedarf)
      const lang = this._userLang();
      this._lang = lang;
      this._report = await this.hass.callWS({ type: "hapanel/report", device_id: this.deviceId, refresh, language: lang });
      try {
        this._cfg = await this.hass.callWS({ type: "lovelace/config", url_path: this._report?.dashboard });
      } catch {
        this._cfg = undefined; // dann ohne Namen/Verortung aus der Konfiguration
      }
    } catch (e) {
      this._msg = { kind: "error", text: this._t("checklist_failed", { err: errText(e, this._t) }) };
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
    for (const f of tree.findings) if (f.level !== "ok") out.push({ view: this._t("place_dashboard"), node: tree, f, key: keyOf(f) });
    tree.children.forEach((v) => walk(v, v.label));
    return out;
  }

  private _actions(r: Row): [Action, string][] {
    const f = r.f;
    const t = this._t;
    const out: [Action, string][] = [["", t("action_none")]];
    if (f.target && f.replacement) out.push(["replace", t("action_replace")]);
    if (f.target) out.push(["remove", t("action_remove")]);
    if (WHOLE_KINDS.includes(r.node.kind) && r.node.path.length) {
      out.push(["remove_node", t(r.node.kind === "badge" ? "action_remove_badge" : "action_remove_card")]);
    }
    out.push(["ignore", t("action_ignore")]);
    return out;
  }

  private _pending(): Row[] {
    return this._rows().filter((r) => this._choice[r.key]);
  }

  private async _apply(): Promise<void> {
    const rep = this._report;
    const rows = this._pending();
    if (!rep || !rows.length) return;
    const fixes = rows.filter((r) => ["replace", "remove", "remove_node"].includes(this._choice[r.key]));
    if (fixes.length && !confirm(this._t("confirm_fix", { n: fixes.length, title: rep.title }))) return;
    this._busy = true;
    try {
      const ign = rows.filter((r) => this._choice[r.key] === "ignore").map((r) => r.key);
      if (ign.length) await this.hass.callWS({ type: "hapanel/ignore", url_path: rep.dashboard, keys: ign, ignored: true });
      if (fixes.length) {
        await this.hass.callWS({
          type: "hapanel/fix",
          url_path: rep.dashboard,
          remove: uniquePaths(
            fixes.flatMap((r) =>
              this._choice[r.key] === "remove_node" ? [r.node.path] : this._choice[r.key] === "remove" && r.f.target ? [r.f.target] : [],
            ),
          ),
          replace: fixes.filter((r) => this._choice[r.key] === "replace").map((r) => ({ path: r.f.target, card: r.f.replacement })),
        });
      }
      this._choice = {};
      this._msg = { kind: "ok", text: this._t(fixes.length ? "applied_backup" : "applied", { n: rows.length }) };
      await this._load(true);
    } catch (e) {
      this._msg = { kind: "error", text: this._t("apply_failed", { err: errText(e, this._t) }) };
    } finally {
      this._busy = false;
    }
  }

  /** Das Panel öffnet die Ansicht im HA-Bearbeitungsmodus (Viewer) und darin den Editor des Elements
   *  (Karte, Badge, Kopf-/Fußkarte) mit dem längsten passenden Konfigurationspfad. */
  private _openEditor(n: TreeNode): void {
    const p = n.path;
    const view = p[0] === "views" && typeof p[1] === "number" ? p[1] : 0;
    this.dispatchEvent(new CustomEvent("open-editor", { detail: { view, path: p }, bubbles: true, composed: true }));
  }

  private async _unignore(keys: string[]): Promise<void> {
    const rep = this._report;
    if (!rep) return;
    try {
      await this.hass.callWS({ type: "hapanel/ignore", url_path: rep.dashboard, keys, ignored: false });
      await this._load(true);
    } catch (e) {
      this._msg = { kind: "error", text: errText(e, this._t) };
    }
  }

  /** Wo im Dashboard: Badge, Titel, Abschnitt n (mit Überschrift), Pop-up, Fußzeile. */
  private _place(path: PathT): string {
    const cfg = this._cfg;
    const t = this._t;
    if (path[0] === "theme") return t("place_theme");
    if (path[0] !== "views") return t("place_dashboard");
    const view = at(cfg, path.slice(0, 2));
    // Pop-up hat Vorrang: es erscheint unabhängig vom Abschnitt
    for (let i = path.length; i > 2; i--) {
      const c = at(cfg, path.slice(0, i));
      if (isPopup(c)) return t("place_popup", { hash: c.hash ?? "" }).trim();
    }
    switch (path[2]) {
      case undefined:
        return t("place_view_settings");
      case "badges":
        return t("place_badge");
      case "header":
        return t("place_header");
      case "footer":
        return t("place_footer");
      case "cards":
        return t("place_cards");
      case "sections": {
        const n = Number(path[3]);
        const sec = view?.sections?.[n];
        const head = (sec?.cards ?? []).find((c: any) => c?.type === "heading" && c.heading)?.heading ?? sec?.title;
        return `${t("place_section", { n: n + 1 })}${head ? ` · ${head}` : ""}`;
      }
      default:
        return String(path[2]);
    }
  }

  /** Was im Dashboard zu sehen ist: Name der Karte/des Badges bzw. Anzeigename der Entität, sonst die Art. */
  private _name(r: Row): { name: string; kind: string } {
    const obj = at(this._cfg, r.node.path);
    const label = r.node.label;
    const t = this._t;
    const kindFallback = label.split(" · ")[0];
    if (!obj || typeof obj !== "object") return { name: label.split(" · ")[1] ?? kindFallback, kind: kindFallback };
    let kind: string;
    if (r.node.kind === "badge") kind = obj.type && obj.type !== "entity" ? t("kind_badge", { type: `${obj.type[0].toUpperCase()}${obj.type.slice(1)}` }) : t("kind_badge_entity");
    else if (r.node.kind === "view") kind = t("kind_view");
    else if (obj.type === "custom:bubble-card") kind = t("kind_bubble", { type: obj.card_type === "pop-up" ? "Pop-up" : (obj.card_type ?? "button").replace(/^./, (c: string) => c.toUpperCase()) });
    else kind = t.opt(`type_${obj.type}`) ?? String(obj.type ?? kindFallback);
    const friendly = (e: any): string | undefined => (typeof e === "string" ? this.hass?.states?.[e]?.attributes?.friendly_name ?? e : undefined);
    const plain = (v: any): string | undefined => (typeof v === "string" && v.trim() && !/{{|{%/.test(v) ? v.trim() : undefined);
    const nav = [obj.tap_action, obj.badge_action, obj.button_action?.tap_action].find((a: any) => a?.navigation_path)?.navigation_path;
    const name =
      plain(obj.name) ?? plain(obj.heading) ?? plain(obj.primary) ?? plain(obj.title) ?? friendly(obj.entity) ??
      (isPopup(obj) ? obj.hash : undefined) ?? plain(obj.text) ??
      (plain(obj.content) ? obj.content.replace(/[#*_>`]/g, "").trim().split("\n")[0].slice(0, 40) : undefined) ??
      (typeof obj.content === "string" ? t("kind_template", { kind }) : undefined) ??
      (nav ? `→ ${nav}` : undefined) ?? kind;
    return { name, kind };
  }

  /** Aktuell ausgeblendet? Sichtbarkeit des Elements und seiner Eltern (Abschnitt, Stapel, bedingte Karte). */
  private _hidden(path: PathT): string | undefined {
    const cfg = this._cfg;
    if (!cfg) return undefined;
    for (let i = path.length; i >= 2; i--) {
      const o = at(cfg, path.slice(0, i));
      if (!o || typeof o !== "object" || Array.isArray(o)) continue;
      const conds = [...(Array.isArray(o.visibility) ? o.visibility : []), ...(o.type === "conditional" && Array.isArray(o.conditions) ? o.conditions : [])];
      for (const c of conds) if (condOk(this.hass, c) === false) return this._t("hidden_when", { cond: condText(this.hass, this._t, c) });
    }
    return undefined;
  }

  private _row(r: Row, ignored: boolean): TemplateResult {
    const t = this._t;
    const lv = LEVEL[r.f.level];
    const { name, kind } = this._name(r);
    const hidden = this._hidden(r.node.path);
    return html`<div class="row ${lv.cls} ${ignored ? "ignored" : ""}">
      <span class="chip ${lv.cls}">${t(`level_${r.f.level}`)}</span>
      <div class="txt">
        <div class="lbl">
          <span class="place">${this._place(r.node.path)}</span>
          <span class="name">${name}</span>
          ${kind !== name ? html`<span class="kind">${kind}</span>` : nothing}
          ${hidden ? html`<span class="hidtxt" title=${hidden}><ha-icon class="hid" icon="mdi:eye-off-outline"></ha-icon> ${t("hidden")}</span>` : nothing}
        </div>
        <div class="message">${r.f.message}</div>
        ${r.f.hint ? html`<div class="hint2">${t("tip", { hint: r.f.hint })}</div>` : nothing}
      </div>
      ${r.node.kind === "theme"
        ? nothing
        : html`<button class="small" title=${t("edit_title")} @click=${() => this._openEditor(r.node)}>${t("edit")}</button>`}
      ${ignored
        ? html`<button class="small" @click=${() => this._unignore([r.key])}>${t("unignore")}</button>`
        : html`<select
            .value=${this._choice[r.key] ?? ""}
            @change=${(e: Event) => (this._choice = { ...this._choice, [r.key]: (e.target as HTMLSelectElement).value as Action })}
          >
            ${this._actions(r).map(([v, t]) => html`<option value=${v} ?selected=${(this._choice[r.key] ?? "") === v}>${t}</option>`)}
          </select>`}
    </div>`;
  }

  protected render(): TemplateResult {
    const t = this._t;
    const rep = this._report;
    if (!rep) return html`<div class="hint">${t("loading")}</div>`;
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
        <span class="chip err">${t("count_unsupported", { n: count("unsupported") })}</span>
        <span class="chip warn">${t("count_partial", { n: count("partial") })}</span>
        <span class="chip info">${t("count_superfluous", { n: count("superfluous") })}</span>
        <span class="meta">${t("checked_meta", {
          title: rep.title,
          version: rep.analysis?.app_version ?? "",
          time: rep.checked ? new Date(rep.checked).toLocaleString(t.lang) : "",
        })}</span>
        <span class="spacer"></span>
        <label><input type="checkbox" .checked=${this._showInfo} @change=${(e: Event) => (this._showInfo = (e.target as HTMLInputElement).checked)} /> ${t("show_notes")}</label>
        <button class="small" ?disabled=${this._busy} @click=${() => this._load(true)}>${t("recheck")}</button>
        <button class="primary" ?disabled=${this._busy || !pending} @click=${this._apply}>${pending ? t("apply_n", { n: pending }) : t("apply")}</button>
      </div>
      ${this._msg ? html`<div class="msg ${this._msg.kind}" @click=${() => (this._msg = undefined)}>${this._msg.text}</div>` : nothing}
      ${open.length
        ? views.map(
            (v) => html`<section class="group">
              <h3><span>${v}</span></h3>
              ${open.filter((r) => r.view === v).map((r) => this._row(r, false))}
            </section>`,
          )
        : html`<div class="msg ok">${t("no_findings")}</div>`}
      ${ignored.length
        ? html`<section class="group">
            <h3 class="toggle" @click=${() => (this._showIgnored = !this._showIgnored)}>${this._showIgnored ? "▾" : "▸"} ${t("ignored_n", { n: ignored.length })}</h3>
            ${this._showIgnored
              ? html`${ignored.map((r) => this._row(r, true))}
                  <button class="small" @click=${() => this._unignore(ignored.map((r) => r.key))}>${t("unignore_all")}</button>`
              : nothing}
          </section>`
        : nothing}
    `;
  }

  static styles = css`
    :host { display: block; max-width: 1000px; }
    .head { display: flex; flex-wrap: wrap; gap: 8px 12px; align-items: center; margin-bottom: 12px; position: sticky; top: 0; z-index: 1;
      background: var(--ha-card-background, var(--card-background-color, #1c1c1c)); padding: 12px 0; }
    .meta { color: var(--secondary-text-color); font-size: 15px; }
    .spacer { flex: 1; }
    .group { margin: 16px 0; }
    h3 { font-size: 17px; font-weight: 500; margin: 0 0 8px; display: flex; align-items: center; gap: 10px; }
    h3 > span { opacity: 0.85; }
    h3.toggle { cursor: pointer; }
    .row { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; padding: 12px 14px; border-radius: 10px; margin-bottom: 8px;
      background: var(--secondary-background-color, #2a2a2a); border: 1px solid var(--divider-color, #333); }
    .row.ignored { opacity: 0.55; }
    .txt { flex: 1; min-width: 0; }
    .lbl { font-size: 16px; font-weight: 500; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    .message { font-size: 15px; margin-top: 4px; }
    .hint2 { font-size: 14px; color: var(--secondary-text-color); margin-top: 4px; }
    .lbl { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; white-space: normal; }
    .place { font-weight: 400; opacity: 0.7; }
    .place::after { content: "›"; margin-left: 6px; }
    .kind { font-size: 13px; font-weight: 400; color: var(--secondary-text-color); border: 1px solid var(--divider-color, #444); border-radius: 6px; padding: 1px 6px; }
    .hid { --mdc-icon-size: 18px; opacity: 0.7; }
    .hidtxt { font-size: 13px; font-weight: 400; color: var(--secondary-text-color); cursor: help; display: inline-flex; align-items: center; gap: 2px; }
    .chip { font-size: 14px; font-weight: 500; padding: 4px 10px; border-radius: 14px; white-space: nowrap; color: #fff; }
    .chip.err { background: var(--error-color, #f44336); }
    .chip.warn { background: var(--warning-color, #ff9800); }
    .chip.info { background: var(--disabled-color, #757575); }
    .hint { color: var(--secondary-text-color); font-size: 16px; padding: 16px 0; }
    .msg { padding: 12px 14px; border-radius: 10px; margin: 8px 0; cursor: pointer; font-size: 15px; }
    .msg.error { background: rgba(244, 67, 54, 0.18); }
    .msg.ok { background: rgba(76, 175, 80, 0.18); }
    button, select {
      font: inherit; font-size: 15px; color: inherit; background: var(--secondary-background-color, #2a2a2a);
      border: 1px solid var(--divider-color, #444); border-radius: 10px; padding: 8px 14px; min-height: 40px; cursor: pointer;
    }
    button:disabled { opacity: 0.45; cursor: default; }
    button.primary { background: var(--primary-color, #03a9f4); color: var(--text-primary-color, #fff); border-color: transparent; }
    button.small { padding: 8px 12px; font-size: 15px; }
    label { font-size: 15px; }
  `;
}

if (!customElements.get("hapanel-checklist")) customElements.define("hapanel-checklist", HaPanelChecklist);
