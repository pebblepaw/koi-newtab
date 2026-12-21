# Koi New Tab for Chrome and Dia

An unofficial Chrome and Dia implementation of [Koi New Tab by aliplfrh](https://github.com/aliplfrh/koi-newtab), the animated ASCII pond originally made for Helium. Click the water to make ripples. The pond runs locally.

![Clicking the animated koi pond in Dia sends ripples across the water](demo.gif)

## Install

1. Clone or download this repository and keep the folder somewhere permanent. Get the [pinned Koi source ZIP from the original repository](https://github.com/aliplfrh/koi-newtab/archive/55a23d98c55e6faa6234120cf1ad0de36a3c5cf9.zip).
2. Run `python3 build.py /path/to/koi-newtab-source.zip --browser chrome` or use `--browser dia`. Use `--browser both` to build both. Python 3.9 or later is required.
3. Open `chrome://extensions` in Chrome or `dia://extensions` in Dia. Turn on **Developer mode**, click **Load unpacked**, and choose `dist/chrome` or `dist/dia`.

### Chrome

Press **⌘T** on Mac or **Ctrl+T** on Windows or Linux. Chrome replaces its new-tab page directly. Choose **Keep it** if Chrome asks you to confirm the replacement. Start typing in Chrome’s focused address bar for its native autocomplete. If another new-tab extension controls the page, disable that extension to use Koi.

### Dia

The sidebar’s **+ New** button opens the pond via a redirect. For faster **⌘T** access, open **Dia → Settings → Shortcuts** and give the built-in **New Tab** action a different shortcut. Then open `dia://extensions/shortcuts` and assign **⌘T** to **Open Koi in a new tab** with scope **In Dia**. Dia gives focus to the page when Koi opens. Press **⌘L** to focus Dia’s command bar for native autocomplete. If you use multiple profiles, check the extension and shortcut in each profile where you want Koi.

## Pond settings

New installations show a time-of-day greeting with the search bar hidden. Use the sliders button at the bottom right to change the greeting or show the search bar, then click **Save**. The optional search box submits a query when you press Enter. The browser address bar provides native URL and history autocomplete.

## Privacy

Both builds keep the animation and greeting settings local, with no telemetry, live suggestions, or profile import. The pond sends a query to your browser’s default search provider when you submit it.

Chrome needs only the search permission. Dia also needs the tabs permission to recognize its internal start page for the sidebar redirect. The extension does not store or transmit tab URLs.

## Credits

The original pond, animation, and page are from [aliplfrh’s Koi New Tab](https://github.com/aliplfrh/koi-newtab). This repository contains the browser integration. The build uses your separate upstream download to generate the extension locally.
