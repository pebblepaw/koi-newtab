"""Build the Dia extension from a locally downloaded Koi New Tab source ZIP."""

import argparse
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


def build(source):
    with zipfile.ZipFile(source) as archive:
        if archive.comment.decode("ascii", errors="replace") != UPSTREAM:
            raise ValueError("Use the pinned Koi source ZIP linked in the README.")
        layout, pond = (
            archive.read(f"koi-newtab-{UPSTREAM}/{name}").decode("utf-8")
            for name in ("index.html", "pond.js")
        )

    if layout.count(PROFILE) != 1:
        raise ValueError("The upstream ZIP must contain an unpersonalized Koi page.")
    layout = replace_once(layout, ' action="https://search.brave.com/search"', "")
    layout = replace_once(layout, "form-action https:", "form-action 'none'")
    layout = replace_once(layout, "Search the web with Brave", "Search the web")
    layout = replace_once(layout, 'type="search" required', 'type="search" autofocus required')
    layout = replace_once(
        layout,
        '  <script src="pond.js" defer></script>',
        '  <script src="search.js" defer></script>\n  <script src="pond.js" defer></script>',
    )
    layout = replace_once(
        layout,
        "    </form>",
        '    </form>\n    <p id="search-status" role="status" hidden></p>',
    )

    start = pond.index("const searchForm =")
    end = pond.index("function greetings", start)
    pond = pond[:start] + pond[end:]

    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    (output / "index.html").write_text(layout, encoding="utf-8")
    (output / "pond.js").write_text(pond, encoding="utf-8")
    for name in ("manifest.json", "background.js", "search.js"):
        shutil.copyfile(ROOT / name, output / name)
    print(f"Load unpacked in Dia: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_zip", type=Path)
    arguments = parser.parse_args()
    try:
        build(arguments.source_zip)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
