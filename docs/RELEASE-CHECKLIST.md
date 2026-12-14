# Checkliste öffentliches Release (HACS)

Stand 29.11.2026. ✓ = erfüllt, ○ = offen (Maintainer / Release-Thread).

## hapanel-integration (HACS-Kategorie Integration)

- ✓ `hacs.json` im Root (`name`, `homeassistant: 2025.1.0`, `render_readme`)
- ✓ `custom_components/hapanel/manifest.json`: domain, name, version, documentation, issue_tracker, codeowners
- ✓ Genau eine Integration unter `custom_components/`
- ✓ hassfest-Workflow (`.github/workflows/validate.yml`)
- ✓ Brand-Icons lokal (`custom_components/hapanel/brand/`)
- ✓ Repo öffentlich (HA-Panel-Integration, 29.11.2026)
- ○ Repo-Beschreibung und Topics setzen (z. B. `home-assistant`, `hacs`, `shelly`, `wall-display`, `lovelace`)
- ✓ LICENSE: MIT (Entscheidung 29.11.2026, alle Repos)
- ✓ HACS-Prüfung in `validate.yml` aktiv
- ○ **GitHub-Release** mit Tag = manifest-Version (z. B. `v0.56.5`); HACS bietet Releases als Versionen an
- ○ Optional später: Aufnahme in HACS-Default (PR an `hacs/default`), braucht grüne HACS-Action und Release
- ✓ Historie bereinigt (E-Mail, IPs, MACs, Vorname), neue Repos HA-Panel / HA-Panel-Integration (29.11.2026)
- ✓ HA 2026.11: HACS heißt jetzt Marketplace (Einstellungen › Marketplace › Über Link hinzufügen), `hacs.json` bleibt Pflicht

## hapanel (App)

- ✓ LICENSE MIT (Wake-Word-Modelle bleiben Apache-2.0)
- ✓ Repo öffentlich (HA-Panel)
- ○ GitHub Sponsors: Profil in Prüfung; `.github/FUNDING.yml` (`github: chochb`) und Badges liegen bereit
- ✓ Signatur ab App 2.26 ohne Passwort im Code (Umgebung `HAPANEL_KEYSTORE_PASSWORD` bzw. `~/.android/hapanel-signing.properties`)
- ○ Maintainer: Keystore-Passwort auf Jarvis ändern, properties-Datei anlegen, Keystore + Passwort sichern (Passwortmanager)
- ○ Maintainer: Secrets `HAPANEL_KEYSTORE_B64` und `HAPANEL_KEYSTORE_PASSWORD` im Repo hapanel
- ✓ Workflow `release.yml`: Tag `v<versionName>` → signierter Build, Release mit `hapanel.json`, `hapanel.apk`, `hapanel-<abi>.apk`
- ○ Optional: Standardquelle in der Integration auf GitHub-Releases setzen (heute leer = Dateien von Hand)
- ○ Secret `CLAUDE_CODE_OAUTH_TOKEN` + Label `ai-build` anlegen, falls die KI-Kartenbauten genutzt werden sollen

## Beta-Kanal (ab 0.57.0 / App 2.27)

- Neue Versionen zuerst als Beta: Integration `v0.57.0b1`, App `v2.27b1` (versionCode +1). `release.yml` beider Repos
  macht aus `aN`/`bN`/`rcN` ein Pre-Release.
- Integration: HACS zeigt Pre-Releases nur mit „Beta-Versionen anzeigen“.
- App: Displays mit Update-Kanal = Beta (Seitenleiste › Wartung) bekommen das neueste Pre-Release (GitHub-Quelle automatisch,
  sonst Option „Quelle für Beta-Versionen“). Beta nur, wenn neuer als stabil.
- Nach OK des Maintainers: stabile Version taggen. Details: `docs/wiki/Beta-Channel.md`.

## hapanel-dev

- Bleibt privat (interne IPs, Jarvis, Tokens-Pfade). Kein Release.

## Wiki

- `docs/wiki/*.md` sind die Wiki-Seiten (Quelle). `python tools/sync_wiki.py` kopiert sie samt `docs/images/wiki`
  in die Integration (Wiki in HA, Test `test_wiki`).
- **Bei jedem Stable** (nicht bei Betas, das Wiki ist öffentlich): GitHub-Wiki aus `main` nachziehen –
  `git clone https://github.com/chochb/HA-Panel-Integration.wiki.git w`, dann `python tools/publish_wiki.py w`
  (kopiert `docs/wiki/*.md`, entfernt `.md` aus Seitenlinks – sonst zeigt GitHub Rohtext – und setzt Bildpfade
  auf raw.githubusercontent.com), committen (Autor chochb noreply) und pushen. NICHT von Hand kopieren. Danach prüfen, dass keine Seite mehr von `main` abweicht.
