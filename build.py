"""Build the Chrome and Dia extensions from a locally downloaded Koi New Tab source ZIP."""

import argparse
import json
from pathlib import Path
import shutil
import zipfile


ROOT = Path(__file__).resolve().parent
UPSTREAM = "55a23d98c55e6faa6234120cf1ad0de36a3c5cf9"
PROFILE = '<script type="application/json" id="profile">{}</script>'

DIALOG_MARKUP = """  <dialog id="settings" aria-labelledby="settings-title">
    <div class="sheet">
      <h2 id="settings-title">Pond settings</h2>

      <div id="greeting-card" class="stone-card is-active">
        <div class="stone-row">
          <div class="stone-copy">
            <div class="stone-title">Greeting</div>
            <div id="greeting-sub" class="stone-sub">Good evening.</div>
          </div>
          <button id="show-greeting" type="button" role="switch" aria-checked="true" aria-label="Show greeting" class="pond-switch"></button>
        </div>

        <div id="greeting-drawer" class="pond-drawer is-open" aria-hidden="false">
          <div class="pond-drawer-inner">
            <div class="drawer-body">
              <label class="name-row" for="greeting-name">
                <span class="name-label">Name</span>
                <input id="greeting-name" class="pond-input" type="text" maxlength="40" placeholder="Optional (e.g. Juno)" autocomplete="off" spellcheck="false">
              </label>

              <div id="mode-seg" class="pond-seg" data-mode="plain" role="group" aria-label="Greeting style">
                <div class="pond-seg-thumb" aria-hidden="true"></div>
                <button type="button" class="pond-seg-btn" data-seg-mode="plain" aria-pressed="true">Time of day</button>
                <button type="button" class="pond-seg-btn" data-seg-mode="messages" aria-pressed="false">Messages</button>
              </div>

              <div id="messages-drawer" class="pond-drawer" aria-hidden="true">
                <div class="pond-drawer-inner">
                  <div class="messages-wrap">
                    <div class="messages-hint">
                      <span>One per line. Use <code>{name}</code> for your name.</span>
                      <span id="lines-count">0 / 40 lines</span>
                    </div>
                    <textarea id="greeting-lines" rows="5" maxlength="6000" spellcheck="false" placeholder="Take a slow breath, {name}.&#10;Watch the gold koi for a second."></textarea>
                    <div class="messages-bar">
                      <div class="messages-tools">
                        <button type="button" id="clear-lines" class="pond-ghost">Clear all</button>
                        <button type="button" id="reset-lines" class="pond-ghost" hidden>Reset defaults</button>
                      </div>
                      <div class="messages-tools">
                        <button type="button" id="import-yaml" class="pond-ghost">Import .yaml</button>
                        <button type="button" id="export-yaml" class="pond-ghost">Export .yaml</button>
                      </div>
                    </div>
                    <div id="yaml-status" class="yaml-status" role="status" aria-live="polite" hidden></div>
                    <input id="yaml-file" type="file" accept=".yaml,.yml,.txt" hidden>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div id="search-card" class="stone-card">
        <div class="stone-row">
          <div class="stone-copy">
            <div class="stone-title">Search bar</div>
            <div class="stone-sub is-muted">Uses your browser’s default search engine</div>
          </div>
          <button id="show-search" type="button" role="switch" aria-checked="false" aria-label="Show search bar" class="pond-switch"></button>
        </div>
      </div>

      <div class="actions">
        <button type="button" id="cancel">Cancel</button>
        <button type="button" id="save">Save</button>
      </div>
    </div>
  </dialog>"""


def replace_once(text, original, replacement):
    if text.count(original) != 1:
        raise ValueError("Unexpected upstream code. Use the Koi source ZIP linked in the README.")
    return text.replace(original, replacement, 1)


def replace_range(text, start_marker, end_marker, replacement):
    start = text.index(start_marker)
    end = text.index(end_marker, start) + len(end_marker)
    return text[:start] + replacement + text[end:]


def build(source, browser=None):
    with zipfile.ZipFile(source) as archive:
        if archive.comment.decode("ascii", errors="replace") != UPSTREAM:
            raise ValueError("Use the pinned Koi source ZIP linked in the README.")
        layout, pond = (
            archive.read(f"koi-newtab-{UPSTREAM}/{name}").decode("utf-8")
            for name in ("index.html", "pond.js")
        )

    if layout.count(PROFILE) != 1:
        raise ValueError("The upstream ZIP must contain an unpersonalized Koi page.")
    layout = replace_once(layout, "<title>New Tab</title>", "<title>Koi Pond</title>")
    layout = replace_once(layout, ' action="https://search.brave.com/search"', "")
    layout = replace_once(layout, "form-action https:", "form-action 'none'")
    layout = replace_once(layout, "Search the web with Brave", "Search the web")
    layout = replace_once(layout, "<h1></h1>", "<h1 hidden></h1>")
    layout = replace_once(layout, '<form id="search"', '<form id="search" hidden')
    layout = replace_once(layout, 'aria-label="Greeting settings"', 'aria-label="Pond settings"')
    layout = replace_once(
        layout,
        "  </style>",
        '  </style>\n  <link rel="stylesheet" href="settings.css">',
    )
    layout = replace_range(
        layout,
        '  <dialog id="settings" aria-labelledby="settings-title">',
        "  </dialog>",
        DIALOG_MARKUP,
    )
    layout = replace_once(
        layout,
        '  <script src="pond.js" defer></script>',
        '  <script src="pond.js" defer></script>\n'
        '  <script src="display.js" defer></script>\n'
        '  <script src="search.js" defer></script>',
    )
    layout = replace_once(
        layout,
        "    </form>",
        '    </form>\n    <p id="search-status" role="status" hidden></p>',
    )

    # Remove upstream Helium search handler (replaced by search.js + chrome.search.query)
    start = pond.index("const searchForm =")
    end = pond.index("function greetings", start)
    pond = pond[:start] + pond[end:]

    # Wire dynamic custom display name into time-of-day, rotating deck, and custom lines
    pond = replace_once(
        pond,
        "const NAME = profile.name || 'friend';",
        "function readSavedName() {\n"
        "  try {\n"
        "    const raw = JSON.parse(localStorage.getItem('greeting') || '{}').name;\n"
        "    return typeof raw === 'string' ? raw.trim().slice(0, 40) : '';\n"
        "  } catch {\n"
        "    return '';\n"
        "  }\n"
        "}",
    )
    pond = replace_once(
        pond,
        "function greetings(hour) {",
        "function greetings(hour, customName) {\n"
        "  const NAME = customName ?? (readSavedName() || profile.name || 'friend');",
    )
    pond = replace_once(
        pond,
        "function timeGreeting(hour) {\n"
        "  return hour < 5 ? 'Good night.' : hour < 12 ? 'Good morning.'\n"
        "    : hour < 18 ? 'Good afternoon.' : 'Good evening.';\n"
        "}",
        "function timeGreeting(hour, customName) {\n"
        "  const who = (customName ?? readSavedName()).trim();\n"
        "  const base = hour < 5 ? 'Good night' : hour < 12 ? 'Good morning'\n"
        "    : hour < 18 ? 'Good afternoon' : 'Good evening';\n"
        "  return who ? `${base}, ${who}.` : `${base}.`;\n"
        "}",
    )
    pond = replace_once(
        pond,
        "const mode = ['rotate', 'plain', 'custom'].includes(saved.mode) ? saved.mode : 'rotate';",
        "const mode = ['rotate', 'plain', 'custom'].includes(saved.mode) ? saved.mode : 'plain';",
    )
    pond = replace_once(
        pond,
        "return {mode, lines};",
        "const name = typeof saved.name === 'string' ? saved.name.trim().slice(0, 40) : '';\n"
        "    return {mode, name, lines};",
    )
    pond = replace_once(
        pond,
        "return {mode: 'rotate', lines: []};",
        "return {mode: 'plain', name: '', lines: []};",
    )
    pond = replace_once(
        pond,
        "function greet() {\n  const hour = new Date().getHours();",
        "function greet() {\n"
        "  const hour = new Date().getHours();\n"
        "  const NAME = readSavedName() || profile.name || 'friend';",
    )

    # Hand off settings dialog management to display.js
    pond = replace_range(
        pond,
        "const tune = document.querySelector('#tune');",
        "settingsDialog.addEventListener('close', () => tune.focus());",
        "window.__koi = {greetings, timeGreeting, greetingSettings, greet};",
    )

    # Ignore pond ripple clicks inside the settings dialog
    pond = replace_once(
        pond,
        "event.target.closest('main,button')",
        "event.target.closest('main,button,dialog')",
    )

    if browser == "both":
        for target in ("chrome", "dia"):
            write_extension(ROOT / "dist" / target, target, layout, pond)
    else:
        output = ROOT / "dist" / browser if browser else ROOT / "dist"
        write_extension(output, browser or "dia", layout, pond)


def write_extension(output, browser, layout, pond):
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    if browser == "dia":
        manifest.update(
            name="Koi New Tab for Dia",
            background={"service_worker": "background.js"},
            commands={"open-koi": {"description": "Open Koi in a new tab"}},
        )
        manifest["permissions"].append("tabs")
        shutil.copyfile(ROOT / "background.js", output / "background.js")
    else:
        (output / "background.js").unlink(missing_ok=True)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (output / "index.html").write_text(layout, encoding="utf-8")
    (output / "pond.js").write_text(pond, encoding="utf-8")
    for name in ("display.js", "search.js", "settings.css"):
        shutil.copyfile(ROOT / name, output / name)
    print(f"Load unpacked in {browser.title()}: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_zip", type=Path)
    parser.add_argument(
        "--browser", choices=("chrome", "dia", "both"),
        help="choose what to build (default: Dia in dist/ for existing installs)",
    )
    arguments = parser.parse_args()
    try:
        build(arguments.source_zip, arguments.browser)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
