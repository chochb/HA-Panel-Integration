// Reiter „Dashboard-Builder“ der Seitenleiste HA Panel (ab 0.60.0, Beta).
// Erzeugt ein Dashboard aus Etagen, Bereichen und Geräten (Regeln angelehnt an HausPanel, MIT).
// Nutzt die Bausteine des Panels (p._el, p._card, p._switch …); Zustand liegt in p._b.

const TILES = [["standard", "Standard-Karten", null], ["mushroom", "Mushroom", "mushroom"], ["bubble", "Bubble Card", "bubble"]];
const ROOMS = [["subview", "Eigene Seite je Raum", null], ["bubble", "Bubble-Pop-up je Raum", "bubble"]];
const FLAGS = [
  ["notices", "Hinweise und Zähler", "Legt je Raum „Fenster offen, Heizung an“ und „Lüften“ (CO₂ ab 1400 ppm oder Feuchte ab 70 %) sowie die Zähler Lichter an, Offen und Wartung als Entitäten an. Sie stehen auch für Automationen bereit."],
  ["security", "Seite Sicherheit", "Offene Türen und Fenster, Schlösser, Alarm, Melder, Kameras"],
  ["transport", "Abfahrten (ÖPNV)", "Abfahrten aus berlin_transport (VBB/BVG) und ähnlichen Integrationen; mit installierter berlin-transport-card in deren Darstellung"],
  ["weather", "Wetter", null],
  ["persons", "Personen", null],
];

function list(v) { return Array.isArray(v) ? v.join(", ") : (v || ""); }

export async function loadBuilder(p) {
  try {
    p._b.info = await p._hass.callWS({ type: "hapanel/builder/get" });
    p._b.draft = JSON.parse(JSON.stringify(p._b.info.settings));
  } catch (e) { p._b.msg = `Fehler: ${e.message || e}`; }
  p._render();
}

async function save(p) {
  const info = await p._hass.callWS({ type: "hapanel/builder/save", settings: p._b.draft });
  p._b.info = info;
  p._b.draft = JSON.parse(JSON.stringify(info.settings));
  p._b.dirty = false;
}

async function run(p, label, fn) {
  p._b.busy = label; p._b.msg = ""; p._render();
  try { await fn(); } catch (e) { p._b.msg = `Fehler: ${e.message || e}`; }
  p._b.busy = null; p._render();
}

async function generate(p, force = false) {
  const b = p._b;
  if (b.dirty) await save(p);
  if (!b.info.dashboard_exists) {
    const s = b.info.settings;
    await p._hass.callWS({ type: "lovelace/dashboards/create", url_path: s.url_path, title: s.title || (b.info.lang?.startsWith("de") ? "Zuhause" : "Home"),
      icon: "mdi:home-automation", show_in_sidebar: true, require_admin: false, mode: "storage" });
  }
  try {
    const res = await p._hass.callWS({ type: "hapanel/builder/generate", force });
    b.info = res.info;
    b.result = res;
    b.msg = `Dashboard „${res.url_path}“ erzeugt: ${res.views} Seiten.`;
  } catch (e) {
    if (e.code === "builder_foreign_dashboard" && !force
        && window.confirm(`Das Dashboard „${b.info.settings.url_path}“ stammt nicht vom Builder und ist nicht leer. Trotzdem überschreiben? Die bisherige Fassung wird gesichert.`)) {
      return generate(p, true);
    }
    throw e;
  }
}

function set(p, key, value) { p._b.draft[key] = value; p._b.dirty = true; p._render(); }

function row(p, label, sec, control) {
  return p._el("div", { class: "row" }, p._el("label", {}, label, sec ? p._el("span", { class: "sec" }, sec) : null), control);
}

function select(p, key, options, res) {
  const d = p._b.draft;
  return p._el("select", { onchange: (ev) => set(p, key, ev.target.value) },
    options.map(([v, l, need]) => p._el("option", { value: v, selected: d[key] === v, disabled: need && !res.includes(need) },
      need && !res.includes(need) ? `${l} (nicht installiert)` : l)));
}

function sw(p, checked, onchange) {
  return p._el("input", { type: "checkbox", class: "sw", checked, onchange: (ev) => onchange(ev.target.checked) });
}

function text(p, key, placeholder) {
  return p._el("input", { type: "text", value: list(p._b.draft[key]), placeholder, style: "flex: 1 1 240px",
    onchange: (ev) => { p._b.draft[key] = ev.target.value.split(",").map((x) => x.trim()).filter(Boolean); p._b.dirty = true; } });
}

function settingsCard(p) {
  const b = p._b, d = b.draft, res = b.info.resources || [];
  const kids = [
    row(p, "Adresse", "URL des Dashboards, mit Bindestrich (z. B. hapanel-home)",
      p._el("input", { type: "text", value: d.url_path, style: "width: 200px", onchange: (ev) => { d.url_path = ev.target.value.trim(); b.dirty = true; } })),
    row(p, "Titel", "Leer: „Zuhause“", p._el("input", { type: "text", value: d.title, style: "width: 200px",
      onchange: (ev) => { d.title = ev.target.value; b.dirty = true; } })),
    row(p, "Kacheln", "Mushroom und Bubble nur, wenn sie installiert sind", select(p, "tiles", TILES, res)),
    row(p, "Räume", null, select(p, "rooms", ROOMS, res)),
    ...FLAGS.map(([k, l, help]) => row(p, l, help, sw(p, !!d[k], (v) => set(p, k, v)))),
  ];
  return p._card("Dashboard-Builder", "Erzeugt ein Dashboard aus Etagen, Bereichen und Geräten (Beta). Regeln angelehnt an HausPanel.", ...kids);
}

function hideCard(p) {
  const b = p._b, d = b.draft, info = b.info;
  const floors = info.floors || [];
  const areas = info.areas || [];
  const toggle = (key, id, show) => set(p, key, show ? d[key].filter((x) => x !== id) : [...d[key], id]);
  const kids = [];
  if (floors.length) {
    kids.push(p._el("h3", {}, "Etagen"));
    for (const f of floors) kids.push(row(p, f.name, null, sw(p, !d.hidden_floors.includes(f.floor_id), (v) => toggle("hidden_floors", f.floor_id, v))));
  }
  kids.push(p._el("h3", {}, "Bereiche"));
  for (const a of areas) kids.push(row(p, a.name, null, sw(p, !d.hidden_areas.includes(a.area_id), (v) => toggle("hidden_areas", a.area_id, v))));
  kids.push(p._el("h3", {}, "Weitere"));
  kids.push(row(p, "Integrationen", `Kommagetrennt, z. B. ${(info.platforms || []).slice(0, 3).join(", ")}`, text(p, "hidden_platforms", "")));
  kids.push(row(p, "Wörter", "Entitäten, deren ID oder Name eines davon enthält", text(p, "hidden_text", "z. B. akku, test")));
  kids.push(row(p, "Entitäten", "Kommagetrennte Entitäts-IDs", text(p, "hidden_entities", "light.xyz, switch.abc")));
  return p._card("Ausblenden", "Ausgeblendetes erscheint beim nächsten Erzeugen nicht mehr.", ...kids);
}

function previewCard(p) {
  const b = p._b, sum = b.info.summary || {};
  const kids = [];
  for (const f of sum.floors || []) {
    kids.push(p._el("h3", {}, f.name));
    kids.push(p._el("div", { class: "state" }, f.rooms.map((r) => p._el("span", { class: "chip" }, `${r.name} · ${r.tiles}`))));
  }
  const extra = [];
  if (sum.transport?.length) extra.push(`${sum.transport.length} Abfahrtsanzeigen`);
  if (sum.scenes) extra.push(`${sum.scenes} Szenen`);
  if (sum.persons) extra.push(`${sum.persons} Personen`);
  if (sum.weather) extra.push("Wetter");
  if (extra.length) kids.push(p._el("div", { class: "muted" }, extra.join(" · ")));
  const chk = b.result?.check;
  if (chk) {
    const s = chk.summary || {};
    kids.push(p._el("div", { class: chk.findings.length ? "warn" : "ok" },
      chk.findings.length ? `Prüfung: ${chk.findings.length} Befunde` : `Prüfung: alle ${s.cards ?? ""} Karten darstellbar`));
    for (const f of chk.findings.slice(0, 10)) kids.push(p._el("div", { class: "muted" }, `${f.where}: ${f.message}`));
  }
  const url = b.info.settings.url_path;
  kids.push(p._el("div", { class: "actions" },
    p._el("button", { class: "b", disabled: !!b.busy, onclick: () => run(p, "gen", () => generate(p)) },
      b.busy === "gen" ? "Erzeuge …" : (b.info.generated ? "Neu erzeugen" : "Dashboard erzeugen")),
    b.dirty ? p._el("button", { class: "t", disabled: !!b.busy, onclick: () => run(p, "save", () => save(p)) }, "Speichern") : null,
    b.info.dashboard_exists ? p._el("a", { class: "t", href: `/${url}/home`, style: "text-decoration:none" }, p._el("button", { class: "t" }, "Öffnen")) : null,
    b.info.backups ? p._el("button", { class: "t", disabled: !!b.busy, onclick: () => run(p, "restore", async () => {
      const r = await p._hass.callWS({ type: "hapanel/builder/restore" }); b.info = r.info; b.msg = "Vorige Fassung wiederhergestellt.";
    }) }, "Vorige Fassung") : null));
  if (b.msg) kids.push(p._el("div", { class: b.msg.startsWith("Fehler") ? "err" : "ok" }, b.msg));
  return p._card("Vorschau", "Räume mit Anzahl Kacheln. Erzeugen überschreibt nur das Builder-Dashboard; die vorige Fassung bleibt erhalten.", ...kids);
}

export function builderView(p) {
  const b = p._b;
  if (!b.info) {
    if (!b.loading) { b.loading = true; loadBuilder(p).finally(() => { b.loading = false; }); }
    return [p._card("Dashboard-Builder", null, p._el("div", { class: "muted" }, b.msg || "Lädt …"))];
  }
  return [p._el("div", { class: "col" }, settingsCard(p), previewCard(p)), p._el("div", { class: "col" }, hideCard(p))];
}
