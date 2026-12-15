# Catppuccin for GNOME 51

This fork of [Catppuccin GTK](https://github.com/catppuccin/gtk/issues/262) targets GNOME Shell 51, GTK 4.24, libadwaita 1.10 and GTK 3.24.
It keeps Colloid for GTK 3 and uses the current GNOME styles for widget layout in GTK 4 and Shell.

## Build a theme

From the checkout, with Git and Python 3.11 or newer installed, run

```sh
git submodule update --init
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py mocha -a blue -d build
```

This creates `build/catppuccin-mocha-blue-standard+default` without applying it.
All four flavors and 14 accents are available. See [installation and rollback](docs/USAGE.md) for GTK, libadwaita and GNOME Shell.

The archived upstream releases do not include these changes.
See [architecture](docs/ARCHITECTURE.md) for how the styles are generated and tested.

## Credits

Based on [Catppuccin GTK](https://github.com/catppuccin/gtk) and [Colloid](https://github.com/vinceliuice/Colloid-gtk-theme) by vinceliuice.
Copyright © 2021–present Catppuccin Org and contributors. [GPLv3](LICENSE).
