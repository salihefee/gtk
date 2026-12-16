#!/usr/bin/env bash
# Run from the checkout with unpacked themes as the first argument.
set -euo pipefail
repo_dir="$(cd "$(dirname "$0")/.." && pwd)"
cd "$repo_dir"
audit_themes="$(realpath "${1:?Pass a directory containing unpacked themes}")"
audit_output="$(realpath -m "${2:-.tmp/audit-results}")"
audit_temp="$(mktemp -d)"
audit_pid=''
trap 'if [[ -n "$audit_pid" ]]; then kill "$audit_pid" 2>/dev/null || true; fi; rm -rf "$audit_temp"' EXIT
cc -shared -fPIC tests/snapshot.c -o "$audit_temp/snapshot.so" $(pkg-config --cflags --libs gtk4)
python3 - "$audit_temp" <<'PY'
import sys
from pathlib import Path
import gi
gi.require_version('Gtk','4.0')
from gi.repository import Gtk,Gio
out=Path(sys.argv[1])
for name in ('Default-dark.css','Default-light.css'):
    (out/name).write_bytes(Gio.resources_lookup_data('/org/gtk/libgtk/theme/Default/'+name,0).get_data())
resource=Gio.Resource.load('/usr/share/gnome-shell/gnome-shell-theme.gresource')
for name in ('gnome-shell-dark.css','gnome-shell-light.css'):
    (out/name).write_bytes(resource.lookup_data('/org/gnome/shell/theme/'+name,0).get_data())
PY
# Configure the display number if another local audit is using it.
export BROADWAY_DISPLAY="${CTP_BROADWAY_DISPLAY:-:49}"
gtk4-broadwayd -a 127.0.0.1 "$BROADWAY_DISPLAY" >"$audit_temp/broadway.log" 2>&1 &
audit_pid=$!
sleep .3
export GDK_BACKEND=broadway GSK_RENDERER=cairo GTK_A11Y=none
python3 tests/check_styles.py 4.0 "$audit_themes"
GI_TYPELIB_PATH="/usr/lib/gnome-shell:/usr/lib/mutter-51${GI_TYPELIB_PATH:+:$GI_TYPELIB_PATH}" \
LD_LIBRARY_PATH="/usr/lib/gnome-shell:/usr/lib/mutter-51${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}" \
python3 tests/audit_shell.py "$audit_themes" --stock-dark "$audit_temp/gnome-shell-dark.css" --stock-light "$audit_temp/gnome-shell-light.css"
python3 tests/audit_widgets.py "$audit_themes" --output "$audit_output" --helper "$audit_temp/snapshot.so" --stock-css "$audit_temp/Default-dark.css"
