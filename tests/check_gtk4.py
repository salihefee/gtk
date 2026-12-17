"""Exercise real GTK and libadwaita controls with an isolated user stylesheet."""

import argparse
import os
import re
import subprocess
import sys
from base64 import b64decode
from pathlib import Path
from tempfile import TemporaryDirectory


def check(theme, adwaita, high_contrast):
    import gi

    gi.require_version("Gtk", "4.0")
    from gi.repository import Gtk

    settings = Gtk.Settings.get_default()
    if adwaita:
        gi.require_version("Adw", "1")
        from gi.repository import Adw

        Adw.init()
        window = Adw.Window()
    else:
        settings.props.gtk_theme_name = theme.name
        window = Gtk.Window()

    settings.props.gtk_enable_animations = False
    settings.props.gtk_interface_contrast = (
        Gtk.InterfaceContrast.MORE
        if high_contrast
        else Gtk.InterfaceContrast.NO_PREFERENCE
    )
    controls = Gtk.WindowControls.new(Gtk.PackType.END)
    controls.set_decoration_layout(":minimize,maximize,close")
    if adwaita:
        window.set_content(controls)
    else:
        window.set_titlebar(controls)
    window.realize()
    normal = "normal" in theme.name.split("+")[-1].split(",")
    if not normal and not high_contrast:
        # GTK draws hover symbols as background layers. Check the embedded
        # images against the matching GTK 3 assets, including restore.
        css = (theme / "gtk-4.0/colors.css").read_text()
        symbols = re.findall(
            r'--ctp-symbol: url\("data:image/svg\+xml;base64,([^"]+)"\)', css
        )
        assets = theme / "gtk-3.0/assets"
        artwork = {b64decode(data, validate=True) for data in symbols}
        for name in ("close", "maximize", "minimize", "unmaximize"):
            if (assets / f"{name}-symbolic.svg").read_bytes() not in artwork:
                raise AssertionError(f"Missing GTK 3 hover symbol: {name}")
            for scale in ("", "@2"):
                svg = (assets / f"{name}-symbolic{scale}.svg").read_bytes()
                if not re.search(rb'fill[:=]"?#ffffff', svg):
                    raise AssertionError(f"Expected white artwork: {name}{scale}")
    buttons = {
        role: button
        for button in controls
        for role in ("minimize", "maximize", "close")
        if button.has_css_class(role)
    }
    if len(buttons) != 3:
        raise AssertionError(f"Missing window controls: {buttons.keys()}")
    for role, button in buttons.items():
        if not (normal or high_contrast):
            width = button.measure(Gtk.Orientation.HORIZONTAL, -1).natural
            if width != 30:
                raise AssertionError(f"{role}: expected 30px width, got {width}")
        image = button.get_first_child()
        if (image.get_color().alpha > 0) != (normal or high_contrast):
            raise AssertionError(f"{role}: unexpected idle icon visibility")
        for flag in (
            Gtk.StateFlags.PRELIGHT,
            Gtk.StateFlags.ACTIVE,
            Gtk.StateFlags.FOCUS_VISIBLE,
        ):
            button.set_state_flags(flag, False)
            native = normal or high_contrast or flag == Gtk.StateFlags.FOCUS_VISIBLE
            if (image.get_color().alpha > 0) != native:
                raise AssertionError(f"{role}: unexpected native icon for {flag}")
            button.unset_state_flags(flag)
        if not (normal or high_contrast):
            focused_hover = Gtk.StateFlags.FOCUS_VISIBLE | Gtk.StateFlags.PRELIGHT
            button.set_state_flags(focused_hover, False)
            if image.get_color().alpha > 0:
                raise AssertionError(f"{role}: expected hover artwork during keyboard focus")
            button.unset_state_flags(focused_hover)
    window.destroy()


def run(theme):
    # GTK caches the theme and user provider at startup. Each case needs
    # a fresh process, and only libadwaita should need the user link.
    with TemporaryDirectory() as root:
        config = Path(root) / "gtk-4.0"
        config.mkdir()
        (Path(root) / "themes").symlink_to(theme.parent)
        env = dict(os.environ, XDG_DATA_HOME=root, XDG_CONFIG_HOME=root)
        env.pop("GTK_THEME", None)
        for toolkit in ("gtk", "adw"):
            if toolkit == "adw":
                (config / "gtk.css").symlink_to(theme / "gtk-4.0/colors.css")
            for contrast in ("default", "high"):
                subprocess.run(
                    [sys.executable, __file__, theme, "--case", toolkit, contrast],
                    check=True,
                    env=env,
                )
    print(f"{theme.name}: GTK and libadwaita controls passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("theme", type=Path)
    parser.add_argument("--case", nargs=2, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.case:
        check(args.theme, args.case[0] == "adw", args.case[1] == "high")
    else:
        run(args.theme.resolve())
