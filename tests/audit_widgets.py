"""Render GTK/libadwaita gallery states in isolated processes and report stock colors.

Use a Broadway display with the cairo renderer for repeatable offscreen rendering.
The color scan detects exact stock GTK literals. It is a regression check, not a
claim that arbitrary application CSS, textures, or all color contrast is correct.
"""
from concurrent.futures import ThreadPoolExecutor
import argparse
import ctypes
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def child(theme, toolkit, output, helper, stock_css, contrast, direction):
    import gi
    gi.require_version('Gtk', '4.0')
    from gi.repository import Gtk as G, GLib
    sys.argv = ['widget_gallery.py', '--theme', theme.name]
    if toolkit == 'adw': sys.argv.append('--adwaita')
    if 'latte' in theme.name: sys.argv.append('--light')
    ns = runpy.run_path(str(HERE / 'widget_gallery.py'))
    win, picker, loop = (ns[k] for k in ('win', 'picker', 'loop'))
    settings = G.Settings.get_default()
    settings.props.gtk_enable_animations = False
    settings.props.gtk_interface_contrast = G.InterfaceContrast.MORE if contrast else G.InterfaceContrast.NO_PREFERENCE
    G.Widget.set_default_direction(G.TextDirection.RTL if direction == 'rtl' else G.TextDirection.LTR)
    lib = ctypes.CDLL(str(helper))
    lib.widget_snapshot.argtypes = [ctypes.c_void_p]
    lib.widget_snapshot.restype = ctypes.c_void_p
    lib.widget_snapshot_free.argtypes = [ctypes.c_void_p]
    if toolkit == 'adw':
        gi.require_version('Adw','1')
        from gi.repository import Adw, Gio
        platform_css = Gio.resources_lookup_data('/org/gnome/Adwaita/styles/gtk.css',0).get_data().decode()
    else:
        platform_css = stock_css.read_text()
        if 'latte' in theme.name:
            light_css = stock_css.with_name(stock_css.name.replace('dark','light'))
            if light_css.exists(): platform_css = light_css.read_text()
    literals = set(re.findall(r'#[0-9a-fA-F]{6}', platform_css)) - {'#ffffff', '#000000'}
    # A palette can legitimately share a literal with the platform.
    literals -= set(re.findall(r'#[0-9a-fA-F]{6}', (theme/'gtk-4.0/colors.css').read_text()))
    stock = {','.join(str(int(c[i:i+2], 16)) for i in (1, 3, 5)): c for c in literals}
    states = ['idle', 'hover', 'pressed', 'focus', 'focus-hover', 'disabled', 'backdrop', 'checked-hover', 'mixed', 'selected']
    flags = G.StateFlags
    state_flags = [0, flags.PRELIGHT, flags.ACTIVE | flags.PRELIGHT,
                   flags.FOCUSED | flags.FOCUS_VISIBLE | flags.FOCUS_WITHIN,
                   flags.FOCUSED | flags.FOCUS_VISIBLE | flags.FOCUS_WITHIN | flags.PRELIGHT,
                   flags.INSENSITIVE, flags.BACKDROP, flags.CHECKED | flags.PRELIGHT,
                   flags.INCONSISTENT, flags.SELECTED]
    def walk(widget):
        yield widget
        c = widget.get_first_child()
        while c:
            yield from walk(c)
            c = c.get_next_sibling()
    page = state = 0
    saved = []
    issues = []
    seen = set()
    snapshots = 0
    # Probe leaf nodes directly so clipping by a scroller does not hide colors.
    css_nodes = {'button', 'entry', 'text', 'image', 'label', 'check', 'radio', 'switch',
                 'slider', 'trough', 'highlight', 'progress', 'block', 'row', 'child',
                 'tab', 'header', 'cell', 'keycap', 'contents', 'arrow', 'banner', 'toast',
                 'separator', 'textview', 'calendar', 'notebook', 'frame'}
    def prepare():
        nonlocal saved
        saved = [(w, w.get_state_flags()) for w in walk(win) if w.get_mapped()]
        for w, old in saved:
            flag = state_flags[state]
            name = w.get_css_name()
            if states[state] == 'checked-hover' and name not in ('check','radio','switch','button'): continue
            if states[state] == 'mixed' and name not in ('check','radio'): continue
            if states[state] == 'selected' and name not in ('row','child','cell'): continue
            w.set_state_flags(old | flag, True)
        GLib.timeout_add(35, capture)
        return False
    def capture():
        nonlocal page, state, snapshots
        findings = {}
        for w, old in saved:
            seen.add(w.__gtype__.name)
            if w.get_css_name() not in css_nodes or not w.get_mapped(): continue
            ptr = lib.widget_snapshot(hash(w))
            text = ctypes.string_at(ptr).decode()
            lib.widget_snapshot_free(ptr)
            if not text: continue
            snapshots += 1
            colors = sorted({stock[rgb] for rgb in re.findall(r'rgba?\((\d+,\d+,\d+)', text) if rgb in stock})
            findings[w] = set(colors)
        # A container snapshot includes its descendants. Attribute a color to
        # the deepest painted node, then distinguish sample artwork from CSS.
        original = {w: set(colors) for w, colors in findings.items()}
        for w, colors in original.items():
            parent = w.get_parent()
            while parent:
                if parent in findings: findings[parent] -= colors
                parent = parent.get_parent()
        for w, colors in findings.items():
            if isinstance(w, G.Image) and w.get_icon_name() and not w.get_icon_name().endswith('-symbolic'):
                continue
            if list(ns['pages'])[page] in ('Type & icons', 'Pictures & video') and isinstance(w, G.Image):
                continue
            if list(ns['pages'])[page] == 'Pictures & video' and isinstance(w, G.Frame):
                continue
            if colors and not contrast:
                issues.append(dict(page=list(ns['pages'])[page], node=w.get_css_name(),
                                   classes=list(w.get_css_classes()), state=states[state], colors=sorted(colors)))
        for w, old in saved: w.set_state_flags(old, True)
        state += 1
        if state == len(states):
            state = 0
            page += 1
            if page == 14:
                output.write_text(json.dumps(dict(theme=theme.name, toolkit=toolkit,
                    contrast=contrast, direction=direction, snapshots=snapshots,
                    classes=sorted(seen), states=states, issues=issues), indent=2))
                win.destroy()
                loop.quit()
                return False
            picker.set_selected(page)
            ns['select']()
        GLib.timeout_add(25, prepare)
        return False
    GLib.timeout_add(100, prepare)
    loop.run()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('themes', type=Path)
    p.add_argument('--helper', type=Path, required=True)
    p.add_argument('--stock-css', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--high-contrast', action='store_true')
    p.add_argument('--direction', choices=['ltr','rtl'], default='ltr')
    p.add_argument('--jobs', type=int, default=4)
    p.add_argument('--toolkit', choices=['gtk','adw'], default=None)
    p.add_argument('--case', action='store_true', help=argparse.SUPPRESS)
    a = p.parse_args()
    if a.case:
        child(a.themes.resolve(), a.toolkit, a.output.resolve(), a.helper.resolve(), a.stock_css.resolve(), a.high_contrast, a.direction)
        return
    themes = [a.themes] if (a.themes/'index.theme').exists() else sorted(q.parent for q in a.themes.glob('*/index.theme'))
    if not themes: p.error('No unpacked themes found')
    a.output.mkdir(parents=True, exist_ok=True)
    def run_case(pair):
            theme, toolkit = pair
            with TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root/'themes').symlink_to(theme.resolve().parent)
                css = root/'gtk-4.0'
                css.mkdir()
                if toolkit == 'adw': (css/'gtk.css').symlink_to(theme.resolve()/'gtk-4.0/colors.css')
                env = dict(os.environ, XDG_DATA_HOME=tmp, XDG_CONFIG_HOME=tmp)
                env.pop('GTK_THEME', None)
                output = a.output/f'{theme.name}-{toolkit}.json'
                command = [sys.executable, __file__, str(theme.resolve()), '--case', '--toolkit', toolkit,
                           '--helper', str(a.helper.resolve()), '--stock-css', str(a.stock_css.resolve()),
                           '--output', str(output.resolve()), '--direction', a.direction]
                if a.high_contrast: command.append('--high-contrast')
                subprocess.run(command, env=env, check=True, timeout=120, stdout=subprocess.DEVNULL)
                result = json.loads(output.read_text())
                print(f"{theme.name} {toolkit}: {result['snapshots']} snapshots, {len(result['issues'])} stock-color findings", flush=True)
                return len(result['issues'])
    pairs = [(theme, toolkit) for theme in themes for toolkit in ([a.toolkit] if a.toolkit else ['gtk','adw'])]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        findings = sum(pool.map(run_case, pairs))
    if findings:
        raise SystemExit(f"{findings} stock-color findings require review in {a.output}")

if __name__ == '__main__': main()
