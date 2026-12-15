# Installing on GNOME 51

Complete the [build setup](../README.md#build-a-theme) first. Run commands from the repository root.
The examples use Mocha with a blue accent. Replace both names consistently for another combination.
Choose Dark in Settings → Appearance for Mocha, Macchiato or Frappé, and Default for Latte.
Each build has a fixed palette. Matching the desktop preference helps apps choose appropriate icons and other light or dark details.

## GTK 3 and plain GTK 4

Save the current theme name for rollback, build locally and select the result.

```sh
gsettings get org.gnome.desktop.interface gtk-theme
.venv/bin/python install.py mocha blue
gsettings set org.gnome.desktop.interface gtk-theme 'catppuccin-mocha-blue-standard+default'
```

The installer writes under `$XDG_DATA_HOME/themes` (normally `~/.local/share/themes`).
It updates files in an existing build of the same name. Restart applications to reload styles.
Use `--dest` for a staging directory or `--from-artifact PATH` for a trusted theme ZIP or CI bundle from this fork.

## libadwaita

To also apply the colors and window controls to libadwaita apps, include `--link` in the install command.

```sh
.venv/bin/python install.py mocha blue --link
```

This links the theme's `gtk-4.0/colors.css` to `$XDG_CONFIG_HOME/gtk-4.0/gtk.css` (normally `~/.config/gtk-4.0/gtk.css`).
GTK loads this file for all GTK 4 apps in the account. The installer keeps existing files and unrelated links.
If you maintain your own CSS, import the absolute path to `colors.css` at the top of that file instead.
Restart apps after installing. Windows using GTK’s standard controls show yellow minimize, green maximize and red close buttons. Hover or focus a button to see its symbol. High contrast keeps the platform colors and symbols. Apps with custom title bars and sandboxed apps may differ.

To keep native controls, build with `--tweaks normal` and point your user stylesheet at that variant’s `gtk-4.0/colors.css`. A linked user stylesheet applies across GTK 4 apps, so keep it matched to the selected theme.

## GNOME Shell

When using Blur My Shell, turn off its popup background override to allow the theme's translucent colors and media controls to appear. Popup blur can remain enabled. Installing this theme does not change extension settings.

Install and enable [User Themes for Shell 51](https://extensions.gnome.org/extension/19/user-themes/).
In GNOME Tweaks → Appearance, select `catppuccin-mocha-blue-standard+default` for Shell.
The theme colors the panel, menus, quick settings, notifications, search and dash.
Shell extensions may override those styles. Use the default Shell theme for high contrast.
If you use Blur My Shell, enable **Preserve Shell Theme** in its popup settings. This keeps the blur and lets the theme color Quick Settings controls.

## Switching or reverting

Select the previous Shell theme in Tweaks and restore the GTK name you saved with
`gsettings set org.gnome.desktop.interface gtk-theme 'PREVIOUS_NAME'`.
If you used `--link`, remove only the link to the installed palette before switching or deleting the theme.

```sh
css="${XDG_CONFIG_HOME:-$HOME/.config}/gtk-4.0/gtk.css"
theme="${XDG_DATA_HOME:-$HOME/.local/share}/themes/catppuccin-mocha-blue-standard+default"
if [ -L "$css" ] && [ "$(readlink "$css")" = "$theme/gtk-4.0/colors.css" ]; then
    unlink "$css"
fi
```

Restart affected apps. Remove the installed theme directory if no longer needed.

## Variants

Run `.venv/bin/python build.py --help` for choices. The default accent is Mauve.
Use `--all-accents` to build every accent for a flavor and `--zip` to package each theme.
Compact sizing and rimless windows apply to Colloid components. The normal window controls tweak also works in GTK 4.
The float tweak affects the Shell panel and black changes the window background for dark flavors.
