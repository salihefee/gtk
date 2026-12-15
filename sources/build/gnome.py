"""Color overrides for GNOME 51. Keep widget geometry in the platform themes."""

from pathlib import Path
from string import Template

from .context import BuildContext


def foreground(color):
    """Pick the higher contrast of black and white for filled controls."""

    def linear(value):
        value /= 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    rgb = color.rgb
    luminance = 0.2126 * linear(rgb.r) + 0.7152 * linear(rgb.g) + 0.0722 * linear(rgb.b)
    return "#000000" if luminance > 0.179 else "#ffffff"


def build_gnome(ctx: BuildContext):
    output = Path(ctx.output_dir())
    templates = Path(__file__).parent.parent / "gnome"
    c = ctx.flavor.colors
    base = "#000000" if ctx.tweaks.has("black") and ctx.flavor.dark else c.base.hex
    colors = {}
    for area, background in {
        "window": base,
        "view": base,
        "headerbar": c.mantle.hex,
        "sidebar": c.mantle.hex,
        "secondary-sidebar": c.crust.hex,
        "card": c.surface0.hex,
        "dialog": base,
        "popover": c.surface0.hex,
        "overview": c.crust.hex,
        "active-toggle": c.surface1.hex,
    }.items():
        colors[f"{area}-bg-color"] = background
        colors[f"{area}-fg-color"] = c.text.hex
    for area in ("headerbar", "sidebar", "secondary-sidebar"):
        colors[f"{area}-backdrop-color"] = base
    for role, color in {
        "accent": ctx.accent,
        "destructive": c.red,
        "error": c.red,
        "success": c.green,
        "warning": c.yellow,
    }.items():
        colors[f"{role}-bg-color"] = color.hex
        colors[f"{role}-fg-color"] = foreground(color)
        # Pale accents need more contrast when used as text on Latte.
        colors[f"{role}-color"] = (
            color.hex if ctx.flavor.dark else f"oklab(from {color.hex} min(l, 0.5) a b)"
        )

    gtk = output / "gtk-4.0"
    gtk.mkdir(exist_ok=True)
    declarations = "".join(f"  --{key}: {value};\n" for key, value in colors.items())
    (gtk / "colors.css").write_text(
        "@media not (prefers-contrast: more) {\n:root {\n" + declarations + "}\n}\n"
    )
    variant = "dark" if ctx.flavor.dark else "light"
    stylesheet = Template((templates / "gtk.css").read_text()).substitute(
        variant=variant
    )
    for name in ("gtk.css", "gtk-dark.css"):
        (gtk / name).write_text(stylesheet)

    shell = output / "gnome-shell"
    shell.mkdir(exist_ok=True)
    css = Template((templates / "gnome-shell.css").read_text()).substitute(
        base=base,
        mantle=c.mantle.hex,
        text=c.text.hex,
        subtext=c.subtext0.hex,
        weekend=c.subtext1.hex,
        muted=c.overlay1.hex,
        event_dot="calendar-today-light.svg"
        if ctx.flavor.dark or foreground(ctx.accent) == "#000000"
        else "calendar-today.svg",
        surface=c.surface0.hex,
        hover=c.surface1.hex,
        border=c.surface2.hex,
        accent=ctx.accent.hex,
        on_accent=c.crust.hex if ctx.flavor.dark else foreground(ctx.accent),
        panel="margin: 6px 10px; border-radius: 14px;"
        if ctx.tweaks.has("float")
        else "",
    )
    (shell / "gnome-shell.css").write_text(css)
