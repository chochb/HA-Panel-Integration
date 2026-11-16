// HA Panel: Fremdsymbole (ios:, phu:, fa…) für die Wanddisplays auflösen.
// Läuft auf jeder HA-Seite (frontend.add_extra_js_url), arbeitet aber nur für Admins:
// fragt die Integration nach fehlenden Symbolen, holt deren Pfade über die im Browser
// geladenen Symbolsätze (window.customIcons / window.customIconsets) und speichert sie.
(() => {
  if (window.__hapanelIcons) return;
  window.__hapanelIcons = true;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  async function hassReady() {
    for (let i = 0; i < 120; i++) {
      const h = document.querySelector("home-assistant")?.hass;
      if (h?.connection && h.user) return h;
      await sleep(1000);
    }
    return null;
  }

  async function resolve(name) {
    const i = name.indexOf(":");
    const set = name.slice(0, i);
    const icon = name.slice(i + 1);
    // Symbolsätze registrieren sich teils erst nach dem Laden ihrer Module
    for (let t = 0; t < 20; t++) {
      try {
        let r = null;
        if (window.customIcons?.[set]?.getIcon) r = await window.customIcons[set].getIcon(icon);
        else if (typeof window.customIconsets?.[set] === "function") r = await window.customIconsets[set](icon);
        if (r) {
          const path = r.path || Object.values(r.paths || {}).filter((p) => typeof p === "string").join(" ");
          return path ? { viewBox: String(r.viewBox || "0 0 24 24"), path } : null;
        }
      } catch {
        return null;
      }
      await sleep(1500);
    }
    return null;
  }

  let busy = false;
  async function sync(hass, names) {
    if (busy) return;
    busy = true;
    try {
      const missing = names ?? (await hass.callWS({ type: "hapanel/icons/missing" })).missing;
      if (!missing?.length) return;
      const icons = {};
      for (const n of missing) {
        const r = await resolve(n);
        if (r) icons[n] = r;
      }
      if (Object.keys(icons).length) {
        const res = await hass.callWS({ type: "hapanel/icons/store", icons });
        console.info(`HA Panel: ${res.stored} Symbol(e) an die Wanddisplays übertragen`, Object.keys(icons));
      }
      const left = missing.filter((n) => !icons[n]);
      if (left.length) console.warn("HA Panel: Symbole nicht auflösbar (Satz in HA nicht geladen?)", left);
    } catch {
      // Integration nicht geladen o. Ä. – still bleiben
    } finally {
      busy = false;
    }
  }

  (async () => {
    const hass = await hassReady();
    if (!hass?.user?.is_admin) return;
    await sleep(3000);
    await sync(hass);
    try {
      await hass.connection.subscribeEvents((ev) => sync(hass, ev.data?.icons), "hapanel_icons_missing");
    } catch {
      /* ohne Abo: beim nächsten Seitenaufruf */
    }
  })();
})();
