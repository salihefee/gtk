#!/usr/bin/env python3
"""Build a local theme or install a zip produced by this fork."""

import argparse
import io
import os
import subprocess
import sys
import zipfile
from pathlib import Path


def link_colors(theme: Path):
    target = theme / "gtk-4.0/colors.css"
    if not target.is_file():
        raise FileNotFoundError(target)
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    link = config / "gtk-4.0/gtk.css"
    link.parent.mkdir(parents=True, exist_ok=True)
    if link.is_symlink() and link.resolve() == target.resolve():
        return
    if link.exists() or link.is_symlink():
        raise FileExistsError(
            f"Keeping existing {link}. Review it before using --link."
        )
    link.symlink_to(target.absolute())
    print(f"Linked {link} to {target}")


def extract_theme(archive, dest, name):
    with zipfile.ZipFile(archive) as package:
        if f"{name}/gtk-4.0/colors.css" not in package.namelist():
            raise ValueError(f"Expected a theme built by this fork for {name}")
        for member in package.infolist():
            if (
                member.filename.startswith(name + "/")
                and ".." not in Path(member.filename).parts
            ):
                package.extract(member, dest)


def main():
    data = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("flavor", choices=["mocha", "macchiato", "frappe", "latte"])
    parser.add_argument(
        "accent",
        choices=[
            "rosewater",
            "flamingo",
            "pink",
            "mauve",
            "red",
            "maroon",
            "peach",
            "yellow",
            "green",
            "teal",
            "sky",
            "sapphire",
            "blue",
            "lavender",
        ],
    )
    parser.add_argument("-d", "--dest", type=Path, default=data / "themes")
    parser.add_argument("--from-artifact", type=Path, help="Theme zip or CI bundle")
    parser.add_argument(
        "--link",
        action=argparse.BooleanOptionalAction,
        default=False,
        help="Link colors.css as GTK 4 user CSS for libadwaita",
    )
    args = parser.parse_args()
    name = f"catppuccin-{args.flavor}-{args.accent}-standard+default"
    dest = args.dest.absolute()
    if args.from_artifact:
        with zipfile.ZipFile(args.from_artifact) as bundle:
            if f"{name}.zip" in bundle.namelist():
                extract_theme(io.BytesIO(bundle.read(f"{name}.zip")), dest, name)
            else:
                extract_theme(args.from_artifact, dest, name)
    else:
        subprocess.run(
            [sys.executable, "build.py", args.flavor, "-a", args.accent, "-d", dest],
            cwd=Path(__file__).resolve().parent,
            check=True,
        )
    print(f"Installed {dest / name}")
    if args.link:
        link_colors(dest / name)


if __name__ == "__main__":
    try:
        main()
    except (
        OSError,
        ValueError,
        zipfile.BadZipFile,
        subprocess.CalledProcessError,
    ) as error:
        sys.exit(str(error))
