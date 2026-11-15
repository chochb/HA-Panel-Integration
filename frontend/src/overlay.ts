/*
 * Befund-Schicht über dem echten HA-Dashboard (iframe, gleicher Ursprung).
 *
 * Achtung: Hier wird in HAs interne Bausteine geschaut (hui-root, hui-section, hui-grid-section, hui-view-header …),
 * um Karten auf dem Bildschirm ihrer Stelle in der Konfiguration zuzuordnen. Das kann mit HA-Updates brechen.
 * Deshalb ist alles in try/catch gekapselt: Bricht die Zuordnung, fehlt nur die Schicht, das Dashboard läuft weiter.
 */

export type Level = "ok" | "superfluous" | "partial" | "unsupported";

export interface Mark {
  level: Level;
  /** wird beim Anwenden entfernt */
  removed: boolean;
  /** wird beim Anwenden durch eine Kachel ersetzt */
  replaced: boolean;
  /** Anzahl Hinweise (ohne „geht“) */
  count: number;
  label: string;
}

interface Box {
  where: string;
  el: Element;
}

const COLORS: Record<Level, string> = {
  ok: "#4caf50",
  partial: "#ff9800",
  superfluous: "#9e9e9e",
  unsupported: "#f44336",
};

/** Kind-Elemente einschließlich Shadow-DOM in Dokumentreihenfolge durchsuchen (begrenzte Tiefe). */
function deepFind(root: ParentNode, tag: string, out: Element[] = [], depth = 0): Element[] {
  if (depth > 40) return out;
  const kids = root instanceof Element && root.shadowRoot ? [root.shadowRoot, ...Array.from(root.children)] : Array.from((root as ParentNode).children ?? []);
  for (const k of kids) {
    if (k instanceof Element && k.localName === tag) out.push(k);
    else deepFind(k as ParentNode, tag, out, depth + 1);
  }
  return out;
}

function first(root: ParentNode, tag: string): Element | undefined {
  return deepFind(root, tag)[0];
}

/** Sichtbares Rechteck; Elemente mit display: contents liefern 0 – dann Eltern bzw. erstes Kind. */
function rectOf(el: Element): DOMRect | undefined {
  let r = el.getBoundingClientRect();
  if (r.width < 2 || r.height < 2) {
    const alt = (el.firstElementChild as Element | null) ?? (el.shadowRoot?.firstElementChild as Element | null);
    if (alt) r = alt.getBoundingClientRect();
  }
  if (r.width < 2 || r.height < 2) {
    const p = el.parentElement;
    if (p && p.childElementCount === 1) r = p.getBoundingClientRect();
  }
  return r.width >= 2 && r.height >= 2 ? r : undefined;
}

export class DashboardOverlay {
  private frame: HTMLIFrameElement;
  private marks = new Map<string, Mark>();
  private boxes: Box[] = [];
  private layer?: HTMLDivElement;
  private timer?: number;
  private raf = 0;
  private lastView = -1;
  private failed = false;
  private lastEdit?: boolean;
  selected?: string;

  constructor(
    frame: HTMLIFrameElement,
    private onPick: (where: string) => void,
    private onView: (view: number) => void,
    private onStatus: (ok: boolean, text?: string) => void,
    private onEdit: (edit: boolean) => void = () => undefined,
  ) {
    this.frame = frame;
  }

  start(): void {
    this.stop();
    this.timer = window.setInterval(() => this.scan(), 800);
    this.frame.addEventListener("load", this.onLoad);
  }

  stop(): void {
    if (this.timer) clearInterval(this.timer);
    this.timer = undefined;
    this.frame.removeEventListener("load", this.onLoad);
    this.layer?.remove();
    this.layer = undefined;
  }

  /** Kleinste Karte/Badge unter dem Punkt (iframe-Koordinaten). */
  hit(x: number, y: number): string | undefined {
    let best: { where: string; area: number } | undefined;
    for (const b of this.boxes) {
      const r = rectOf(b.el);
      if (!r || x < r.left || x > r.right || y < r.top || y > r.bottom) continue;
      const area = r.width * r.height;
      if (!best || area < best.area) best = { where: b.where, area };
    }
    return best?.where;
  }

  /** Scrollen am Punkt an das passende scrollbare Element weitergeben (sonst an das Dokument). */
  scroll(x: number, y: number, dx: number, dy: number): void {
    try {
      const doc = this.frame.contentDocument;
      const win = this.frame.contentWindow;
      if (!doc || !win) return;
      let el: Element | null = doc.elementFromPoint(x, y);
      while (el?.shadowRoot) {
        const inner = el.shadowRoot.elementFromPoint(x, y);
        if (!inner || inner === el) break;
        el = inner;
      }
      let rx = dx, ry = dy;
      while (el && (rx || ry)) {
        const cs = win.getComputedStyle(el);
        const canY = ry && el.scrollHeight > el.clientHeight + 1 && /auto|scroll|overlay/.test(cs.overflowY);
        const canX = rx && el.scrollWidth > el.clientWidth + 1 && /auto|scroll|overlay/.test(cs.overflowX);
        if (canY || canX) {
          const bx = el.scrollLeft, by = el.scrollTop;
          el.scrollBy(canX ? rx : 0, canY ? ry : 0);
          if (el.scrollLeft !== bx) rx = 0;
          if (el.scrollTop !== by) ry = 0;
        }
        el = el.parentElement ?? ((el.getRootNode() as ShadowRoot).host ?? null);
      }
      if (rx || ry) win.scrollBy(rx, ry);
    } catch {
      /* Schicht ist optional */
    }
  }

  setMarks(marks: Map<string, Mark>): void {
    this.marks = marks;
    this.draw();
  }

  private onLoad = (): void => {
    this.layer = undefined;
    const doc = this.frame.contentDocument;
    if (!doc) return;
    const req = (): void => {
      if (!this.raf) this.raf = requestAnimationFrame(() => {
        this.raf = 0;
        this.draw();
      });
    };
    doc.addEventListener("scroll", req, { capture: true, passive: true });
    this.frame.contentWindow?.addEventListener("resize", req);
  };



  /** Karten/Badges der aktuellen Ansicht im HA-DOM suchen und ihrer Konfigurationsstelle zuordnen. */
  private scan(): void {
    try {
      const doc = this.frame.contentDocument;
      if (!doc?.body) return;
      const root = first(doc, "hui-root") as (Element & { _curView?: number | string }) | undefined;
      if (!root) {
        this.boxes = [];
        this.draw();
        return;
      }
      const edit = !!(root as Element & { lovelace?: { editMode?: boolean } }).lovelace?.editMode;
      if (edit !== this.lastEdit) {
        this.lastEdit = edit;
        this.onEdit(edit);
      }
      const v = typeof root._curView === "number" ? root._curView : 0;
      if (v !== this.lastView) {
        this.lastView = v;
        this.onView(v);
      }
      const boxes: Box[] = [];
      const base = `views[${v}]`;
      // Abschnitte: hui-section.path = [Ansicht, Abschnitt]; hui-grid-section.cards = hui-card in Konfigurationsreihenfolge
      const sections = deepFind(root, "hui-section") as (Element & { path?: number[]; index?: number })[];
      sections.forEach((sec, order) => {
        const s = Array.isArray(sec.path) ? sec.path[sec.path.length - 1] : typeof sec.index === "number" ? sec.index : order;
        if (typeof s !== "number") return;
        const grid = first(sec, "hui-grid-section") as (Element & { cards?: Element[] }) | undefined;
        (grid?.cards ?? []).forEach((c, i) => boxes.push({ where: `${base}.sections[${s}].cards[${i}]`, el: c }));
      });
      // Kopfzeile: Karte und Badges
      const header = first(root, "hui-view-header") as (Element & { card?: Element; badges?: Element[] }) | undefined;
      if (header?.card) boxes.push({ where: `${base}.header.card`, el: header.card });
      const badgeEls = header?.badges ?? (first(root, "hui-view-badges") as (Element & { badges?: Element[] }) | undefined)?.badges ?? [];
      badgeEls.forEach((b, i) => boxes.push({ where: `${base}.badges[${i}]`, el: b }));
      // Ansichten ohne Abschnitte (masonry/panel): Karten direkt an der Ansicht
      if (!boxes.length) {
        const view = (first(root, "hui-masonry-view") ?? first(root, "hui-panel-view")) as (Element & { cards?: Element[] }) | undefined;
        (view?.cards ?? []).forEach((c, i) => boxes.push({ where: `${base}.cards[${i}]`, el: c }));
      }
      this.boxes = boxes;
      if (this.failed) {
        this.failed = false;
        this.onStatus(true);
      }
      this.draw();
    } catch (e) {
      if (!this.failed) {
        this.failed = true;
        this.onStatus(false, `Befund-Schicht nicht verfügbar (${String(e)}). Das Dashboard bleibt bedienbar.`);
      }
    }
  }

  private ensureLayer(doc: Document): HTMLDivElement {
    if (this.layer && this.layer.isConnected) return this.layer;
    const l = doc.createElement("div");
    l.id = "hapanel-overlay";
    l.style.cssText = "position:fixed;inset:0;pointer-events:none;z-index:6;";
    doc.body.appendChild(l);
    this.layer = l;
    return l;
  }

  /** Rahmen und Marken neu zeichnen (bei Scrollen, Größenänderung, neuen Befunden). */
  draw(): void {
    try {
      const doc = this.frame.contentDocument;
      if (!doc?.body) return;
      const layer = this.ensureLayer(doc);
      const parts: string[] = [];
      for (const b of this.boxes) {
        const m = this.marks.get(b.where);
        if (!m) continue;
        const r = rectOf(b.el);
        if (!r) continue;
        const col = COLORS[m.level];
        const sel = this.selected === b.where;
        const width = m.level === "ok" ? 1 : 2;
        const style = m.replaced ? "dashed" : "solid";
        const hatch = m.removed
          ? "background:repeating-linear-gradient(135deg,rgba(244,67,54,.18) 0 8px,transparent 8px 16px);"
          : "";
        const glow = sel ? "box-shadow:0 0 0 3px rgba(3,169,244,.8);" : "";
        parts.push(
          `<div style="position:fixed;left:${r.left - 2}px;top:${r.top - 2}px;width:${r.width + 4}px;height:${r.height + 4}px;` +
            `border:${width}px ${style} ${col};border-radius:14px;box-sizing:border-box;${hatch}${glow}${m.level === "ok" ? "opacity:.45;" : ""}"></div>`,
        );
        if (m.level !== "ok" || m.removed || m.replaced) {
          const txt = m.replaced ? "→ Kachel" : m.removed ? "entfällt" : String(m.count || "");
          parts.push(
            `<button data-where="${b.where}" title="${m.label.replace(/"/g, "&quot;")}" style="position:fixed;left:${r.left + 6}px;top:${r.top + 4}px;` +
              `pointer-events:auto;cursor:pointer;border:none;border-radius:10px;padding:2px 8px;font:600 11px sans-serif;` +
              `color:#fff;background:${col};box-shadow:0 1px 3px rgba(0,0,0,.4);">● ${txt}</button>`,
          );
        }
      }
      layer.innerHTML = parts.join("");
      layer.querySelectorAll("button[data-where]").forEach((el) =>
        el.addEventListener("click", (e) => {
          e.stopPropagation();
          e.preventDefault();
          this.onPick((el as HTMLElement).dataset.where ?? "");
        }),
      );
    } catch {
      /* Schicht ist optional */
    }
  }
}
