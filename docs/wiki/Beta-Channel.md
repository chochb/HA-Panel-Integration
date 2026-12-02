# Beta channel

New versions are published as **beta** first. Stable releases follow once the beta has run without problems.
App and integration have **separate** beta switches: one doesn't need the other.

## Integration (Marketplace / HACS)

- Betas are GitHub **pre-releases** with a version like `0.57.0b1`.
- HACS/Marketplace only offers them if you enable **Show beta versions** for *HA Panel*
  (repository ⋮ › Redownload › toggle *Show beta versions*). Without it you only get stable releases.

## App (per display)

- Each display has the setting **Update channel** (sidebar page **HA Panel** › *System* › *Updates*; German *Update-Kanal*).
  Like other sidebar settings it can also be shown on the device as an entity (`select.<display>_update_channel`).
  - **Stable** – only stable releases.
  - **Beta** – pre-releases too (e.g. `2.27b1`). If the newest stable version is newer than the beta, the
    display gets the stable version.
- Where the beta comes from:
  - Source `https://github.com/chochb/HA-Panel/releases/latest/download`: betas are found automatically
    (newest GitHub pre-release).
  - Any other source: set **Source for beta versions** under Integration › Configure › Source for app updates
    (base URL with `hapanel.json` and `hapanel.apk`). Empty = no betas.
- Going back: install the stable version via the update entity (*Install* with the stable version number), or
  switch the channel back to **Stable** and wait for the next stable release.

## Release flow (maintainer)

1. Build and tag a beta: integration `v0.57.0b1` (manifest `0.57.0b1`), app `v2.27b1` (`versionName = "2.27b1"`,
   `versionCode` +1). The release workflows mark versions ending in `aN`, `bN` or `rcN` as pre-release.
2. Install on the maintainer's displays (channel *Beta*), test.
3. OK → tag the stable version (`v0.57.0`, `v2.27`, `versionCode` +1). Everyone gets it.

Version order: `2.26` < `2.27b1` < `2.27b2` < `2.27`. The app's `versionCode` must rise with every build, betas
included.
