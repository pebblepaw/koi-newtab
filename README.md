# Koi New Tab for Dia

An unofficial Dia implementation of [Koi New Tab by aliplfrh](https://github.com/aliplfrh/koi-newtab), the animated ASCII pond originally made for Helium.

![Clicking the animated koi pond in Dia sends ripples across the water](demo.gif)

Open the pond with a keyboard shortcut and type straight into its search box once the page is ready. For **⌘T**, bind Koi’s command in Dia and move Dia’s built-in New Tab action to another key. This opens the pond directly. The sidebar’s **+ New** button uses a redirect from Dia’s built-in start page, so it can take a moment longer.

## Install on macOS

1. Clone or download this repository. Download the [pinned Koi source ZIP from the original repository](https://github.com/aliplfrh/koi-newtab/archive/55a23d98c55e6faa6234120cf1ad0de36a3c5cf9.zip).
2. From this repository’s folder, run `python3 build.py /path/to/koi-newtab-source.zip`. Keep this folder in a permanent location.
3. Open `dia://extensions`, turn on **Developer mode**, select **Load unpacked**, and choose the generated `dist` folder.
4. To use **⌘T**, first go to **Dia → Settings → Shortcuts**, then change **New Tab** to an unused shortcut such as **⌃⌘T**. Open `dia://extensions/shortcuts` and set **Open Koi in a new tab** to **⌘T**, with scope **In Dia**. A different shortcut can be assigned without moving Dia’s built-in shortcut.
5. If you use several Dia profiles, check the extension and its shortcut in each profile where you want Koi.

## Privacy

The animation and greeting settings run locally. The extension includes no telemetry, live search suggestions, or profile import. It passes a query to Dia’s default search engine only when you submit it. The `tabs` permission lets the extension recognize Dia’s internal start page for the sidebar button. It does not store or transmit tab URLs.

## Credits

The pond, animation, and original page belong to [aliplfrh’s Koi New Tab](https://github.com/aliplfrh/koi-newtab). This repository contains the Dia integration. The build reads your separate upstream download and generates the extension locally.
