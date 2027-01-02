"""Prüft eine Lovelace-Konfiguration gegen die Fähigkeiten von HA Panel.

Reines Python ohne Home-Assistant-Abhängigkeit, damit es ohne HA testbar ist.
Ergebnis ist ein Baum (Ansichten → Abschnitte → Karten) mit Befunden je Knoten.
Ein Befund mit ``target`` lässt sich entfernen; ``apply_removals`` erzeugt daraus
die bereinigte Konfiguration.
"""

from __future__ import annotations

import re

import copy
import fnmatch

from pathlib import Path
from typing import Any

try:  # als Paket in HA
    from .i18n import ACT, LOC, M, lang_of, msg_key, render
    from . import stylecheck
except ImportError:  # einzeln geladen (Tests ohne HA): Nachbardatei direkt laden
    import importlib.util as _ilu

    _sspec = _ilu.spec_from_file_location("hapanel_stylecheck", Path(__file__).with_name("stylecheck.py"))
    stylecheck = _ilu.module_from_spec(_sspec)
    _sspec.loader.exec_module(stylecheck)  # type: ignore[union-attr]

    _spec = _ilu.spec_from_file_location("hapanel_i18n", Path(__file__).with_name("i18n.py"))
    _i18n = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_i18n)  # type: ignore[union-attr]
    ACT, LOC, M, lang_of, msg_key, render = _i18n.ACT, _i18n.LOC, _i18n.M, _i18n.lang_of, _i18n.msg_key, _i18n.render

OK = "ok"
SUPERFLUOUS = "superfluous"
PARTIAL = "partial"
UNSUPPORTED = "unsupported"

# ab 3.1.0b5 (Int#45): „uix“ = card_mod unter UIX (Nachfolger von card-mod), gleiche Prüfung – nur wenn die App es
# liest (Stil-Standard „uix“, App ab 3.3.1), sonst bleibt „uix“ ein unbekannter Schlüssel
_STYLE_KEYS = ("card_mod", "uix", "styles")
_CARD_MOD_KEYS = ("card_mod", "uix")
# 2.4.7b9: haptic/vibration options (haptics, haptic, hold_haptic, vibrate …) – displays have no vibration motor,
# so these options are known and simply have no effect on any card (no finding)
_HAPTIC_RE = re.compile(r"haptic|vibrat", re.IGNORECASE)
# ab 3.1.3b3: Optionen fremder Erweiterungen ohne Wirkung auf die Darstellung der Karten – kein Befund.
# kiosk-mode blendet im Browser Kopfzeile/Seitenleiste aus; das Display hat dafür eigene Schalter (hide_header liest die App).
_FOREIGN_KEYS = frozenset({"kiosk_mode"})

_RANK = {OK: 0, SUPERFLUOUS: 1, PARTIAL: 2, UNSUPPORTED: 3}

PathT = list  # Liste aus str (Schlüssel) und int (Listenindex)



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
        message: Any,
        target: PathT | None = None,
        default: bool = True,
        replacement: dict[str, Any] | None = None,
        hint: Any = None,
        keymsg: Any = None,
    ) -> None:
        finding = {
            "level": level,
            "msg": message,
            "target": target,
            "where": path_str(target) if target is not None else path_str(self.path),
            "default": bool(target is not None and default),
        }
        if replacement is not None:
            finding["replacement"] = replacement
        if hint:
            finding["hint"] = hint
        if keymsg is not None:
            # stabile Kennung (z. B. ohne wechselnde Anzahl), damit „Ignorieren“ hält
            finding["keymsg"] = keymsg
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


act_name = ACT  # tap_action → „Tippen“, icon_tap_action → „Tippen aufs Symbol“ (Text je Sprache, siehe i18n)

HINT_REMOVE = M("hint_remove")


def finalize(tree: dict[str, Any], lang: str) -> None:
    """Meldungsobjekte im Baum in Text der Sprache ``lang`` übersetzen; Kennung je Befund setzen."""
    if isinstance(tree.get("label"), dict):
        tree["label"] = render(tree["label"], lang)
    for f in tree["findings"]:
        f["message"] = render(f["msg"], lang)
        f["key"] = f"{f['where']}|{msg_key(f.pop('keymsg', None) or f['msg'])}"
        if f.get("hint"):
            f["hint"] = render(f["hint"], lang)
    for c in tree["children"]:
        finalize(c, lang)


def legacy_key(f: dict[str, Any]) -> str:
    """Kennung bis Integration 0.5 (Ort + deutscher Text) – für übernommene „Ignorieren“-Einträge."""
    return f"{f['where']}|{render(f['msg'], 'de')}"


class Analyzer:
    """Ein Durchlauf über eine Dashboard-Konfiguration."""

    def __init__(
        self,
        caps: dict[str, Any],
        config: dict[str, Any],
        url_path: str | None,
        known_icons: set[str] | None = None,
        lang: str | None = None,
        theme: dict[str, Any] | None = None,
        auto: bool = False,
    ) -> None:
        self.caps = caps
        # ab 1.4.0b10: automatisches Dashboard (Übersicht, Strategie): HA-interne Verweise (Einstellungsseiten, Frontend-
        # Ereignisse) sind kein Fehler – nicht änderbar, und das Display zeigt die Karte trotzdem richtig
        self.auto = auto
        # Stil-Standard der App (ab App 1.13): card_mod und Bubble-styles werden gegen ihn geprüft
        self.style = caps.get("style") if isinstance(caps.get("style"), dict) else None
        # Theme-Stand des Displays (ab App 0.32 mit "check": keys/used/unparsed)
        self.theme_info = theme if isinstance(theme, dict) else None
        self.lang = lang_of(lang)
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
                # Bubble pop-ups and, from 2.4.0, M3 popup cards (custom:m3-popup-card, same hash navigation)
                if (obj.get("type") == "custom:bubble-card" and obj.get("card_type") == "pop-up") or obj.get(
                    "type"
                ) == "custom:m3-popup-card":
                    h = obj.get("hash")
                    if isinstance(h, str) and h.strip("#"):
                        found.add("#" + h.lstrip("#"))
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
        what: Any = None,
    ) -> list[str]:
        """Schlüssel prüfen; liefert die unterstützten Schlüssel zur weiteren Prüfung."""
        superfluous = superfluous or []
        partial = partial or {}
        what = what or M("what_option")
        good: list[str] = []
        for key in obj:
            if key == "hp":   # ab 1.4.0b9: Zusatzdaten der Integration für automatische Dashboards, keine Benutzeroption
                continue
            if isinstance(key, str) and _HAPTIC_RE.search(key):   # Haptik: Display ohne Vibrationsmotor, ohne Wirkung
                continue
            if key in _FOREIGN_KEYS:
                continue
            # ab App 3.0b1 (HP-126): card_mod an jeder nativen Karte (Stil-Standard „card_mod_all“)
            if key in keys or (self.style is not None and key in _STYLE_KEYS
                               and (key in partial or ((key == "card_mod" or (key == "uix" and self.style.get("uix"))) and self.style.get("card_mod_all")))):
                # mit Stil-Standard prüft _style die Stile selbst; der allgemeine „teilweise“-Text entfällt
                good.append(key)
            elif key in partial:
                node.add(PARTIAL, M("key_partial", key=key, msg=LOC(partial[key])))
            elif key in superfluous:
                node.add(SUPERFLUOUS, M("key_superfluous", what=what, key=key), path + [key], hint=HINT_REMOVE)
            else:
                node.add(
                    UNSUPPORTED,
                    M("key_unknown", what=what, key=key),
                    path + [key],
                    hint=M("hint_key_unknown"),
                )
        return good

    def _value(self, node: _Node, key: str, value: Any, rule: Any, path: PathT) -> None:
        # ab 3.2.6b3 (HA-Panel#86): eine Wertregel als bloße Liste (App 3.4.5 stack-in-card „mode“) gilt als „allowed“,
        # statt die ganze Dashboard-Prüfung abzubrechen ('list' object has no attribute 'get'); Unbekanntes wird übergangen
        if isinstance(rule, list):
            rule = {"allowed": rule}
        if not isinstance(rule, dict):
            return
        if "items" in rule:
            if isinstance(value, list):
                for i, item in enumerate(value):
                    if item not in rule["items"]:
                        node.add(PARTIAL, M("value_item", key=key, item=item, msg=LOC(rule["message"]) if "message" in rule else M("value_item_default")), path + [i])
            return
        if value in rule.get("allowed", []):
            return
        if value in rule.get("partial", []):
            node.add(PARTIAL, M("value_partial", key=key, value=value, msg=LOC(rule["message"]) if "message" in rule else M("value_partial_default")))
            return
        node.add(UNSUPPORTED, M("value_unknown", value=value, key=key), path)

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
            node.add(SUPERFLUOUS, M("icon_empty"), path, hint=HINT_REMOVE)
        elif "{" in value or value.lstrip().startswith("[[["):
            # Vorlage (mushroom-template) bzw. ab 3.1.4b3 JavaScript-Vorlage der button-card [[[ … ]]] – die App rechnet
            # sie live aus (QuickJS ab App 3.3.4b8, davor einfache Ausdrücke); das Ergebnis ist kein fester Symbolsatz
            return
        elif not value.startswith("mdi:") and value not in self.known_icons:
            prefix = value.split(":", 1)[0]
            node.add(
                PARTIAL,
                M("icon_foreign", icon=value, prefix=prefix),
                hint=M("hint_icon_foreign"),
            )

    def _action(self, node: _Node, action: Any, path: PathT, extra: list[str] | None = None) -> None:
        if not isinstance(action, dict):
            return
        spec = self.caps["actions"]
        name = action.get("action")
        if self.auto and name == "fire-dom-event":
            return
        if name is not None and name not in spec["supported"]:
            node.add(
                UNSUPPORTED,
                M("action_unsupported", act=act_name(path[-1]), name=name),
                path,
                default=False,
                hint=M("hint_action_unsupported"),
            )
            return
        self._keys(node, action, path, [*spec["keys"], *(extra or [])], what=M("what_action_option", act=act_name(path[-1])))
        if name == "navigate":
            self._navigation(node, action.get("navigation_path"), path)
        conf = action.get("confirmation")
        if isinstance(conf, dict):
            # ab App 3.3.5b4 (#66): eigene Tastenbeschriftungen confirm_text/dismiss_text
            keys = ["title", "text"]
            if _app_key(self.caps.get("app_version")) >= _app_key("3.3.5b4"):
                keys += ["confirm_text", "dismiss_text"]
            # ab App 3.3.5b8: exemptions (Benutzer ohne Rückfrage, hui-action-handler)
            if _app_key(self.caps.get("app_version")) >= _app_key("3.3.5b8"):
                keys += ["exemptions"]
            self._keys(node, conf, path + ["confirmation"], keys, what=M("what_confirmation"))

    def _navigation(self, node: _Node, target: Any, path: PathT) -> None:
        if not isinstance(target, str) or not target:
            node.add(UNSUPPORTED, M("nav_no_target", act=act_name(path[-1])), path, default=False)
            return
        if target.startswith("#"):
            if target in self.view_hashes[self._view_idx]:
                return
            if any(target in h for h in self.view_hashes):
                node.add(
                    PARTIAL,
                    M("nav_popup_other_view", act=act_name(path[-1]), target=target),
                    hint=M("hint_popup_move"),
                )
            else:
                node.add(UNSUPPORTED, M("nav_popup_missing", act=act_name(path[-1]), target=target), path, default=False)
            return
        # ab 1.4.0b9: Abfrage/Anker zählen nicht; relative Ziele („areas-kueche“) meinen eine Ansicht dieses Dashboards
        target = target.split("?", 1)[0].split("#", 1)[0]
        if target and not target.startswith("/") and self.url_path is not None:
            target = f"/{self.url_path}/{target}"
        parts = target.strip("/").split("/")
        if self.auto and parts[0] in ("config", "profile", "developer-tools", "history", "logbook"):
            return
        # ab App 2.35b4: HA-Seiten (Übersicht, Beleuchtung …) und andere Dashboards öffnet das Display vorübergehend
        if parts[0] != self.url_path and (parts[0] in _HA_PANELS or "-" in parts[0]) and _app_key(self.caps.get("app_version")) >= _app_key("2.35b4"):
            return
        # ab App 3.4.12b4 (HA-Panel#109): auch Dashboards ohne Bindestrich (Standard-Dashboard „lovelace“, „map“)
        if parts[0] != self.url_path and parts[0] in _DASHBOARDS_NO_DASH and _app_key(self.caps.get("app_version")) >= _app_key("3.4.12b4"):
            return
        if self.url_path is None or parts[0] != self.url_path:
            node.add(
                UNSUPPORTED,
                M("nav_outside", act=act_name(path[-1]), target=target),
                path,
                default=False,
                hint=M("hint_nav_outside"),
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
            node.add(UNSUPPORTED, M("nav_view_missing", act=act_name(path[-1]), key=key), path, default=False)

    def _conditions(self, node: _Node, conds: Any, path: PathT, implied_entity: bool = False) -> None:
        """implied_entity: Filterbedingungen von entity-filter (Karte und Badge) – HA setzt die geprüfte Entität selbst
        ein (addEntityToCondition), „{state: on}“ ohne entity ist dort die übliche Kurzform, kein altes Format."""
        if not isinstance(conds, list):
            return
        spec = self.caps["conditions"]
        for i, cond in enumerate(conds):
            if not isinstance(cond, dict):
                continue
            cpath = path + [i]
            ctype = cond.get("condition")
            if ctype is None and "" in spec and ("entity" in cond or "entity_id" in cond or implied_entity):
                # altes Format (entity + state/state_not), ab App 0.17 als Zustandsbedingung ausgewertet
                self._keys(node, cond, cpath, spec[""], what=M("what_condition"))
                continue
            if ctype is None:
                node.add(
                    PARTIAL,
                    M("cond_old_format"),
                    hint=M("hint_cond_old_format"),
                )
                continue
            if ctype not in spec:
                node.add(UNSUPPORTED, M("cond_unsupported", ctype=ctype), cpath, default=False)
                continue
            self._keys(node, cond, cpath, spec[ctype], what=M("what_condition_type", ctype=ctype))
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
                node.add(UNSUPPORTED, M("feature_unsupported", ftype=ftype), path + [i])
                continue
            self._keys(node, feat, path + [i], ["type", *spec[ftype]], what=M("what_feature", ftype=ftype))

    def _grid_options(self, node: _Node, go: Any, path: PathT) -> None:
        if isinstance(go, dict):
            spec = self.caps["grid_options"]
            self._keys(node, go, path, spec["keys"], spec.get("superfluous", []), what=M("what_grid"))

    def _image(self, node: _Node, image: Any, path: PathT) -> None:
        if isinstance(image, dict):
            spec = self.caps["image"]
            self._keys(node, image, path, spec["keys"], spec.get("superfluous", []), what=M("what_image"))

    def _sub_buttons(self, node: _Node, sub: Any, path: PathT) -> None:
        spec = self.caps["bubble"]["sub_button"]
        # Bereiche (main, ab App 0.47 auch bottom) und Gruppen ({group: [...], name, justify_content}) laut App
        areas = spec.get("areas", ["main"])
        group_keys = spec.get("group_keys")
        items: list[tuple[PathT, Any]] = []
        if isinstance(sub, list):
            items = [(path + [i], b) for i, b in enumerate(sub)]
        elif isinstance(sub, dict):
            for key, val in sub.items():
                if key in areas and isinstance(val, list):
                    items += [(path + [key, i], b) for i, b in enumerate(val)]
                else:
                    node.add(UNSUPPORTED, M("sub_button_area", key=key), path + [key])
        for bpath, btn in items:
            if not isinstance(btn, dict):
                continue
            if group_keys is not None and isinstance(btn.get("group"), list):
                self._keys(node, btn, bpath, group_keys, what=M("what_sub_button"))
                for j, b in enumerate(btn["group"]):
                    if isinstance(b, dict):
                        good = self._keys(node, b, bpath + ["group", j], spec["keys"], what=M("what_sub_button"))
                        self._common_values(node, b, bpath + ["group", j], good)
                continue
            good = self._keys(node, btn, bpath, spec["keys"], what=M("what_sub_button"))
            self._common_values(node, btn, bpath, good)

    NAME_PARTS = ("entity", "device", "area", "text")

    def _name(self, node: _Node, val: Any) -> None:
        """Name als Objekt/Liste (HA 2025.x): die App setzt Entitäts-, Geräte-, Bereichsnamen und Text zusammen."""
        parts = val if isinstance(val, list) else [val]
        bad = [p.get("type") if isinstance(p, dict) else type(p).__name__ for p in parts
               if not (isinstance(p, dict) and p.get("type") in self.NAME_PARTS)]
        if bad:
            node.add(PARTIAL, M("name_parts", parts=", ".join(map(str, bad))))

    def _style(self, node: _Node, key: str, val: Any, cspec: dict[str, Any] | None = None) -> None:
        """card_mod bzw. Bubble-styles gegen den Stil-Standard: nur melden, was außerhalb liegt."""
        if key == "styles" and isinstance(val, dict):
            # button-card: styles als Objekt je Teil (card, name, custom_fields …) – Umfang regelt die Kartenspezifikation
            # („partial“), kein CSS-Text für den Stil-Standard (0.61.0b6)
            return
        source = "card_mod" if key in _CARD_MOD_KEYS else "bubble"
        out = stylecheck.outside(stylecheck.extend(self.style or {}, source, (cspec or {}).get("style")), source, val)
        items = [*out["prop"], *out["sel"], *out["tpl"]]
        if items:
            shown = ", ".join(items[:6]) + (f" … (+{len(items) - 6})" if len(items) > 6 else "")
            node.add(PARTIAL, M("style_outside", src=key, items=shown), keymsg=M("style_outside", src=key))
        if out["nested"]:
            node.add(PARTIAL, M("style_nested", paths=", ".join(out["nested"][:3])), keymsg=M("style_nested"))

    def _common_values(self, node: _Node, obj: dict[str, Any], path: PathT, good: list[str]) -> None:
        """Werte gemeinsamer Schlüssel prüfen (Aktionen, Sichtbarkeit, Icons …)."""
        # ab 0.61.0b6: kartenspezifische Aktionsoptionen (App-Spezifikation „action_keys“, z. B. button-card protect)
        cspec = (self.caps.get("cards") or {}).get(obj.get("type")) if isinstance(obj.get("type"), str) else None
        extra = (cspec or {}).get("action_keys") or []
        for key in good:
            val = obj[key]
            kpath = path + [key]
            if key.endswith("tap_action") or key.endswith("hold_action"):
                self._action(node, val, kpath, extra)
            elif key == "conditions" and obj.get("type") in _OWN_CONDITIONS:
                # ab 3.3.4b4 (HA-Panel#99): eigene Bedingungen der Karte (Xiaomi: entity/attribute/value/value_not),
                # keine Lovelace-Bedingungen – die Kartenspezifikation der App prüft den Schlüssel selbst
                continue
            elif key in ("visibility", "conditions"):
                # ab 3.1.4b3: entity-filter-Bedingungen gelten je Entität (App setzt sie wie HA ein)
                self._conditions(node, val, kpath, implied_entity=key == "conditions" and obj.get("type") == "entity-filter")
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
            elif key in _STYLE_KEYS and self.style is not None:
                self._style(node, key, val, cspec)
            elif key == "button_action" and isinstance(val, dict):
                for akey in self._keys(node, val, kpath, ["tap_action", "hold_action", "double_tap_action"], what=M("what_button_action")):
                    self._action(node, val[akey], kpath + [akey])

    def card(self, card: Any, path: PathT) -> _Node:
        if not isinstance(card, dict):
            node = _Node("card", path, "?")
            node.add(UNSUPPORTED, M("card_invalid"), path)
            return node
        node = _Node("card", path, self._label(card))
        ctype = card.get("type")
        # ab 2.4.2: "starting" is the placeholder HA's strategies put in while Home Assistant is still starting – it
        # goes away on the next refresh of the automatic dashboard, so it is no finding (HA-Panel#15)
        if self.auto and ctype == "starting":
            return node
        self.cards_total += 1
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
                    M("card_unsupported", ctype=ctype),
                    path,
                    replacement=repl,
                    hint=M("hint_card_tile"),
                )
            else:
                node.add(UNSUPPORTED, M("card_unsupported", ctype=ctype), path)
            self.cards_by_level[UNSUPPORTED] += 1
            return node
        if spec.get("card_level"):
            node.add(spec["card_level"], M("card_note", msg=LOC(spec.get("card_note", ""))))
        common = self.caps["card_common"]
        good = self._keys(
            node,
            card,
            path,
            list(dict.fromkeys(common["keys"] + spec.get("keys", []))),
            common.get("superfluous", []) + spec.get("superfluous", []),
            spec.get("partial"),
        )
        for key, rule in spec.get("values", {}).items():
            if key in card:
                self._value(node, key, card[key], rule, path + [key])
            elif "." in key:   # ab 3.0.3b3: Wert in einem Unterobjekt, z. B. „show.points“ (Int#42)
                head, _, tail = key.partition(".")
                sub = card.get(head)
                if isinstance(sub, dict) and tail in sub:
                    self._value(node, key, sub[tail], rule, path + [head, tail])
        self._common_values(node, card, path, good)
        if "cards" in good and isinstance(card.get("cards"), list):
            for i, child in enumerate(card["cards"]):
                node.children.append(self.card(child, path + ["cards", i]))
        if "card" in good and isinstance(card.get("card"), dict):
            node.children.append(self.card(card["card"], path + ["card"]))
        # Badges innerhalb einer Karte (z. B. heading): Spezifikation der App unter ``badges`` (keys + types)
        sub = spec.get("badges")
        if isinstance(sub, dict):
            for bkey in sub.get("keys", []):
                if bkey in good and isinstance(card.get(bkey), list):
                    for i, b in enumerate(card[bkey]):
                        node.children.append(self.badge(b, path + [bkey, i], sub.get("types", {})))
        self.cards_by_level[worst(OK, *(f["level"] for f in node.findings))] += 1
        return node

    def badge(self, badge: Any, path: PathT, specs: dict[str, Any] | None = None) -> _Node:
        """Badge prüfen: ohne ``specs`` als Ansichts-Badge, sonst gegen die übergebenen Typen (Karten-Badges)."""
        view_badge = specs is None
        if specs is None:
            specs = self.caps["badges"]
        if isinstance(badge, str) and not view_badge:
            badge = {"type": "entity", "entity": badge}
        if not isinstance(badge, dict):
            node = _Node("badge", path, "?")
            node.add(UNSUPPORTED, M("badge_invalid"), path)
            return node
        btype = badge.get("type", "entity")
        label = f"Badge {btype}"
        for key in ("name", "text", "entity"):
            if isinstance(badge.get(key), str) and badge[key].strip():
                label += f" · {badge[key].strip()}"
                break
        node = _Node("badge", path, label)
        spec = specs.get(btype)
        if spec is None:
            node.add(UNSUPPORTED, M("badge_unsupported", btype=btype), path)
            return node
        good = self._keys(node, badge, path, ["type", "visibility", *spec["keys"]], spec.get("superfluous"), what=M("what_option"))
        # show_name als Text: kein Befund (ab 0.25.2). HA wertet es nur als wahr/falsch (Text wird nie angezeigt), die App ebenso.
        self._common_values(node, badge, path, good)
        return node

    def theme(self, info: dict[str, Any]) -> _Node | None:
        """Wirksames Theme des Displays gegen die Theme-Fähigkeiten der App prüfen.

        Die App meldet die Variablen des Themes (ohne reine Oberflächen-Variablen, Muster ``theme.ignored``),
        die davon gelesenen und die nicht lesbaren Werte. Die Fähigkeiten nennen Muster für „geht nicht“
        (``theme.unsupported``) und „teilweise“ (``theme.partial``) mit Text.
        """
        check = info.get("check")
        if not isinstance(check, dict):
            return None
        keys = [k for k in check.get("keys") or [] if isinstance(k, str)]
        used = {k for k in check.get("used") or [] if isinstance(k, str)}
        unparsed = check.get("unparsed") if isinstance(check.get("unparsed"), dict) else {}
        spec = self.caps.get("theme") if isinstance(self.caps.get("theme"), dict) else {}
        name = str(info.get("effective") or "default")
        node = _Node("theme", ["theme"], M("label_theme", name=name, mode=M("theme_mode_dark" if info.get("dark") else "theme_mode_light")))
        claimed: set[str] = set()

        def listing(names: list[str], limit: int) -> str:
            shown = ", ".join(names[:limit])
            return shown + (f" … (+{len(names) - limit})" if len(names) > limit else "")

        # Was HA selbst nicht auswertet (kommt in HA-Frontend und Karten nicht als var(--…) vor), wird nicht gemeldet;
        # genau benannte Einträge (z. B. card-mod-card, von card-mod direkt gelesen) gelten unabhängig davon;
        # card-mod-Stile („geht nicht“) liest card-mod direkt aus dem Theme, nicht per var()
        known = info.get("known_vars")
        # „teilweise“ zuerst: genaue Namen (z. B. card-mod-card) gehen vor allgemeinen „geht nicht“-Mustern (card-mod-*)
        for level, group in ((PARTIAL, "partial"), (UNSUPPORTED, "unsupported")):
            for pattern, msg in (spec.get(group) or {}).items():
                # Muster mit Platzhalter („teilweise“) betreffen nur, was die App nicht liest – gelesene Variablen
                # (z. B. über eine Kette wie frosted-glass-popup-backdrop-filter) haben ein eigenes Muster oder wirken
                wild = any(ch in pattern for ch in "*?[")
                hit = [k for k in keys if fnmatch.fnmatchcase(k, pattern) and k not in claimed
                       and (group == "unsupported" or not wild or not known or k in known)
                       and not (group == "partial" and wild and k in used)]
                if not hit:
                    continue
                claimed.update(hit)
                if msg is None:  # vollständig umgesetzt: nur vor allgemeineren Mustern schützen, nicht melden
                    continue
                # "level": "hint" im Eintrag: bewusste, nicht behebbare Annäherung → nur Hinweis statt Warnung
                lvl = SUPERFLUOUS if isinstance(msg, dict) and msg.get("level") == "hint" else level
                node.add(lvl, M("theme_pattern", vars=listing(hit, 4), n=len(hit), msg=LOC(msg)), keymsg=M("theme_pattern", pattern=pattern))
        for key, value in sorted(unparsed.items()):
            if key in claimed:
                continue
            claimed.add(key)
            node.add(PARTIAL, M("theme_unparsed", var=key, value=str(value)[:80]), keymsg=M("theme_unparsed", var=key))
        # Nur melden, was HA selbst auswertet: Variablen, die im HA-Frontend oder in installierten Karten
        # (www) per var(--…) vorkommen (``known_vars``). Was HA nicht nutzt, wirkt auch im Browser nicht.
        unused = [k for k in keys if k not in used and k not in claimed and (not known or k in known)]
        if unused:
            node.add(SUPERFLUOUS, M("theme_unused", n=len(unused), vars=listing(unused, 8)), keymsg=M("theme_unused"))
        return node if node.findings else None

    def view(self, view: dict[str, Any], idx: int) -> _Node:
        self._view_idx = idx
        path: PathT = ["views", idx]
        title: Any = view.get("title") or view.get("path") or M("label_view", idx=idx)
        node = _Node("view", path, M("label_subview", title=title) if view.get("subview") else title)
        spec = self.caps["view"]
        good = self._keys(node, view, path, spec["keys"], spec.get("superfluous", []), what=M("what_view"))
        vtype = view.get("type", "masonry")
        # ab 2.1.1: a panel view with one card (HA shows only the first card, full size) looks the same on the display
        if not (vtype == "panel" and not view.get("sections") and len(view.get("cards") or []) <= 1):
            self._value(node, "type", vtype, spec["values"]["type"], path + ["type"])
        if not view.get("path") and not view.get("subview"):
            pass  # Pfad optional; Navigation per Index funktioniert in der App
        if "icon" in good:
            self._icon(node, view["icon"], path + ["icon"])

        header = view.get("header")
        if isinstance(header, dict) and "header" in good:
            hpath = path + ["header"]
            hspec = self.caps["header"]
            hnode = _Node("header", hpath, M("label_header"))
            self._keys(hnode, header, hpath, hspec["keys"], hspec.get("superfluous", []), what=M("what_header"))
            if isinstance(header.get("card"), dict):
                hnode.children.append(self.card(header["card"], hpath + ["card"]))
            node.children.append(hnode)

        badges = view.get("badges")
        if isinstance(badges, list) and badges:
            bnode = _Node("badges", path + ["badges"], M("label_badges"))
            for i, b in enumerate(badges):
                bnode.children.append(self.badge(b, path + ["badges", i]))
            node.children.append(bnode)

        sections = view.get("sections")
        if isinstance(sections, list):
            sspec = self.caps["section"]
            for i, sec in enumerate(sections):
                spath = path + ["sections", i]
                snode = _Node("section", spath, M("label_section", n=i + 1))
                if not isinstance(sec, dict):
                    snode.add(UNSUPPORTED, M("section_invalid"), spath)
                    node.children.append(snode)
                    continue
                sgood = self._keys(snode, sec, spath, sspec["keys"], sspec.get("superfluous", []), what=M("what_section"))
                if sec.get("type", "grid") != "grid":
                    snode.add(UNSUPPORTED, M("section_unsupported", stype=sec.get("type")), spath)
                if "visibility" in sgood:
                    self._conditions(snode, sec["visibility"], spath + ["visibility"])
                for j, c in enumerate(sec.get("cards") or []):
                    snode.children.append(self.card(c, spath + ["cards", j]))
                node.children.append(snode)

        cards = view.get("cards")
        if isinstance(cards, list) and cards:
            cnode = _Node("section", path + ["cards"], M("label_cards_no_section"))
            for j, c in enumerate(cards):
                cnode.children.append(self.card(c, path + ["cards", j]))
            node.children.append(cnode)

        footer = view.get("footer")
        if isinstance(footer, dict) and "footer" in good:
            fpath = path + ["footer"]
            fspec = self.caps["footer"]
            fnode = _Node("footer", fpath, M("label_footer"))
            self._keys(fnode, footer, fpath, fspec["keys"], fspec.get("superfluous", []), what=M("what_footer"))
            if isinstance(footer.get("card"), dict):
                fnode.children.append(self.card(footer["card"], fpath + ["card"]))
            node.children.append(fnode)
        return node

    def run(self) -> dict[str, Any]:
        root = _Node("dashboard", [], M("label_dashboard"))
        if self.config.get("strategy"):
            root.add(UNSUPPORTED, M("strategy"))
        # from 2.4.3b3 (HA-Panel#15): a view's YAML at the top level (no "views") – HA itself shows an empty dashboard
        view_keys = [k for k in ("type", "cards", "sections", "badges", "max_columns") if k in self.config]
        if view_keys and not self.config.get("views") and not self.config.get("strategy"):
            root.add(UNSUPPORTED, M("view_at_root"))
        # ab 3.1.3b3: weitere Schlüssel auf Dashboard-Ebene wertet HA selbst nicht aus (z. B. eigene Sicherungen,
        # Optionen von Erweiterungen) – das Display zeigt dasselbe wie der Browser, daher kein Befund
        for i, view in enumerate(self.views):
            if isinstance(view, dict):
                root.children.append(self.view(view, i))
            else:
                root.add(UNSUPPORTED, M("view_invalid", i=i), ["views", i])
        if self.theme_info:
            tnode = self.theme(self.theme_info)
            if tnode is not None:
                root.children.append(tnode)
        tree = root.as_dict()
        finalize(tree, self.lang)
        findings = _flatten(tree)
        return {
            "app_version": self.caps.get("app_version"),
            "language": self.lang,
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


_HA_PANELS = ("home", "light", "climate", "security", "maintenance", "energy")
# Lovelace-Dashboards, deren Pfad keinen Bindestrich hat (Standard-Dashboard, Karte)
_DASHBOARDS_NO_DASH = ("lovelace", "map")
# Karten mit eigenem Format unter `conditions` (keine Lovelace-Bedingungen)
_OWN_CONDITIONS = ("custom:xiaomi-vacuum-map-card",)


def _app_key(v: Any) -> tuple:
    """„2.35b4“ → ((2, 35, 0), 1, 4) wie update.app_version_key (hier ohne Import, Analyzer läuft auch ohne HA)."""
    m = re.match(r"^\s*v?(\d+(?:\.\d+)*)(?:[-.]?(a|b|rc)\.?(\d*))?", v if isinstance(v, str) else "")
    if not m:
        return ((), -1, 0)
    nums = tuple(int(x) for x in m.group(1).split("."))
    nums = nums + (0,) * (3 - len(nums))
    return (nums, {"a": 0, "b": 1, "rc": 2}.get(m.group(2) or "", 3), int(m.group(3) or 0))


def analyze(
    config: dict[str, Any],
    url_path: str | None,
    caps: dict[str, Any],
    known_icons: set[str] | None = None,
    lang: str | None = None,
    theme: dict[str, Any] | None = None,
    auto: bool = False,
) -> dict[str, Any]:
    """Konfiguration prüfen. url_path: Dashboard, zu dem die Konfiguration gehört; lang: Sprache der Meldungen;
    theme: Theme-Stand des Displays (für den Abschnitt „Theme“); caps: Fähigkeiten, die das Display meldet."""
    return Analyzer(caps, config, url_path, known_icons, lang, theme, auto).run()


# ab 3.1.4b3: Befunde, die eine neuere App (an einem anderen Display gemeldet) nicht mehr hätte. Nur Befunde, die an der
# App-Version hängen (unbekannte Option/Wert/Karte …) – Befunde nach Bildschirmbreite (z. B. Ansichtstypen) nicht, sonst
# „kann“ ein schmales Display mit neuer App scheinbar, was am breiten fehlt.
_NEWER_CODES = frozenset({"key_unknown", "value_unknown", "card_unsupported", "badge_unsupported", "feature_unsupported",
                          "cond_unsupported", "action_unsupported", "name_parts", "key_partial", "value_partial",
                          "value_item", "card_note"})


def mark_newer(analysis: dict[str, Any], newer: dict[str, Any], version: str, lang: str | None) -> int:
    """Befunde aus ``analysis``, die ``newer`` (gleiche Konfiguration, Fähigkeiten der App ``version``) nicht hat, mit
    „App {version} kann das“ ergänzen (Text und Feld ``newer_app``). Liefert die Anzahl markierter Befunde."""
    keep = {f["key"] for f in _flatten(newer["tree"])}
    beta = bool(re.search(r"(a|b|rc)\d*$", version or ""))
    note = render(M("newer_app_beta" if beta else "newer_app", ver=version), lang_of(lang))
    n = 0
    for f in _flatten(analysis["tree"]):
        msg = f.get("msg")
        code = msg.get("t") if isinstance(msg, dict) else None
        if code not in _NEWER_CODES or f["key"] in keep or f["level"] not in (PARTIAL, UNSUPPORTED):
            continue
        f["newer_app"] = version
        f["message"] = f"{f['message']} {note}"
        n += 1
    return n


def newer_caps(devices: dict[str, Any], current: Any) -> tuple[str, dict[str, Any]] | None:
    """Fähigkeiten der neuesten App unter den bekannten Displays, wenn sie neuer ist als ``current``."""
    best: tuple[str, dict[str, Any]] | None = None
    for dev in devices.values():
        caps = dev.get("capabilities") if isinstance(dev, dict) else None
        ver = (caps or {}).get("app_version") or (dev.get("app_version") if isinstance(dev, dict) else None)
        if not isinstance(caps, dict) or not isinstance(caps.get("cards"), dict) or not isinstance(ver, str):
            continue
        if _app_key(ver) > _app_key(current) and (best is None or _app_key(ver) > _app_key(best[0])):
            best = (ver, caps)
    return best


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


# Symbolnamen „satz:name“ im Text einer Vorlage; Satz beginnt mit einem Buchstaben (schließt Uhrzeiten wie 08:00 aus)
_TEMPLATE_ICON_RE = re.compile(r"(?<![\w.:/-])([a-z][a-z0-9_-]*:[a-z0-9][a-z0-9_-]*)(?![\w:/])")


def template_icons(config: Any) -> set[str]:
    """Mögliche Fremdsymbole aus Vorlagen ({{ … }}, {% … %}) in icon-Feldern: alle Namen aus allen Zweigen,
    ohne die Vorlage auszuwerten. Kandidaten – der Aufrufer filtert nach bekannten Symbolsätzen."""
    found: set[str] = set()

    def walk(o: Any) -> None:
        if isinstance(o, dict):
            for k, v in o.items():
                if k == "icon" and isinstance(v, str) and "{" in v:
                    found.update(m for m in _TEMPLATE_ICON_RE.findall(v) if not m.startswith("mdi:"))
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
