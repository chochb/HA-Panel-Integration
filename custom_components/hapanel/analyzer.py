"""Prüft eine Lovelace-Konfiguration gegen die Fähigkeiten von HA Panel.

Reines Python ohne Home-Assistant-Abhängigkeit, damit es ohne HA testbar ist.
Ergebnis ist ein Baum (Ansichten → Abschnitte → Karten) mit Befunden je Knoten.
Ein Befund mit ``target`` lässt sich entfernen; ``apply_removals`` erzeugt daraus
die bereinigte Konfiguration.
"""

from __future__ import annotations

import copy

import json
from pathlib import Path
from typing import Any

OK = "ok"
SUPERFLUOUS = "superfluous"
PARTIAL = "partial"
UNSUPPORTED = "unsupported"

_RANK = {OK: 0, SUPERFLUOUS: 1, PARTIAL: 2, UNSUPPORTED: 3}

PathT = list  # Liste aus str (Schlüssel) und int (Listenindex)

_CAPS_FILE = Path(__file__).with_name("capabilities.json")


def load_capabilities(path: Path | None = None) -> dict[str, Any]:
    """Fähigkeitsliste der App laden."""
    return json.loads((path or _CAPS_FILE).read_text(encoding="utf-8"))


def path_str(path: PathT) -> str:
    """Pfad lesbar machen, z. B. views[0].sections[1].cards[2].icon."""
    out = ""
    for p in path:
        out += f"[{p}]" if isinstance(p, int) else (f".{p}" if out else p)
    return out or "(Dashboard)"


def worst(*levels: str) -> str:
    return max(levels, key=lambda lv: _RANK[lv]) if levels else OK


class _Node:
    def __init__(self, kind: str, path: PathT, label: str) -> None:
        self.kind = kind
        self.path = path
        self.label = label
        self.findings: list[dict[str, Any]] = []
        self.children: list[_Node] = []

    def add(
        self,
        level: str,
        message: str,
        target: PathT | None = None,
        default: bool = True,
        replacement: dict[str, Any] | None = None,
        hint: str | None = None,
    ) -> None:
        finding = {
            "level": level,
            "message": message,
            "target": target,
            "where": path_str(target) if target is not None else path_str(self.path),
            "default": bool(target is not None and default),
        }
        if replacement is not None:
            finding["replacement"] = replacement
        if hint:
            finding["hint"] = hint
        self.findings.append(finding)

    @property
    def level(self) -> str:
        return worst(OK, *(f["level"] for f in self.findings), *(c.level for c in self.children))

    def as_dict(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "path": self.path,
            "where": path_str(self.path),
            "label": self.label,
            "level": self.level,
            "findings": self.findings,
            "children": [c.as_dict() for c in self.children],
        }


_ACT = {"tap_action": "Tippen", "hold_action": "Gedrückthalten", "double_tap_action": "Doppeltippen"}


def act_name(key: Any) -> str:
    """tap_action → „Tippen“, icon_tap_action → „Tippen aufs Symbol“ usw."""
    key = str(key)
    for k, v in _ACT.items():
        if key == k:
            return v
        if key.endswith("_" + k):
            return f"{v} ({key[: -len(k) - 1]})".replace("(icon)", "aufs Symbol").replace("(button)", "auf den Button")
    return key


HINT_REMOVE = "Entfernen räumt die Konfiguration auf, am Aussehen ändert sich nichts."
HINT_MDI = "Für gleiches Aussehen in HA und auf dem Display ein mdi:-Symbol wählen."


class Analyzer:
    """Ein Durchlauf über eine Dashboard-Konfiguration."""

    def __init__(
        self, caps: dict[str, Any], config: dict[str, Any], url_path: str | None, known_icons: set[str] | None = None
    ) -> None:
        self.caps = caps
        # Fremdsymbole (ios:, phu: …), deren Pfade schon in der Integration liegen und die die App zeichnet
        self.known_icons = known_icons or set()
        self.config = config if isinstance(config, dict) else {}
        self.url_path = url_path
        views = self.config.get("views")
        # Originalindizes behalten, damit Pfade zur gespeicherten Konfiguration passen
        self.views: list[Any] = views if isinstance(views, list) else []
        self.view_hashes: list[set[str]] = [
            self._collect_hashes(v) if isinstance(v, dict) else set() for v in self.views
        ]
        self.cards_total = 0
        self.cards_by_level = {OK: 0, SUPERFLUOUS: 0, PARTIAL: 0, UNSUPPORTED: 0}
        self._view_idx = 0

    # ------------------------------------------------------------------ Hilfen

    @staticmethod
    def _collect_hashes(view: dict[str, Any]) -> set[str]:
        found: set[str] = set()

        def walk(obj: Any) -> None:
            if isinstance(obj, dict):
                if obj.get("type") == "custom:bubble-card" and obj.get("card_type") == "pop-up":
                    h = obj.get("hash")
                    if isinstance(h, str):
                        found.add(h)
                for v in obj.values():
                    walk(v)
            elif isinstance(obj, list):
                for v in obj:
                    walk(v)

        walk(view)
        return found

    def _keys(
        self,
        node: _Node,
        obj: dict[str, Any],
        path: PathT,
        keys: list[str],
        superfluous: list[str] | None = None,
        partial: dict[str, str] | None = None,
        what: str = "Option",
    ) -> list[str]:
        """Schlüssel prüfen; liefert die unterstützten Schlüssel zur weiteren Prüfung."""
        superfluous = superfluous or []
        partial = partial or {}
        good: list[str] = []
        for key in obj:
            if key in keys:
                good.append(key)
            elif key in partial:
                node.add(PARTIAL, partial[key])
            elif key in superfluous:
                node.add(SUPERFLUOUS, f"{what} „{key}“ hat auf dem Display keine Wirkung", path + [key], hint=HINT_REMOVE)
            else:
                node.add(
                    UNSUPPORTED,
                    f"{what} „{key}“ kennt das Display nicht – es zeigt das Element ohne diese Einstellung",
                    path + [key],
                    hint="Wenn die Einstellung auf dem Display wichtig ist: anders lösen; sonst entfernen.",
                )
        return good

    def _value(self, node: _Node, key: str, value: Any, rule: dict[str, Any], path: PathT) -> None:
        if "items" in rule:
            if isinstance(value, list):
                for i, item in enumerate(value):
                    if item not in rule["items"]:
                        node.add(PARTIAL, f"„{key}“ enthält „{item}“: {rule.get('message', 'fehlt auf dem Display')}", path + [i])
            return
        if value in rule.get("allowed", []):
            return
        if value in rule.get("partial", []):
            node.add(PARTIAL, f"„{key}: {value}“: {rule.get('message', 'stellt das Display nur teilweise dar')}")
            return
        node.add(UNSUPPORTED, f"Wert „{value}“ für „{key}“ kennt das Display nicht – es nimmt die Standardeinstellung", path)

    @staticmethod
    def _label(card: dict[str, Any]) -> str:
        typ = str(card.get("type", "?"))
        if typ == "custom:bubble-card":
            typ = f"bubble-card ({card.get('card_type') or 'button'})"
        for key in ("name", "heading", "primary", "entity", "hash", "text"):
            val = card.get(key)
            if isinstance(val, str) and val.strip():
                return f"{typ} · {val.strip()}"
        return typ

    # --------------------------------------------------------------- Prüfungen

    def _icon(self, node: _Node, value: Any, path: PathT) -> None:
        if not isinstance(value, str):
            return
        if value == "":
            node.add(SUPERFLUOUS, "Leeres Symbol-Feld hat keine Wirkung", path, hint=HINT_REMOVE)
        elif "{" in value:
            return  # Vorlage (mushroom-template), wird live gerendert
        elif not value.startswith("mdi:") and value not in self.known_icons:
            prefix = value.split(":", 1)[0]
            node.add(
                PARTIAL,
                f"Symbol „{value}“ (Satz „{prefix}:“) ist noch nicht ans Display übertragen – es zeigt vorerst ein ähnliches Standardsymbol",
                hint=(
                    "Wird automatisch übernommen, sobald Home Assistant in einem Browser mit Admin-Konto geöffnet ist "
                    "(z. B. die Seite Wanddisplays). Bleibt der Hinweis, lädt HA den Symbolsatz nicht – oder ein mdi:-Symbol wählen."
                ),
            )

    def _action(self, node: _Node, action: Any, path: PathT) -> None:
        if not isinstance(action, dict):
            return
        spec = self.caps["actions"]
        name = action.get("action")
        if name is not None and name not in spec["supported"]:
            node.add(
                UNSUPPORTED,
                f"{act_name(path[-1])}: Aktion „{name}“ kann das Display nicht ausführen – es passiert nichts",
                path,
                default=False,
                hint="Entfernen macht daraus die Standardaktion – das ändert das Verhalten auch in HA.",
            )
            return
        self._keys(node, action, path, spec["keys"], what=f"{act_name(path[-1])}: Option")
        if name == "navigate":
            self._navigation(node, action.get("navigation_path"), path)
        conf = action.get("confirmation")
        if isinstance(conf, dict):
            self._keys(node, conf, path + ["confirmation"], ["title", "text"], what="Bestätigung: Option")

    def _navigation(self, node: _Node, target: Any, path: PathT) -> None:
        if not isinstance(target, str) or not target:
            node.add(UNSUPPORTED, f"{act_name(path[-1])}: Navigation ohne Ziel – es passiert nichts", path, default=False)
            return
        if target.startswith("#"):
            if target in self.view_hashes[self._view_idx]:
                return
            if any(target in h for h in self.view_hashes):
                node.add(
                    PARTIAL,
                    f"{act_name(path[-1])} öffnet das Pop-up {target} aus einer anderen Ansicht – auf dem Display klappt das nur, wenn jene Ansicht vorher offen war",
                    hint="Pop-up in diese Ansicht verschieben.",
                )
            else:
                node.add(UNSUPPORTED, f"{act_name(path[-1])} öffnet das Pop-up {target}, das es im Dashboard nicht gibt – es passiert nichts", path, default=False)
            return
        parts = target.strip("/").split("/")
        if self.url_path is None or parts[0] != self.url_path:
            node.add(
                UNSUPPORTED,
                f"{act_name(path[-1])} führt nach „{target}“ außerhalb des Dashboards – das Display bleibt, wo es ist",
                path,
                default=False,
                hint="Das Display zeigt nur sein zugewiesenes Dashboard.",
            )
            return
        if len(parts) < 2 or parts[1] == "":
            return
        key = parts[1]
        if key.isdigit():
            ok = int(key) < len(self.views)
        else:
            ok = any(isinstance(v, dict) and v.get("path") == key for v in self.views)
        if not ok:
            node.add(UNSUPPORTED, f"{act_name(path[-1])} führt zur Ansicht „{key}“, die es nicht gibt – es passiert nichts", path, default=False)

    def _conditions(self, node: _Node, conds: Any, path: PathT) -> None:
        if not isinstance(conds, list):
            return
        spec = self.caps["conditions"]
        for i, cond in enumerate(conds):
            if not isinstance(cond, dict):
                continue
            cpath = path + [i]
            ctype = cond.get("condition")
            if ctype is None and "" in spec and ("entity" in cond or "entity_id" in cond):
                # altes Format (entity + state/state_not), ab App 0.17 als Zustandsbedingung ausgewertet
                self._keys(node, cond, cpath, spec[""], what="Bedingung: Option")
                continue
            if ctype is None:
                node.add(
                    PARTIAL,
                    "Sichtbarkeitsbedingung im alten Format wertet das Display nicht aus – das Element ist dort immer sichtbar",
                    hint="Im HA-Editor neu anlegen, dann wird sie im aktuellen Format gespeichert.",
                )
                continue
            if ctype not in spec:
                node.add(UNSUPPORTED, f"Sichtbarkeitsbedingung „{ctype}“ wertet das Display nicht aus – sie wird übergangen", cpath, default=False)
                continue
            self._keys(node, cond, cpath, spec[ctype], what=f"Bedingung „{ctype}“: Option")
            if ctype in ("and", "or", "not"):
                self._conditions(node, cond.get("conditions"), cpath + ["conditions"])

    def _features(self, node: _Node, features: Any, path: PathT) -> None:
        if not isinstance(features, list):
            return
        spec = self.caps["features"]
        for i, feat in enumerate(features):
            if not isinstance(feat, dict):
                continue
            ftype = feat.get("type")
            if ftype not in spec:
                node.add(UNSUPPORTED, f"Kachelfunktion „{ftype}“ fehlt auf dem Display", path + [i])
                continue
            self._keys(node, feat, path + [i], ["type", *spec[ftype]], what=f"Kachelfunktion „{ftype}“: Option")

    def _grid_options(self, node: _Node, go: Any, path: PathT) -> None:
        if isinstance(go, dict):
            spec = self.caps["grid_options"]
            self._keys(node, go, path, spec["keys"], spec["superfluous"], what="Größe (grid_options): Option")

    def _image(self, node: _Node, image: Any, path: PathT) -> None:
        if isinstance(image, dict):
            spec = self.caps["image"]
            self._keys(node, image, path, spec["keys"], spec["superfluous"], what="Bild: Option")

    def _sub_buttons(self, node: _Node, sub: Any, path: PathT) -> None:
        spec = self.caps["bubble"]["sub_button"]
        items: list[tuple[PathT, Any]] = []
        if isinstance(sub, list):
            items = [(path + [i], b) for i, b in enumerate(sub)]
        elif isinstance(sub, dict):
            for key, val in sub.items():
                if key == "main" and isinstance(val, list):
                    items = [(path + ["main", i], b) for i, b in enumerate(val)]
                else:
                    node.add(UNSUPPORTED, f"Sub-Buttons im Bereich „{key}“ zeigt das Display nicht", path + [key])
        for bpath, btn in items:
            if not isinstance(btn, dict):
                continue
            good = self._keys(node, btn, bpath, spec["keys"], what="Sub-Button: Option")
            self._common_values(node, btn, bpath, good)

    NAME_PARTS = ("entity", "device", "area", "text")

    def _name(self, node: _Node, val: Any) -> None:
        """Name als Objekt/Liste (HA 2025.x): die App setzt Entitäts-, Geräte-, Bereichsnamen und Text zusammen."""
        parts = val if isinstance(val, list) else [val]
        bad = [p.get("type") if isinstance(p, dict) else type(p).__name__ for p in parts
               if not (isinstance(p, dict) and p.get("type") in self.NAME_PARTS)]
        if bad:
            node.add(PARTIAL, f"Namensteil „{', '.join(map(str, bad))}“ kennt das Display nicht – es zeigt stattdessen den Anzeigenamen")

    def _common_values(self, node: _Node, obj: dict[str, Any], path: PathT, good: list[str]) -> None:
        """Werte gemeinsamer Schlüssel prüfen (Aktionen, Sichtbarkeit, Icons …)."""
        for key in good:
            val = obj[key]
            kpath = path + [key]
            if key.endswith("tap_action") or key.endswith("hold_action"):
                self._action(node, val, kpath)
            elif key in ("visibility", "conditions"):
                self._conditions(node, val, kpath)
            elif key == "icon":
                self._icon(node, val, kpath)
            elif key == "name" and val is not None and not isinstance(val, str):
                self._name(node, val)
            elif key == "grid_options":
                self._grid_options(node, val, kpath)
            elif key == "features":
                self._features(node, val, kpath)
            elif key == "image":
                self._image(node, val, kpath)
            elif key == "sub_button":
                self._sub_buttons(node, val, kpath)
            elif key == "button_action" and isinstance(val, dict):
                for akey in self._keys(node, val, kpath, ["tap_action", "hold_action", "double_tap_action"], what="Button-Aktion: Option"):
                    self._action(node, val[akey], kpath + [akey])

    def card(self, card: Any, path: PathT) -> _Node:
        if not isinstance(card, dict):
            node = _Node("card", path, "?")
            node.add(UNSUPPORTED, "Ungültiger Karteneintrag", path)
            return node
        node = _Node("card", path, self._label(card))
        self.cards_total += 1
        ctype = card.get("type")
        spec: dict[str, Any] | None
        if ctype == "custom:bubble-card":
            spec = self.caps["bubble"].get(card.get("card_type") or "button")
            if spec is None or card.get("card_type") == "sub_button":
                spec = None
        else:
            spec = self.caps["cards"].get(ctype)
        if spec is None:
            repl = tile_replacement(card)
            if repl is not None:
                node.add(
                    UNSUPPORTED,
                    f"Kartentyp „{ctype}“ kann das Display nicht darstellen – die Karte fehlt dort",
                    path,
                    replacement=repl,
                    hint="„Als Kachel darstellen“ ersetzt sie durch Kacheln ihrer Entitäten.",
                )
            else:
                node.add(UNSUPPORTED, f"Kartentyp „{ctype}“ kann das Display nicht darstellen – die Karte fehlt dort", path)
            self.cards_by_level[UNSUPPORTED] += 1
            return node
        if spec.get("card_level"):
            node.add(spec["card_level"], spec.get("card_note", ""))
        common = self.caps["card_common"]
        good = self._keys(
            node,
            card,
            path,
            list(dict.fromkeys(common["keys"] + spec.get("keys", []))),
            common["superfluous"] + spec.get("superfluous", []),
            spec.get("partial"),
        )
        for key, rule in spec.get("values", {}).items():
            if key in card:
                self._value(node, key, card[key], rule, path + [key])
        self._common_values(node, card, path, good)
        if "cards" in good and isinstance(card.get("cards"), list):
            for i, child in enumerate(card["cards"]):
                node.children.append(self.card(child, path + ["cards", i]))
        if "card" in good and isinstance(card.get("card"), dict):
            node.children.append(self.card(card["card"], path + ["card"]))
        self.cards_by_level[worst(OK, *(f["level"] for f in node.findings))] += 1
        return node

    def badge(self, badge: Any, path: PathT) -> _Node:
        if not isinstance(badge, dict):
            node = _Node("badge", path, "?")
            node.add(UNSUPPORTED, "Ungültiger Badge-Eintrag", path)
            return node
        btype = badge.get("type", "entity")
        label = f"Badge {btype}"
        for key in ("name", "text", "entity"):
            if isinstance(badge.get(key), str) and badge[key].strip():
                label += f" · {badge[key].strip()}"
                break
        node = _Node("badge", path, label)
        spec = self.caps["badges"].get(btype)
        if spec is None:
            node.add(UNSUPPORTED, f"Badge-Typ „{btype}“ kann das Display nicht darstellen – das Badge fehlt dort", path)
            return node
        good = self._keys(node, badge, path, ["type", "visibility", *spec["keys"]], what="Option")
        # show_name darf in HA auch ein Text sein; die App wertet es als wahr/falsch
        if isinstance(badge.get("show_name"), str):
            node.add(
                PARTIAL,
                f"„show_name“ ist als Text („{badge['show_name']}“) gesetzt – das Display wertet das nur als „Name anzeigen: ja“",
                hint="true oder false verwenden.",
            )
        self._common_values(node, badge, path, good)
        return node

    def view(self, view: dict[str, Any], idx: int) -> _Node:
        self._view_idx = idx
        path: PathT = ["views", idx]
        title = view.get("title") or view.get("path") or f"Ansicht {idx}"
        node = _Node("view", path, str(title) + (" (Unteransicht)" if view.get("subview") else ""))
        spec = self.caps["view"]
        good = self._keys(node, view, path, spec["keys"], spec["superfluous"], what="Ansicht: Option")
        vtype = view.get("type", "masonry")
        self._value(node, "type", vtype, spec["values"]["type"], path + ["type"])
        if not view.get("path") and not view.get("subview"):
            pass  # Pfad optional; Navigation per Index funktioniert in der App
        if "icon" in good:
            self._icon(node, view["icon"], path + ["icon"])

        header = view.get("header")
        if isinstance(header, dict) and "header" in good:
            hpath = path + ["header"]
            hspec = self.caps["header"]
            hnode = _Node("header", hpath, "Kopfzeile")
            self._keys(hnode, header, hpath, hspec["keys"], hspec["superfluous"], what="Titelbereich: Option")
            if isinstance(header.get("card"), dict):
                hnode.children.append(self.card(header["card"], hpath + ["card"]))
            node.children.append(hnode)

        badges = view.get("badges")
        if isinstance(badges, list) and badges:
            bnode = _Node("badges", path + ["badges"], "Badges")
            for i, b in enumerate(badges):
                bnode.children.append(self.badge(b, path + ["badges", i]))
            node.children.append(bnode)

        sections = view.get("sections")
        if isinstance(sections, list):
            sspec = self.caps["section"]
            for i, sec in enumerate(sections):
                spath = path + ["sections", i]
                snode = _Node("section", spath, f"Abschnitt {i + 1}")
                if not isinstance(sec, dict):
                    snode.add(UNSUPPORTED, "Ungültiger Abschnitt", spath)
                    node.children.append(snode)
                    continue
                sgood = self._keys(snode, sec, spath, sspec["keys"], sspec["superfluous"], what="Abschnitt: Option")
                if sec.get("type", "grid") != "grid":
                    snode.add(UNSUPPORTED, f"Abschnittstyp „{sec.get('type')}“ kann das Display nicht darstellen – der Abschnitt fehlt dort", spath)
                if "visibility" in sgood:
                    self._conditions(snode, sec["visibility"], spath + ["visibility"])
                for j, c in enumerate(sec.get("cards") or []):
                    snode.children.append(self.card(c, spath + ["cards", j]))
                node.children.append(snode)

        cards = view.get("cards")
        if isinstance(cards, list) and cards:
            cnode = _Node("section", path + ["cards"], "Karten (ohne Abschnitt)")
            for j, c in enumerate(cards):
                cnode.children.append(self.card(c, path + ["cards", j]))
            node.children.append(cnode)

        footer = view.get("footer")
        if isinstance(footer, dict) and "footer" in good:
            fpath = path + ["footer"]
            fspec = self.caps["footer"]
            fnode = _Node("footer", fpath, "Fußzeile")
            self._keys(fnode, footer, fpath, fspec["keys"], fspec["superfluous"], what="Fußzeile: Option")
            if isinstance(footer.get("card"), dict):
                fnode.children.append(self.card(footer["card"], fpath + ["card"]))
            node.children.append(fnode)
        return node

    def run(self) -> dict[str, Any]:
        root = _Node("dashboard", [], "Dashboard")
        spec = self.caps["dashboard"]
        if self.config.get("strategy"):
            root.add(UNSUPPORTED, "Strategie-Dashboards (automatisch erzeugt) werden nicht unterstützt")
        self._keys(root, self.config, [], spec["keys"] + ["strategy"], spec["superfluous"], what="Dashboard: Option")
        for i, view in enumerate(self.views):
            if isinstance(view, dict):
                root.children.append(self.view(view, i))
            else:
                root.add(UNSUPPORTED, f"Ungültige Ansicht an Position {i}", ["views", i])
        tree = root.as_dict()
        findings = _flatten(tree)
        return {
            "app_version": self.caps.get("app_version"),
            "tree": tree,
            "summary": {
                "cards": self.cards_total,
                "cards_by_level": self.cards_by_level,
                "findings": len(findings),
                "removable": sum(1 for f in findings if f["target"] is not None),
                "level": tree["level"],
            },
        }


def _flatten(tree: dict[str, Any]) -> list[dict[str, Any]]:
    out = list(tree["findings"])
    for child in tree["children"]:
        out.extend(_flatten(child))
    return out


def analyze(
    config: dict[str, Any], url_path: str | None, caps: dict[str, Any] | None = None, known_icons: set[str] | None = None
) -> dict[str, Any]:
    """Konfiguration prüfen. url_path: Dashboard, zu dem die Konfiguration gehört."""
    return Analyzer(caps or load_capabilities(), config, url_path, known_icons).run()


def custom_icons(config: Any) -> set[str]:
    """Alle Fremdsymbole (nicht mdi:, keine Vorlagen) einer Dashboard-Konfiguration."""
    found: set[str] = set()

    def walk(o: Any) -> None:
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "icon" and isinstance(v, str) and ":" in v and not v.startswith("mdi:") and "{" not in v:
                    found.add(v.strip())
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    walk(config)
    return found


def _tile(entry: Any) -> dict[str, Any] | None:
    """Kachel aus einem Entitätseintrag (Zeichenkette oder {entity, name, icon})."""
    if isinstance(entry, str) and "." in entry:
        return {"type": "tile", "entity": entry}
    if isinstance(entry, dict) and isinstance(entry.get("entity"), str) and "." in entry["entity"]:
        tile: dict[str, Any] = {"type": "tile", "entity": entry["entity"]}
        for key in ("name", "icon"):
            if isinstance(entry.get(key), str) and entry[key]:
                tile[key] = entry[key]
        return tile
    return None


def tile_replacement(card: dict[str, Any]) -> dict[str, Any] | None:
    """Ersatzregel für nicht darstellbare Karten: eine Entität -> Kachel, Entitätsliste -> Kacheln untereinander."""
    if isinstance(card.get("entity"), str):
        tile = _tile(card)
        if tile is None:
            return None
        go = card.get("grid_options")
        if isinstance(go, dict) and "columns" in go:
            tile["grid_options"] = {"columns": go["columns"]}
        return tile
    entities = card.get("entities")
    if isinstance(entities, list):
        tiles = [t for t in (_tile(e) for e in entities) if t is not None]
        if not tiles:
            return None
        if len(tiles) == 1:
            return tiles[0]
        stack: dict[str, Any] = {"type": "vertical-stack", "cards": tiles}
        return stack
    return None


def apply_removals(config: Any, targets: list[PathT], replacements: list[dict[str, Any]] | None = None) -> Any:
    """Konfiguration ohne die angegebenen Pfade zurückgeben, Ersatzkarten einsetzen (Original bleibt unverändert)."""
    marks = {tuple(t) for t in targets if t}
    repl = {tuple(r["path"]): r["card"] for r in (replacements or []) if r.get("path")}

    def rebuild(obj: Any, path: tuple) -> Any:
        if path in repl:
            return copy.deepcopy(repl[path])
        if isinstance(obj, dict):
            return {k: rebuild(v, path + (k,)) for k, v in obj.items() if path + (k,) not in marks}
        if isinstance(obj, list):
            return [rebuild(v, path + (i,)) for i, v in enumerate(obj) if path + (i,) not in marks]
        return obj

    return rebuild(config, ())
