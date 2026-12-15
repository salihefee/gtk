# GNOME Shell theme changes from 46 to 51

GTK CSS and the Shell toolkit (St) use separate stylesheets. User Themes installs an application stylesheet over Shell's defaults. A child with its own color does not inherit its parent's palette. Shell also ranks important declarations and extension stylesheets separately, before comparing selector specificity. See [St's cascade](https://github.com/GNOME/gnome-shell/blob/51.2/src/st/st-theme.c) and [Shell's theme loader](https://github.com/GNOME/gnome-shell/blob/51.2/js/ui/main.js).

The [extension porting guides](https://gjs.guide/extensions/upgrading/) cover selected developer-facing changes. Compare the tagged stylesheets and the classes in JS as well. The following notes come from comparing the widget SCSS in the 46.0, 47.0, 48.0, 49.0, 50.0 and 51.2 releases.

| Release | Changes relevant to themes |
| --- | --- |
| [46](https://github.com/GNOME/gnome-shell/blob/46.0/data/theme/gnome-shell-sass/widgets/_calendar.scss) | The calendar already forced the month label and today's foreground with `!important`. |
| [47](https://gjs.guide/extensions/upgrading/gnome-shell-47.html) | Shell introduced system accent colors. Today now uses `-st-accent-fg-color !important`. Popup menu selection moved from a class to `:selected`. |
| [48](https://gjs.guide/extensions/upgrading/gnome-shell-48.html) | Quick Settings replaced `.quick-menu-toggle` and `.quick-toggle-arrow` with `.quick-toggle-has-menu`, `.quick-toggle-menu-button` and a separate `.quick-toggle-separator`. The [message list](https://github.com/GNOME/gnome-shell/blob/48.0/data/theme/gnome-shell-sass/widgets/_message-list.scss) gained notification groups and collapse buttons. |
| [49](https://gjs.guide/extensions/upgrading/gnome-shell-49.html) | Do Not Disturb moved to Quick Settings. The message list now has a dedicated `.message-list-clear-button`. |
| [50](https://github.com/GNOME/gnome-shell/blob/50.0/data/theme/gnome-shell-sass/widgets/_calendar.scss) | Secondary labels in calendar cards and messages switched to the card-specific insensitive foreground. |
| [51](https://github.com/GNOME/gnome-shell/tree/51.2/data/theme/gnome-shell-sass/widgets) | Quick Settings submenu margins changed. The calendar's event time alignment changed. Shell added QR code styles and revised login controls. |

## Checks for future releases

- Run the [parser checks](ARCHITECTURE.md#validation). They cannot detect a selector that no longer matches or a declaration that loses the cascade.
- Compare computed colors with the installed light and dark defaults. Check today on a weekend, a different selected day, keyboard focus, event dots, month arrows and the notification placeholder.
- Check Blur My Shell's **Preserve Shell Theme** setting if extension styling wins. The theme does not change the desktop accent preference.
- Outside the date menu, Shell still uses system accent colors in places including [checkboxes](https://github.com/GNOME/gnome-shell/blob/51.2/data/theme/gnome-shell-sass/widgets/_check-box.scss), [workspace thumbnails](https://github.com/GNOME/gnome-shell/blob/51.2/data/theme/gnome-shell-sass/widgets/_workspace-thumbnails.scss) and the [window cycler](https://github.com/GNOME/gnome-shell/blob/51.2/data/theme/gnome-shell-sass/widgets/_switcher-popup.scss). Preserve platform geometry and check contrast before styling those controls.
