# GNOME 51 styles

[sources/build/gnome.py](../sources/build/gnome.py) generates three related styles from the selected Catppuccin palette.

- Plain GTK 4 imports the installed GTK 4.24 Default stylesheet for the flavor and applies [widget colors](../sources/gnome/gtk.css). The high contrast branch delegates to GTK.
- libadwaita 1.10 supplies its own widget styles. The shared `colors.css` contains semantic [CSS variables](https://gnome.pages.gitlab.gnome.org/libadwaita/doc/1-latest/css-variables.html) on `:root` and the [window controls](../sources/gnome/window-controls.css). It is self-contained so it works when linked into the GTK configuration directory. The controls paint a disc on each button image and use 30px horizontal targets to match GTK 3 spacing while retaining native vertical sizing. Hover and press states use embedded GTK 3 SVGs. Keyboard focus uses native symbolic icons. Filled controls use the higher contrast of white and black. Latte uses a separate lightness limit for accent text.
- Shell 51 loads the [User Themes stylesheet](../sources/gnome/gnome-shell.css) over its default stylesheet. The template targets Shell's St widgets, whose CSS syntax differs from GTK's. Unchanged rules come from Shell.

The shared GTK stylesheet also includes [toast and banner colors](../sources/gnome/notifications.css). Plain GTK widget overrides cover switches, spin buttons, dropdowns, shortcut keys, scales, progress and level bars, and selected list and grid rows. Shell popup and notification backgrounds use translucent palette colors so background blur remains visible.

When updating, compare the [GTK changes](https://github.com/GNOME/gtk/blob/4.24.2/NEWS), [libadwaita changes](https://github.com/GNOME/libadwaita/blob/1.10.0/NEWS) and [Shell changes](https://github.com/GNOME/gnome-shell/blob/51.2/NEWS). Check resource paths and selectors against the installed stylesheets.

See the [Shell 46–51 changes and remaining system accents](SHELL.md) for version-specific details.

See [the systematic theme audit](TESTING.md) for rendered widget states, computed Shell checks and the repeatable palette matrix.

## Validation

Build unpacked themes into `build` and run each parser in a separate process with system Python, PyGObject and a graphical session. These paths match CachyOS. Other distributions may install the Shell and Mutter libraries elsewhere.

```sh
python3 tests/check_styles.py 3.0 build
python3 tests/check_styles.py 4.0 build
GI_TYPELIB_PATH=/usr/lib/gnome-shell:/usr/lib/mutter-51 \
LD_LIBRARY_PATH=/usr/lib/gnome-shell:/usr/lib/mutter-51 \
python3 tests/check_styles.py shell build
```

These checks catch load and syntax errors. Run the widget tests against a single unpacked theme with GTK 4.24 and libadwaita 1.10.

```sh
python3 tests/check_gtk4.py build/catppuccin-mocha-blue-standard+default
```

The tests realize GTK and libadwaita windows in separate processes with temporary theme and configuration directories. They check icon visibility at rest, on hover, while pressed and on keyboard focus, with and without high contrast.
For visual testing, check light and dark apps, selected rows, suggested actions, quick settings and the calendar.

## Build pipeline

The GTK port has a fairly complicated build pipeline / system, chiefly stemming from our use of Colloid as a base theme.
We use Colloid as a base to reduce development overhead of creating our own theme from scratch, we look to replace this in the future
to give us more flexibility and control over the theme (see https://github.com/catppuccin/gtk/issues/164).

We have reimplemented Colloid's build system (previously implemented in Shell) in Python to make it easier to maintain, extend, and iterate on.
With this re-implementation, we have several distinct components in the system, described below:

1. Patching
2. SCSS
3. Assets

## Patching

We patch our Colloid submodule to add additional functionality and (temporarily) fix bugs found in Colloid.
We do this through `.patch` files, applied with `git apply` when the build script boots up.
The build script will store some state in the submodule to ensure it does not get needlessly patched.

The patches are stored in [sources/patches/colloid](../sources/patches/colloid), and currently have our palette, the Plank theme, and a modification to Colloid
to allow all of our accents to load. When we find issues in Colloid, they will be patched through this system before being submitted upstream.

## SCSS

> [!IMPORTANT]
> This section assumes the directory root is at `sources/colloid/src/sass`

The bulk of the theme is implemented here, in SCSS. This is by far the most modular part of Colloid out of the box, requiring minimal patching from our end to function.
To start, we move the Colloid submodule into its own temporary copy. This is to allow us to run multiple builds in parallel, which would be otherwise impossible due to the
file changes necessitated by each build, described below.

With our temporary copy established, we generate the 'tweaks' for the build. This sets up a file (`_tweaks-temp.scss`) which describes the various knobs and dials for the build:

```scss
@import 'color-palette-catppuccin-mocha';

$colorscheme: 'catppuccin';
$colortype: 'system';
$opacity: 'default';
$theme: 'mauve';
$compact: 'false';
$translucent: 'false';
$panel_opacity: 1.0;
$blackness: 'false';
$rimless: 'false';
$window_button: 'mac';
$float: 'false';
```

We edit in the correct palette import for the flavour we're building, and set the other variables based on user / build state input.

With the tweaks setup, we can now invoke `sassc` (or Python’s `pysassc` fallback) (the SCSS compiler) to build the remaining Colloid styles. We run all of the SCSS builds in parallel, for performance.
With the SCSS complete, we have now finished most of the work required for the build.

## Assets

We build our own assets to ship with the theme, based on the processes used in Colloid.

We build assets for GTK, to include UI elements such as buttons, checkboxes,
etc. This is done through standard find-and-replace, as these assets are just SVGs. We do not support GTK2, so do not have to support the older PNG assets used there.

We also build assets for Xfce's Xfwm4, which are first patched from a source SVG, and then rendered through the `inkscape` CLI.
This operation is done once, at the start of a build process (e.g CI, to be reused for every subsequent build), or once until they change in the future for local development.
The script to generate these assets can be found at [`sources/patches/xfwm4/generate_assets.py`](../sources/patches/xfwm4/generate_assets.py)

## CI integration

The CI system utilizes the build system, as described above, but with some unique parallelization elements to improve performance.
We have chosen to only build a limited subset of possible tweaks in CI, to constrain the time it takes to run.

Currently, we build a matrix of:

- Flavor
- Accent

The CI will run all 4 flavours in parallel (see above for precautions taken to ensure this functions correctly), and build each accent serially.
We collate the logs for these runs into files so that they can be shown neatly at the end of the run.

