# Checkliste öffentliches Release (HACS)

Stand 29.11.2026. ✓ = erfüllt, ○ = offen (Maintainer / Release-Thread).

## hapanel-integration (HACS-Kategorie Integration)

- ✓ `hacs.json` im Root (`name`, `homeassistant: 2025.1.0`, `render_readme`)
- ✓ `custom_components/hapanel/manifest.json`: domain, name, version, documentation, issue_tracker, codeowners
- ✓ Genau eine Integration unter `custom_components/`
- ✓ hassfest-Workflow (`.github/workflows/validate.yml`)
- ✓ Brand-Icons lokal (`custom_components/hapanel/brand/`)
- ○ Repo **öffentlich** schalten (HACS liest nur öffentliche Repos)
- ○ Repo-Beschreibung und Topics setzen (z. B. `home-assistant`, `hacs`, `shelly`, `wall-display`, `lovelace`)
- ✓ LICENSE: MIT (Entscheidung 29.11.2026, alle Repos)
- ○ Im `validate.yml` den HACS-Job aktivieren (`if: false` entfernen), nach Veröffentlichung grün
- ○ **GitHub-Release** mit Tag = manifest-Version (z. B. `v0.56.5`); HACS bietet Releases als Versionen an
- ○ Optional später: Aufnahme in HACS-Default (PR an `hacs/default`), braucht grüne HACS-Action und Release
- ○ Hinweis: Beispiel `http://192.0.2.10:8790/dist` in den Optionen (config_flow.py) ist privat, durch GitHub-URL ersetzen

## hapanel (App)

- ✓ LICENSE MIT (Wake-Word-Modelle bleiben Apache-2.0)
- ○ Repo öffentlich
- ○ GitHub Sponsors: Profil in Prüfung; `.github/FUNDING.yml` (`github: chochb`) und Badges liegen bereit
- ✓ Signatur ab App 2.26 ohne Passwort im Code (Umgebung `HAPANEL_KEYSTORE_PASSWORD` bzw. `~/.android/hapanel-signing.properties`)
- ○ Maintainer: Keystore-Passwort auf Jarvis ändern, properties-Datei anlegen, Keystore + Passwort sichern (Passwortmanager)
- ○ Maintainer: Secrets `HAPANEL_KEYSTORE_B64` und `HAPANEL_KEYSTORE_PASSWORD` im Repo hapanel
- ✓ Workflow `release.yml`: Tag `v<versionName>` → signierter Build, Release mit `hapanel.json`, `hapanel.apk`, `hapanel-<abi>.apk`
- ○ Optional: Standardquelle in der Integration auf GitHub-Releases setzen (heute leer = Dateien von Hand)
- ○ Secret `CLAUDE_CODE_OAUTH_TOKEN` + Label `ai-build` anlegen, falls die KI-Kartenbauten genutzt werden sollen

## hapanel-dev

- Bleibt privat (interne IPs, Jarvis, Tokens-Pfade). Kein Release.

## Wiki

- `docs/wiki/*.md` sind die Wiki-Seiten. GitHub-Wiki ist für private Repos (Free) nicht verfügbar.
  Nach dem Öffentlichschalten: Wiki aktivieren, erste Seite anlegen, dann
  `git clone https://github.com/chochb/hapanel-integration.wiki.git` und `docs/wiki/*` hineinkopieren und pushen.
  Danach `HELP_URL` in `frontend/hapanel-panel.js` auf `…/wiki` umstellen (optional).
