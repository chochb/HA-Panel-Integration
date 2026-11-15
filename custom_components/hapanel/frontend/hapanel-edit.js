// HA Panel: öffnet beim Laden einer Dashboard-Seite den Karteneditor einer bestimmten Karte.
// Aufruf aus der Prüfliste: /<dashboard>/<ansicht>?edit=1&hapanel_edit=<ansicht>,<abschnitt>,<karte>
// (Masonry/Panel-Ansicht: <ansicht>,<karte>). Ohne den Parameter tut das Skript nichts.
(() => {
  const KEY = "hapanel_edit";
  const raw = new URLSearchParams(location.search).get(KEY);
  if (!raw) return;
  const path = raw.split(",").map((x) => parseInt(x, 10));
  if (path.some((n) => Number.isNaN(n))) return;

  const deepAll = (root, tag, out = [], depth = 0) => {
    if (!root || depth > 30) return out;
    const kids = [];
    if (root.shadowRoot) kids.push(root.shadowRoot);
    kids.push(...Array.from(root.children || []));
    for (const k of kids) {
      if (k.localName === tag) out.push(k);
      deepAll(k, tag, out, depth + 1);
    }
    return out;
  };

  const findCard = (root) => {
    if (path.length === 3) {
      const sec = deepAll(root, "hui-section").find((x) => (Array.isArray(x.path) ? x.path[x.path.length - 1] : x.index) === path[1]);
      const grid = sec ? deepAll(sec, "hui-grid-section")[0] : undefined;
      return grid && grid.cards ? grid.cards[path[2]] : undefined;
    }
    const view = deepAll(root, "hui-masonry-view")[0] || deepAll(root, "hui-panel-view")[0];
    return view && view.cards ? view.cards[path[1]] : undefined;
  };

  let tries = 0;
  let fired = 0;
  const timer = setInterval(() => {
    if (++tries > 160) return clearInterval(timer); // ~40 s
    try {
      const root = deepAll(document, "hui-root")[0];
      if (!root || !root.lovelace) return;
      if (!root.lovelace.editMode) {
        if (root.lovelace.setEditMode) root.lovelace.setEditMode(true);
        return;
      }
      if (deepAll(document, "hui-dialog-edit-card").length) return clearInterval(timer);
      const el = findCard(root);
      if (!el) return;
      // alle ~1 s erneut versuchen, bis der Dialog offen ist (HA rendert den Bearbeitungsrahmen verzögert)
      if (fired && tries % 4) return;
      fired++;
      const target = el.firstElementChild || el;
      if (target.scrollIntoView) target.scrollIntoView({ block: "center" });
      el.dispatchEvent(new CustomEvent("ll-edit-card", { detail: { path }, bubbles: true, composed: true }));
    } catch (e) {
      /* dann bleibt es beim Bearbeitungsmodus */
    }
  }, 250);
})();
