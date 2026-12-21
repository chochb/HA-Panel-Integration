# Security

HA Panel uses its own restricted Home Assistant user, a key per display, and adb only while it is needed.

![Security layers](../images/wiki/security-layers.svg)

## At a glance

1. **HA user “HA Panel”:** normal user (no admin), local login only. Each display has its own token.
2. **Approval:** an unknown display gets nothing until you approve it under *Discovered*.
3. **Key:** every approved display gets a random key; Home Assistant stores only its SHA-256.
4. **adb:** off in normal operation; opened only for installs, updates and remote maintenance.
5. **Network:** the app talks only to your Home Assistant. Internet only for photo and weather functions you enable.
6. **Local settings:** optionally locked on the display (only without connection, with PIN, or never), see [Display settings](Display-Settings.md#local-settings-access).

> [!IMPORTANT]
> Approve only displays you set up yourself. A display signing in with a known ID but without the right key is held back and reported.

## Typical situations

| If … | then … |
|---|---|
| a new display signs in | it waits under *Discovered* (no device, no entities, no commands) |
| you set it up with the wizard | key and token are assigned in advance, no extra approval |
| you revoke its token (profile › refresh tokens) | only that display is disconnected |
| a known ID signs in without a key | repair *“sign-in without a valid key”*; the connected display stays connected |
| you reject a display | it is not offered again until Home Assistant restarts |

<details>
<summary>Home Assistant user and tokens</summary>

- The integration creates and manages **one HA user “HA Panel”**.
- Each display gets its **own refresh token** `HA Panel: <display>` and fetches short-lived access tokens via `/auth/token`.
- If the user is missing, the integration creates it again and moves the displays over at their next sign-in.

</details>

<details>
<summary>adb</summary>

- The integration has its own adb key (`/config/.storage/hapanel_adbkey`), confirmed once on the display
  (“Always allow from this computer”).
- In normal operation the **app switches adb off**. The integration opens it only when needed and the app closes it
  again (fallback after 30 minutes without Home Assistant).
- The adb state can be seen and switched under **System › Remote maintenance**.
- From integration 3.2.0b1, adb switched on by hand closes again by itself after **adb closes after** (default 60 minutes, 0 = stays on). The switch shows the time in the attribute *off_at*. Installs and updates are not affected. Displays with their own adb port (set by another app such as Glassworks) have no limit.

</details>

<details>
<summary>App packages and network</summary>

- APKs are installed only if the SHA-256 in `hapanel.json` matches the file, and only from the source you configured.
- The app uses WebSocket and REST on the same URL as the Home Assistant frontend.
- Optional internet access: screensaver photos (Openverse, picsum, Pixabay with your key) and weather photos.

</details>
