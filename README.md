# Koi New Tab for Chrome & Dia

An unofficial Chrome and Dia extension port of [`aliplfrh/koi-newtab`](https://github.com/aliplfrh/koi-newtab), the interactive ASCII koi pond originally built for the Helium browser. Click the water to send ripples across the pond. No background desktop app, no `chrome://flags` hack, no profile scraping, and no outbound network requests.

<p align="center">
  <img width="960" alt="Clicking the interactive ASCII koi pond sends ripples across the water" src="demo.gif" />
</p>

## What changed from the original

The original [`aliplfrh/koi-newtab`](https://github.com/aliplfrh/koi-newtab) was built specifically for Helium. It runs a local Python/Tkinter app (`Koi.exe` / `koi.py`) that reads Helium's profile, display name, bookmarks, shortcuts, and search engine, then hooks into `chrome://flags/#custom-ntp`. By default it opens with the full rotating greeting deck, an always-visible search bar, and Helium bookmark shortcuts, and its settings dialog only switches greeting modes.

This port reworks it as a standalone Manifest V3 extension for Chrome and Dia:

| Area | Original (`aliplfrh/koi-newtab`) | This port (`pebblepaw/koi-newtab`) |
| --- | --- | --- |
| Runtime | Local Python/Tkinter app + `chrome://flags/#custom-ntp` | Native Manifest V3 extension (`dist/chrome` and `dist/dia`) |
| Default new tab | Rotating greeting deck, search bar, bookmark shortcuts | Quiet time-of-day greeting, search bar hidden, open pond |
| Pond settings | Greeting mode only (rotate / time of day / custom lines) | Nested Bento Stones card with independent greeting & search toggles, custom display name, and an editable message list |
| Search | Hardcoded Brave fallback / Helium profile scrape | Your browser's actual default search engine via `chrome.search.query` |
| Data access | Reads Helium profile, display name, bookmarks, and shortcuts | Local-only, zero profile scraping, strict `connect-src 'none'` CSP |

## Pond settings

Click the sliders icon in the bottom-right corner of any new tab to customize the pond:

<table align="center">
  <tr>
    <td align="center">
      <img src="docs/assets/pond-settings-time.png" width="460" alt="Pond settings card showing Greeting with custom name and Search bar toggle" />
    </td>
    <td align="center">
      <img src="docs/assets/pond-settings-messages.png" width="460" alt="Pond settings card expanded to the editable Messages list with YAML import and export" />
    </td>
  </tr>
</table>

- **Independent toggles:** show or hide the greeting and the in-page search bar separately. New installs open with a quiet time-of-day greeting and the search bar hidden so the pond has room to breathe.
- **Custom display name:** type your own name directly in the card (for example, `Good evening, Juno.`) without importing anything from your browser profile.
- **Time of day or editable Messages:** keep a calm time-of-day greeting, or switch to **Messages** to preview and edit the rotating pond lines directly (use `{name}` wherever you want your name inserted, click **Clear all** to write from scratch, or **Reset defaults** anytime).
- **Optional YAML backup (power users):** drag and drop a `.yaml` file straight onto the Messages box (or set `SHOW_YAML_BUTTONS = true` in `display.js` to show Import/Export buttons) if you like backing up your lines in a text editor:

```yaml
name: "Juno"
lines:
  - "Take a slow breath, {name}."
  - "Watch the gold koi for a second."
  - "Tiny wins count too."
```

## Build and install

Because `aliplfrh/koi-newtab` does not declare a reuse license, this repository does not redistribute upstream source files. Instead, `build.py` builds `dist/chrome` and `dist/dia` locally from a separately downloaded, pinned copy of the upstream archive.

Requires **Python 3.9+**.

### 1. Download the pinned upstream source ZIP

Download the pinned archive from `aliplfrh/koi-newtab`:

```text
https://github.com/aliplfrh/koi-newtab/archive/55a23d98c55e6faa6234120cf1ad0de36a3c5cf9.zip
```

### 2. Build locally

Run `build.py` for the browser you use (or both):

```bash
python3 build.py /path/to/koi-newtab-source.zip --browser chrome
python3 build.py /path/to/koi-newtab-source.zip --browser dia
python3 build.py /path/to/koi-newtab-source.zip --browser both
```

This writes unpacked extension folders to `dist/chrome` and/or `dist/dia`.

### 3. Load in Chrome

1. Open `chrome://extensions`.
2. Turn on **Developer mode** (top-right).
3. Click **Load unpacked** and select `dist/chrome`.
4. Press `Cmd+T` (`Ctrl+T`) to open a new tab. Choose **Keep it** if Chrome asks to confirm the new-tab override.

Chrome keeps native address-bar focus on `Cmd+T`, so you can start typing a URL or search query immediately.

### 4. Load in Dia

1. Open `dia://extensions`.
2. Turn on **Developer mode** (top-right).
3. Click **Load unpacked** and select `dist/dia`.

The sidebar **+ New** button opens the pond automatically. For instant `Cmd+T` access:

1. Open **Dia -> Settings -> Shortcuts** and rebind Dia's built-in **New Tab** shortcut to something else (or clear it).
2. Open `dia://extensions/shortcuts`.
3. Assign `Cmd+T` to **Open Koi in a new tab** with scope **In Dia**.
4. Press `Cmd+L` anytime you want Dia's native command bar and autocomplete.

## Search behavior

If you enable the optional in-page search bar in Pond settings, queries submit through `chrome.search.query` using whatever default search engine you already configured in Chrome or Dia. Nothing is hardcoded to Brave.

## Permissions and privacy

Everything runs locally inside the extension. There is **no telemetry, no analytics, no profile or bookmark scraping, and no outbound network code**. Both builds enforce a strict Content Security Policy (`connect-src 'none'`).

| Browser | Permissions requested | Why |
| --- | --- | --- |
| Chrome | `search` | Powers the optional in-page search bar using your default search engine. |
| Dia | `search`, `tabs` | `search` powers the optional search bar. `tabs` is used only to catch Dia's internal start page when you click the sidebar `+ New` button and redirect it to the pond. Tab URLs are never stored or sent anywhere. |

## Credits

The interactive ASCII koi pond, animation, and original greeting deck were created by [`aliplfrh/koi-newtab`](https://github.com/aliplfrh/koi-newtab). This repository contains the Chrome and Dia extension integration, Pond settings UI, and local build script.
