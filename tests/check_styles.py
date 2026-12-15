"""Run with system Python and PyGObject against unpacked build output."""

import argparse
from pathlib import Path

import gi


def check_gtk(themes, version):
    gi.require_version("Gtk", version)
    from gi.repository import Gtk

    Gtk.init()
    errors = []
    for theme in themes:
        names = ["gtk.css", "gtk-dark.css"]
        if version == "4.0":
            names.append("colors.css")
        for name in names:
            path = theme / f"gtk-{version}" / name
            provider = Gtk.CssProvider()
            provider.connect(
                "parsing-error",
                lambda _, section, error, path=path: errors.append(
                    f"{path}: {error.message}"
                ),
            )
            provider.load_from_path(str(path))
    if errors:
        raise SystemExit("\n".join(errors))


def check_shell(themes):
    gi.require_version("St", "51")
    from gi.repository import Gio, St

    for theme in themes:
        path = theme / "gnome-shell/gnome-shell.css"
        if not St.Theme().load_stylesheet(Gio.File.new_for_path(str(path))):
            raise SystemExit(f"Failed to load {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("component", choices=["3.0", "4.0", "shell"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    themes = [p.parent for p in args.output.resolve().glob("*/index.theme")]
    if not themes:
        parser.error("No themes found")
    if args.component == "shell":
        check_shell(themes)
    else:
        check_gtk(themes, args.component)
    print(f"{args.component} passed for {len(themes)} themes")
