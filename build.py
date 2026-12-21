"""Build the Chrome and Dia extensions from a locally downloaded Koi New Tab source ZIP."""

import argparse
import json
from pathlib import Path
import shutil
import zipfile


ROOT = Path(__file__).resolve().parent
UPSTREAM = "55a23d98c55e6faa6234120cf1ad0de36a3c5cf9"
PROFILE = '<script type="application/json" id="profile">{}</script>'


def replace_once(text, original, replacement):
    if text.count(original) != 1:
        raise ValueError("Unexpected upstream code. Use the Koi source ZIP linked in the README.")
    return text.replace(original, replacement, 1)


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
    layout = replace_once(layout, '<h2 id="settings-title">Greeting</h2>',
                          '<h2 id="settings-title">Pond settings</h2>')
    layout = replace_once(
        layout,
        '      <p>Pick what the pond says when you open a tab.</p>',
        '      <fieldset>\n'
        '        <legend>Display</legend>\n'
        '        <label><input id="show-greeting" type="checkbox"> Show greeting</label>\n'
        '        <label><input id="show-search" type="checkbox"> Show search bar</label>\n'
        '      </fieldset>\n'
        '      <div id="greeting-options" hidden>',
    )
    layout = replace_once(
        layout,
        '      <div class="actions">',
        '      </div>\n      <div class="actions">',
    )
    layout = replace_once(
        layout,
        '.sheet input[type=radio]',
        '.sheet input[type=radio], .sheet input[type=checkbox]',
    )
    layout = replace_once(
        layout,
        '  <script src="pond.js" defer></script>',
        '  <script src="display.js" defer></script>\n'
        '  <script src="search.js" defer></script>\n'
        '  <script src="pond.js" defer></script>',
    )
    layout = replace_once(
        layout,
        "    </form>",
        '    </form>\n    <p id="search-status" role="status" hidden></p>',
    )

    start = pond.index("const searchForm =")
    end = pond.index("function greetings", start)
    pond = pond[:start] + pond[end:]
    pond = replace_once(pond, "saved.mode : 'rotate'", "saved.mode : 'plain'")
    pond = replace_once(pond, "return {mode: 'rotate', lines: []}", "return {mode: 'plain', lines: []}")
    pond = replace_once(pond, "?.value || 'rotate'", "?.value || 'plain'")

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
    for name in ("display.js", "search.js"):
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
