# Beta channel

New versions come out as **beta** first. Choose per display whether it gets betas; the integration has its own switch.

![Beta and stable](../images/wiki/beta-flow.svg)

## Set it up

1. **App:** sidebar **HA Panel** › display › **System › Updates** › **Update channel** = *Beta*.
2. **Integration:** Marketplace/HACS › *HA Panel* › ⋮ › Redownload › **Show beta versions**.
3. New versions appear as updates in Home Assistant (`update.<display>_app`, `update.ha_panel`). Install them there.

> [!TIP]
> Put one display on *Beta* and keep the others on *Stable*. New displays get the channel most of your displays use.

## Typical setups

| If … | then … |
|---|---|
| a display is on *Stable* | it gets only stable releases |
| a display is on *Beta* | it gets pre-releases too (e.g. `3.0b6`) |
| a stable version is newer than the beta | the beta display gets the stable version |
| you want to go back | install the stable version via the update entity, or switch to *Stable* and wait for the next release |

## In detail

<details>
<summary>Where betas come from</summary>

- Source `https://github.com/chochb/HA-Panel/releases/latest/download`: betas are found automatically (newest GitHub pre-release).
- Any other source: set **Source for beta versions** under Integration › Configure › Source for app updates
  (base URL with `hapanel.json` and `hapanel.apk`). Empty = no betas.
- The update channel can also be an entity on the device (`select.<display>_update_channel`).

</details>

<details>
<summary>Version order and release flow (maintainer)</summary>

Version order: `2.53` < `3.0b1` < `3.0b2` < `3.0`. Integration betas look like `3.0.0b1`.

1. Build and tag a beta: integration `v3.0.0b1` (manifest), app `v3.0b1` (`versionName`, `versionCode` +1).
   Versions ending in `aN`, `bN` or `rcN` become pre-releases.
2. Install on displays with channel *Beta*, test.
3. OK → tag the stable version. Everyone gets it. The app's `versionCode` rises with every build, betas included.

</details>
