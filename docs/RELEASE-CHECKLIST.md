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
- ○ **LICENSE** wählen und einchecken (Vorschlag: Apache-2.0 oder MIT; Wake-Word-Modelle sind Apache-2.0)
- ○ Im `validate.yml` den HACS-Job aktivieren (`if: false` entfernen), nach Veröffentlichung grün
- ○ **GitHub-Release** mit Tag = manifest-Version (z. B. `v0.56.5`); HACS bietet Releases als Versionen an
- ○ Optional später: Aufnahme in HACS-Default (PR an `hacs/default`), braucht grüne HACS-Action und Release
- ○ Hinweis: Beispiel `http://192.0.2.10:8790/dist` in den Optionen (config_flow.py) ist privat, durch GitHub-URL ersetzen

## hapanel (App)

- ○ Repo öffentlich, LICENSE
- ○ GitHub Sponsors: Profil in Prüfung; `.github/FUNDING.yml` (`github: chochb`) und Badges liegen bereit
- ○ **Release-Build signiert** (eigener Release-Key, nicht Debug); Key-Wechsel heißt Neuinstallation auf allen Displays,
  daher vor dem ersten öffentlichen Release festlegen. Heute: Keystore `~/.android/hapanel-signing.keystore` auf Jarvis
  mit Passwort `android` (steht im Code) – Datei geheim halten und sichern, sonst keine Updates mehr möglich
- ○ GitHub-Release je Version mit Assets `hapanel.json`, `hapanel.apk` (universell) und `hapanel-<abi>.apk`
  (Feld `abis` in hapanel.json) – Pfad `…/releases/latest/download/` passt dann zur Option „Quelle für App-Updates“
- ○ Optional: Workflow, der beim Tag baut, signiert und die Assets hochlädt
- ○ Optional: Standardquelle in der Integration auf GitHub-Releases setzen (heute leer = Dateien von Hand)
- ○ Secret `CLAUDE_CODE_OAUTH_TOKEN` + Label `ai-build` anlegen, falls die KI-Kartenbauten genutzt werden sollen

## hapanel-dev

- Bleibt privat (interne IPs, Jarvis, Tokens-Pfade). Kein Release.

## Wiki

- `docs/wiki/*.md` sind die Wiki-Seiten. GitHub-Wiki ist für private Repos (Free) nicht verfügbar.
  Nach dem Öffentlichschalten: Wiki aktivieren, erste Seite anlegen, dann
  `git clone https://github.com/chochb/hapanel-integration.wiki.git` und `docs/wiki/*` hineinkopieren und pushen.
  Danach `HELP_URL` in `frontend/hapanel-panel.js` auf `…/wiki` umstellen (optional).
