# Theme audit

Run from the repository root with the installed GTK 4.24, libadwaita 1.10 and GNOME Shell 51 libraries. These commands use system Python with PyGObject. Building the snapshot bridge also requires a C compiler, pkg-config and GTK development headers.

## Build all palettes

```sh
for flavor in latte frappe macchiato mocha; do
    .venv/bin/python build.py "$flavor" --all-accents -d build
 done
```

## Automated checks

```sh
bash tests/run_audit.sh build .tmp/audit-results
```

The runner extracts the installed platform styles, compiles the snapshot bridge, starts a local Broadway display, checks stylesheet syntax, checks computed Shell colors and focus rings, and renders the GTK and libadwaita gallery in isolated processes. It does not alter desktop settings. Shell library paths in the script match CachyOS and may need adjustment on another distribution.

Each GTK/libadwaita palette gets fourteen gallery pages and ten simulated states: idle, hover, pressed, keyboard focus, focus with hover, insensitive, backdrop, checked with hover, mixed, and selected. Checks allow a frame between state changes. Reports list the widget classes actually encountered and the number of snapshots with painted content. A JSON finding identifies its page, CSS node, classes, state and stock color. The runner returns failure when findings remain.

The C bridge serializes GTK's render nodes because PyGObject cannot marshal these nodes directly. Colors are attributed to the deepest painted node so container snapshots do not duplicate their descendants' findings. Intrinsic artwork in the icon and picture samples is excluded. The scanner checks exact platform color literals, and it cannot prove that all derived colors or textures are correct.

Shell checks create theme nodes with actor ancestry matching the platform stylesheet. They cover menu items, nested menus, buttons, notifications, media controls, quick settings, calendar controls, search results, app folders, switchers, modal actions and entries, screenshot controls and recording states, including combined states. They do not open real authentication dialogs.

The existing control tests also check high contrast, native-control variants, embedded artwork and button geometry.

```sh
python3 tests/check_gtk4.py build/catppuccin-mocha-pink-standard+default
```

## Visual inspection

```sh
XDG_DATA_HOME="$PWD/build-data" python3 tests/widget_gallery.py --theme catppuccin-mocha-pink-standard+default
```

For this example, create `build-data/themes` as a symlink to the unpacked build directory. For libadwaita, also link the desired theme's `gtk-4.0/colors.css` into an isolated configuration directory at `gtk-4.0/gtk.css`, set `XDG_CONFIG_HOME` to that directory, and pass `--adwaita`. Use `--light` for Latte and `--page` to select a gallery page.

Review layout, clipping, keyboard navigation, popovers, dialogs, scale marks, selection contrast and window controls at the desktop's scale factor. The gallery includes deprecated GTK compatibility widgets and an index of installed widget classes. Abstract classes, platform-dependent widgets, compositor behavior, portal dialogs, arbitrary application CSS and extension overrides require additional targeted testing. A passing audit is evidence for the recorded cases, not exhaustive proof for every application.
