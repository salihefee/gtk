# Audit results — 15 December 2026

The audit used GTK 4.24, libadwaita 1.10 and GNOME Shell 51 on CachyOS. Four flavors and fourteen accents were built from the shared templates.

| Check | Coverage | Result |
| --- | --- | --- |
| GTK render audit | 56 palettes, 14 pages, 10 simulated states, 295,294 nonempty snapshots | No remaining exact stock-color findings |
| libadwaita render audit | 56 palettes, 14 pages, 10 simulated states, 258,761 nonempty snapshots | No remaining exact stock-color findings |
| Shell computed styles | 56 palettes, 485 control-state cases each | 27,160 cases passed |
| GTK/libadwaita window controls | 56 palettes, normal and high contrast | Passed |
| High contrast with right-to-left layout | Latte Pink and Mocha Pink, GTK and libadwaita | Four gallery runs completed |

The rendered gallery encountered 87 GTK runtime widget classes in plain GTK and 126 runtime classes under libadwaita, including 43 Adwaita classes. Supporting types and internal widgets are included in those counts. The gallery's widget index also lists installed classes that are abstract or require additional integration.

The audit found and corrected inherited platform colors on inactive and disabled buttons, entry icons, search-bar close buttons, notebook labels and hover shadows, calendar and text-view disabled states, legacy tree headers, file chooser path bars and sidebar buttons, selected file grids, split-pane handles, color-picker borders, tooltips and information bars. Shell fixes cover shared button states, focus rings, search entries, app folders, switchers, nested menus, notification actions, modal entries, disabled quick settings and unchecked switches.

Individual JSON records and exploratory screenshots are kept in the ignored `.tmp` directory. The repeatable tools and their commands are documented in [TESTING.md](TESTING.md). Cases affected by subsequent fixes were rerun before these totals were recorded.

These results cover the exercised widgets and simulated CSS states. They do not prove coverage of every abstract class, real popup interaction, portal dialog, GPU renderer, extension or application-specific stylesheet. Intrinsic colors in sample artwork are excluded. GTK's default stylesheet supplies geometry and behavior, and libadwaita still supplies its widget styling. High contrast for Shell continues to require selecting its default theme as documented in [USAGE.md](USAGE.md).

The standalone St theme-node checker can emit GLib cleanup warnings when the Python process releases headless theme contexts. The checks complete before teardown, and the warnings do not occur in the running desktop theme.

The 16 December follow-up adds the Shell screenshot interface, which was absent from the original actor inventory. Its mode buttons, pointer toggle, close button, capture circle, recording indicator, selection handles and selected-window marker now use palette colors. The expanded Shell checker passes 553 cases per palette, totaling 30,968 across 56 palettes. Stylesheet parsing also passes for all 56 palettes.
