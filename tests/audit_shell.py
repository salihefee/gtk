"""Check computed Shell control states against each generated palette.

Requires the installed Shell St typelib and unpacked stock Shell CSS. No live
Shell actors or authentication prompts are created.
"""
import argparse
from pathlib import Path
import re
import gi

gi.require_version('St', '51')
from gi.repository import St, Gio

# Each sequence describes the real actor ancestry used by Shell's stylesheet.
CASES = [
    ['screenshot-ui-panel','screenshot-ui-type-button'],
    ['screenshot-ui-panel','screenshot-ui-show-pointer-button'],
    ['screenshot-ui-panel','screenshot-ui-shot-cast-button'],
    ['screenshot-ui-close-button'],
    ['button'], ['icon-button'], ['notification-button'], ['popup-menu-item'],
    ['popup-sub-menu', 'popup-menu-item'], ['switcher-list', 'item-box'],
    ['list-search-result'], ['search-provider-icon'], ['overview-tile'],
    ['grid-search-result'], ['app-folder'], ['app-folder-dialog','overview-tile'],
    ['app-folder-dialog','grid-search-result'], ['app-folder-dialog','page-navigation-arrow'],
    ['message','message-header','message-close-button'],
    ['message','message-header','message-expand-button'],
    ['modal-dialog','modal-dialog-button-box','modal-dialog-button'],
    ['quick-toggle'], ['quick-toggle-has-menu','quick-toggle-menu-button'],
    ['quick-settings-system-item','icon-button'], ['quick-slider','icon-button'],
    ['calendar','calendar-month-header','pager-button'], ['calendar','calendar-day'],
    ['calendar','calendar-month-header','calendar-month-label'],
    ['message-list','message media-message','message-media-control'],
    ['message-list-controls','message-list-clear-button'],
    ['message-notification-group','message-collapse-button'],
    ['datemenu-today-button'], ['events-button'], ['weather-button'], ['world-clocks-button'],
]
ENTRIES = [[], ['modal-dialog'], ['lg-dialog'], ['app-folder-dialog','folder-name-container']]
STATES = [None, 'hover', 'focus', 'focus hover', 'active', 'active hover', 'active focus',
          'checked', 'checked hover', 'checked active', 'selected', 'selected hover',
          'highlighted', 'highlighted hover', 'insensitive']


def check(theme_path, stock, keep):
    css = (theme_path/'gtk-4.0/colors.css').read_text()
    colors = dict(line.strip().rstrip(';').split(': ', 1) for line in css.splitlines() if line.strip().startswith('--'))
    shell = (theme_path/'gnome-shell/gnome-shell.css').read_text()
    muted = re.search(r'\.message-media-control:insensitive \{\s*color: (#[0-9a-f]+);', shell).group(1)
    ctx = St.ThemeContext()
    theme = St.Theme(default_stylesheet=Gio.File.new_for_path(str(stock)), application_stylesheet=Gio.File.new_for_path(str(theme_path/'gnome-shell/gnome-shell.css')))
    ctx.set_theme(theme)
    nodes = []
    def node(parent, classes, state=None, kind=St.Button):
        n = St.ThemeNode.new(ctx, parent, theme, kind.__gtype__, None, classes, state, '')
        nodes.append(n)
        return n
    count = 0
    for path in CASES:
        for state in STATES:
            parent = ctx.get_root_node()
            for classes in path[:-1]: parent = node(parent, classes)
            n = node(parent, path[-1], state)
            color = n.get_foreground_color().to_string()
            expected = muted if state == 'insensitive' else colors['--window-fg-color']
            accented = state and 'checked' in state and path[-1] in ('quick-toggle', 'quick-toggle-menu-button')
            accented = accented or (state and 'active' in state and path in (['quick-settings-system-item','icon-button'],['quick-slider','icon-button']))
            if path[-1].startswith('screenshot-ui-') and state and ('checked' in state or 'selected' in state):
                accented = True
            if accented: expected = colors['--overview-bg-color'] if 'latte' not in theme_path.name else colors['--accent-fg-color']
            if color != expected+'ff':
                raise AssertionError(f'{theme_path.name} {path} {state}: foreground {color}, expected {expected}')
            if state and 'focus' in state:
                shadow = n.get_box_shadow()
                if not shadow or shadow.color.to_string() != (expected if accented else colors['--accent-bg-color'])+'ff':
                    raise AssertionError(f'{theme_path.name} {path} {state}: missing palette focus ring')
            count += 1
    for path in ENTRIES:
        for state in [None, 'hover', 'focus', 'focus hover', 'insensitive']:
            parent = ctx.get_root_node()
            for classes in path: parent = node(parent, classes)
            n = node(parent, 'folder-name-entry' if 'folder-name-container' in path else None, state, St.Entry)
            expected = muted if state == 'insensitive' else colors['--window-fg-color']
            if n.get_foreground_color().to_string() != expected+'ff':
                raise AssertionError(f'{theme_path.name} {path} entry {state}: wrong foreground')
            if state and 'focus' in state:
                shadow = n.get_box_shadow()
                if not shadow or shadow.color.to_string() != colors['--accent-bg-color']+'ff':
                    raise AssertionError(f'{theme_path.name} {path} entry {state}: wrong focus ring')
            count += 1
    # Screenshot controls include painted children and custom recording states.
    root = ctx.get_root_node()
    for state, role in [(None, '--window-fg-color'), ('hover', '--accent-bg-color'),
                        ('focus', '--accent-bg-color'), ('cast', '--destructive-bg-color')]:
        button = node(root, 'screenshot-ui-capture-button', state)
        circle = node(button, 'screenshot-ui-capture-button-circle')
        if circle.get_background_color().to_string() != colors[role]+'ff':
            raise AssertionError(f'{theme_path.name}: screenshot capture {state} uses wrong color')
        count += 1
    for classes, role in [('screenshot-ui-area-selector-handle','--accent-bg-color'),
                          ('screenshot-ui-window-selector','--window-bg-color'),
                          ('screenshot-ui-shot-cast-container','--card-bg-color')]:
        n = node(root, classes)
        if n.get_background_color().to_string() != colors[role]+'ff':
            raise AssertionError(f'{theme_path.name}: screenshot {classes} uses wrong color')
        count += 1
    selected = node(root, 'screenshot-ui-window-selector-window', 'checked')
    checkmark = node(selected, 'screenshot-ui-window-selector-check')
    expected = colors['--overview-bg-color'] if 'latte' not in theme_path.name else colors['--accent-fg-color']
    if checkmark.get_background_color().to_string() != colors['--accent-bg-color']+'ff' or checkmark.get_foreground_color().to_string() != expected+'ff':
        raise AssertionError(f'{theme_path.name}: selected screenshot window uses wrong colors')
    count += 1
    keep.append((nodes, ctx, theme))
    return count


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('themes', type=Path)
    p.add_argument('--stock-dark', type=Path, required=True)
    p.add_argument('--stock-light', type=Path, required=True)
    args = p.parse_args()
    themes = [args.themes] if (args.themes/'index.theme').exists() else sorted(q.parent for q in args.themes.glob('*/index.theme'))
    if not themes: p.error('No unpacked themes found')
    keep = []
    total = 0
    for theme in themes:
        stock = args.stock_light if 'latte' in theme.name else args.stock_dark
        total += check(theme.resolve(), stock.resolve(), keep)
    print(f'{len(themes)} Shell palettes, {total} computed control states passed', flush=True)
    # Release nodes before their theme contexts to avoid GI finalizer ordering.
    for nodes, ctx, theme in keep:
        while nodes: nodes.pop()
    keep.clear()

if __name__ == '__main__': main()
