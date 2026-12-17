# Catppuccin for GNOME 51

This fork of [Catppuccin GTK](https://github.com/catppuccin/gtk) targets GNOME Shell 51, GTK 4.24, libadwaita 1.10 and GTK 3.24.
It keeps Colloid for GTK 3 and uses the current GNOME styles for widget layout in GTK 4 and Shell.

GTK 4 styling covers switches, text and number fields, dropdowns, shortcut keys, sliders, progress and level bars, and list and grid selections. GTK 3 and GTK 4 share colored window controls with white hover symbols. Libadwaita receives the palette, window controls, and toast and banner colors through an optional user stylesheet.

Shell styling includes the panel, quick settings, calendar, translucent notification cards and media playback controls. These changes apply to all four flavors and all 14 accents. When using Blur My Shell, disable its popup background override so the theme can supply the colors while blur remains enabled.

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

## Install a theme

After completing the build setup, install a palette and select it for GTK apps.

```sh
.venv/bin/python install.py mocha blue --link
gsettings set org.gnome.desktop.interface gtk-theme 'catppuccin-mocha-blue-standard+default'
```

The optional `--link` applies the shared stylesheet to libadwaita apps. Restart apps to load it. For Shell, enable User Themes and select the same theme in GNOME Tweaks. See [installation and rollback](docs/USAGE.md) for existing user stylesheets, native window controls, high contrast and sandbox limitations.

The archived upstream releases do not include these changes.
See [architecture](docs/ARCHITECTURE.md) for how styles are generated and [the theme audit](docs/TESTING.md) for widget galleries and state checks.

## Credits

Based on [Catppuccin GTK](https://github.com/catppuccin/gtk) and [Colloid](https://github.com/vinceliuice/Colloid-gtk-theme) by vinceliuice.
Copyright © 2021–present Catppuccin Org and contributors. [GPLv3](LICENSE).
