"""GTK 4 and libadwaita widget gallery. Run with system Python and --help."""
import argparse
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--adwaita', action='store_true')
parser.add_argument('--theme', default='Default')
parser.add_argument('--light', action='store_true')
parser.add_argument('--page', type=int, default=0)
args = parser.parse_args()
import gi, sys, os

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk as G, Gio, GLib, Gdk

settings = G.Settings.get_default()
settings.props.gtk_interface_color_scheme = (
    G.InterfaceColorScheme.LIGHT if args.light else G.InterfaceColorScheme.DARK
)
settings.props.gtk_theme_name = args.theme
if args.adwaita:
    gi.require_version('Adw', '1')
    from gi.repository import Adw as A
    A.init()
    A.StyleManager.get_default().set_color_scheme(
        A.ColorScheme.FORCE_LIGHT if args.light else A.ColorScheme.FORCE_DARK
    )
    win = A.Window(title=args.theme, default_width=900, default_height=740)
else:
    win = G.Window(title=args.theme, default_width=900, default_height=740)
bar = G.Overlay()
if args.adwaita:
    toast = A.ToastOverlay(child=bar)
    win.set_content(toast)
else:
    win.set_titlebar(G.HeaderBar())
    win.set_child(bar)
msg = G.Label(
    halign=G.Align.CENTER,
    valign=G.Align.END,
    css_classes=["osd"],
    margin_bottom=24,
    visible=False,
)
bar.add_overlay(msg)


def label(s, *css):
    return G.Label(label=s, xalign=0, css_classes=list(css))


def box(*items, v=False, spacing=10):
    w = G.Box(orientation=int(v), spacing=spacing)
    for x in items:
        w.append(x)
    return w


def col(*xs, **kw):
    return box(*xs, v=True, **kw)


def pad(w, n=16):
    for x in ["top", "bottom", "start", "end"]:
        setattr(w.props, "margin_" + x, n)
    return w


def note(s="Example action"):
    msg.set_label("   " + s + "   ")
    msg.show()
    GLib.timeout_add(1800, msg.hide)


def btn(s, fn=None, *css):
    b = G.Button(label=s, css_classes=list(css))
    b.connect("clicked", lambda *_: fn() if fn else note(s))
    return b


def icon(s):
    return G.Image(icon_name=s)


def wrap(*xs):
    w = G.FlowBox(
        selection_mode=G.SelectionMode.NONE,
        column_spacing=5,
        row_spacing=5,
        min_children_per_line=1,
        max_children_per_line=8,
    )
    for x in xs:
        w.append(x)
    return w


def frame(*xs):
    return G.Box() if not xs else pad(col(*xs, spacing=12), 16)


def card(*xs):
    return G.Frame(child=frame(*xs))


def section(s, *xs):
    return col(label(s, "heading"), card(*xs))


def choices():
    return G.StringList.new(["Automatic", "Always", "Never"])


def menu():
    m = Gio.Menu()
    for x in ["New document", "Open folder", "Preferences"]:
        m.append(x, "gallery.example")
    return m


actions = Gio.SimpleActionGroup()
action = Gio.SimpleAction.new("example", None)
action.connect("activate", lambda *_: note("Menu action selected"))
actions.add_action(action)
win.insert_action_group("gallery", actions)


def sw(on):
    return G.Switch(active=on, valign=G.Align.CENTER)


def scale(val):
    s = G.Scale.new_with_range(0, 0, 100, 1)
    s.set_value(val)
    s.set_hexpand(True)
    return s


def spin():
    return G.SpinButton.new_with_range(0, 100, 1)


def toggles():
    first = G.ToggleButton(label="Day", hexpand=True)
    w = box(
        first,
        G.ToggleButton(label="Week", group=first, active=True, hexpand=True),
        G.ToggleButton(label="Month", group=first, hexpand=True),
        spacing=0,
    )
    w.add_css_class("linked")
    return w


def split():
    w = box(btn("Create"), G.MenuButton(menu_model=menu()), spacing=0)
    w.add_css_class("linked")
    return w


def entry():
    e = G.Entry(placeholder_text="Search files", hexpand=True)
    e.set_icon_from_icon_name(0, "system-search-symbolic")
    return e


def overview():
    r = G.CheckButton(label="Radio", active=True)
    s = scale(62)
    p = G.ProgressBar(fraction=0.62)
    s.connect("value-changed", lambda x: p.set_fraction(x.get_value() / 100))
    return col(
        section(
            "Buttons",
            wrap(
                btn("Default"),
                btn("Suggested", None, "suggested-action"),
                btn("Destructive", None, "destructive-action"),
                G.ToggleButton(label="Toggle", active=True),
                split(),
                G.MenuButton(icon_name="open-menu-symbolic", menu_model=menu()),
                G.Button(label="Disabled", sensitive=False),
            ),
        ),
        section(
            "Selection",
            box(
                sw(True),
                sw(False),
                G.CheckButton(label="Checked", active=True),
                G.CheckButton(label="Mixed", inconsistent=True),
                r,
                G.CheckButton(group=r, label="Other"),
                G.DropDown(model=choices()),
            ),
            toggles(),
        ),
        section(
            "Text & input",
            box(
                entry(),
                G.PasswordEntry(
                    placeholder_text="Password", show_peek_icon=True, hexpand=True
                ),
                spin(),
            ),
            box(
                *[
                    G.Entry(
                        text=n,
                        css_classes=[c] if c else [],
                        hexpand=True,
                        width_chars=9,
                    )
                    for n, c in [
                        ("Normal", ""),
                        ("Warning", "warning"),
                        ("Error", "error"),
                    ]
                ]
            ),
        ),
        section(
            "Levels & activity",
            box(
                icon("audio-volume-high-symbolic"),
                s,
                G.VolumeButton(),
                G.Spinner(spinning=True),
            ),
            p,
            G.LevelBar(
                min_value=0, max_value=10, value=7, mode=G.LevelBarMode.DISCRETE
            ),
        ),
        spacing=18,
    )


def buttons():
    a = G.ToggleButton(label="Left", active=True)
    b = G.ToggleButton(label="Middle", group=a)
    c = G.ToggleButton(label="Right", group=a)
    linked = box(a, b, c, spacing=0)
    linked.add_css_class("linked")
    pop = G.Popover(child=pad(label("A custom popover")))
    link = G.LinkButton(uri="https://gtk.org", label="Link")
    link.connect("activate-link", lambda *_: (note("Link preview"), True)[1])
    return col(
        section(
            "Styles",
            wrap(
                *(
                    btn(c.title(), None, c)
                    for c in [
                        "flat",
                        "raised",
                        "pill",
                        "suggested-action",
                        "destructive-action",
                        "opaque",
                    ]
                ),
                link,
                G.Button(icon_name="list-add-symbolic", css_classes=["circular"]),
                G.ToggleButton(label="Toggle"),
                G.Button(child=box(icon("starred-symbolic"), label("Favorite"))),
            ),
            linked,
            toggles(),
        ),
        section(
            "Menus & popovers",
            wrap(
                split(),
                G.MenuButton(label="Menu", menu_model=menu()),
                G.MenuButton(label="Popover", popover=pop),
                G.MenuButton(label="Emoji", popover=G.EmojiChooser()),
                G.VolumeButton(),
            ),
        ),
        section(
            "Pickers",
            wrap(
                G.ColorDialogButton(dialog=G.ColorDialog()),
                G.FontDialogButton(dialog=G.FontDialog()),
                G.ColorButton(),
                G.FontButton(),
            ),
        ),
        section(
            "States",
            box(
                sw(True),
                sw(False),
                G.Switch(active=True, sensitive=False),
                G.CheckButton(label="Disabled", active=True, sensitive=False),
                G.CheckButton(label="Inconsistent", inconsistent=True),
            ),
        ),
    )


def inputs():
    t = G.TextView(wrap_mode=G.WrapMode.WORD_CHAR, height_request=118)
    t.get_buffer().set_text(
        "Select and edit this text.\nThe selection, caret and context menu use the current theme."
    )
    bar = G.SearchBar(search_mode_enabled=True, show_close_button=True)
    q = G.SearchEntry()
    bar.set_child(q)
    bar.connect_entry(q)
    return col(
        section(
            "Search",
            G.SearchEntry(),
            btn(
                "Toggle search bar",
                lambda: bar.set_search_mode(not bar.get_search_mode()),
            ),
            bar,
        ),
        section(
            "Entries",
            entry(),
            G.Text(text="GtkText"),
            G.PasswordEntry(placeholder_text="Password", show_peek_icon=True),
            G.EditableLabel(text="Click to edit this label"),
            box(
                spin(),
                G.DropDown(model=choices()),
                G.Entry(text="Read only", editable=False),
            ),
        ),
        section("Multiline", G.Frame(child=t)),
        section("Calendar", G.Calendar()),
    )


def prefs():
    lb = G.ListBox(selection_mode=G.SelectionMode.NONE)
    for name, control in [
        ("Notifications", sw(True)),
        ("Appearance", G.DropDown(model=choices())),
        ("Volume", G.VolumeButton()),
        ("Repeat", spin()),
        ("Name", G.Entry()),
        ("Password", G.PasswordEntry(show_peek_icon=True)),
        ("Synchronize", sw(False)),
    ]:
        l = label(name)
        l.set_hexpand(True)
        lb.append(pad(box(l, control), 9))
    return section(
        "Settings rows",
        lb,
        G.Expander(
            label="More options", child=pad(G.CheckButton(label="Autostart"), 12)
        ),
    )


def text():
    return col(
        section(
            "Typography",
            *(
                label(c.title().replace("-", " ") + "   The quick brown fox", c)
                for c in [
                    "title-1",
                    "title-2",
                    "title-3",
                    "title-4",
                    "heading",
                    "body",
                    "caption",
                    "monospace",
                    "dim-label",
                ]
            ),
            wrap(
                *(
                    label(z.title(), z)
                    for z in ["accent", "success", "warning", "error"]
                )
            ),
            G.Inscription(text="GtkInscription — a line of text"),
            box(
                G.ShortcutLabel(accelerator="<Control>s"),
                G.ShortcutLabel(accelerator="<Control>p"),
            ),
        ),
        section(
            "Symbolic icons",
            wrap(
                *(
                    G.Image(icon_name=n + "-symbolic", pixel_size=28)
                    for n in [
                        "folder",
                        "mail-unread",
                        "emblem-ok",
                        "dialog-warning",
                        "dialog-error",
                        "weather-clear",
                        "starred",
                    ]
                ),
            ),
        ),
    )


def levels():
    ss = scale(40)
    ss.set_draw_value(True)
    for x in [0, 25, 50, 75, 100]:
        ss.add_mark(x, G.PositionType.BOTTOM, str(x))
    p = G.ProgressBar(show_text=True, fraction=0.4)
    ss.connect("value-changed", lambda s: p.set_fraction(s.get_value() / 100))
    return col(
        section(
            "Scales",
            ss,
            scale(75),
            G.Scrollbar(
                orientation=0, adjustment=G.Adjustment(lower=0, upper=100, page_size=24)
            ),
            box(
                G.VolumeButton(),
                G.ScaleButton(
                    adjustment=G.Adjustment(
                        lower=0, upper=100, value=50, step_increment=1
                    ),
                    icons=["audio-volume-high-symbolic"],
                ),
                G.Spinner(spinning=True),
            ),
        ),
        section(
            "Progress",
            p,
            *(
                G.LevelBar(min_value=0, max_value=10, value=x, mode=m)
                for m in [0, 1]
                for x in [1, 5, 10]
            ),
        ),
        section(
            "Vertical",
            box(
                *(
                    G.Scale(
                        orientation=1,
                        adjustment=G.Adjustment(lower=0, upper=100, value=val),
                        height_request=145,
                    )
                    for val in [20, 50, 80]
                ),
                G.ProgressBar(orientation=1, fraction=0.6),
                G.LevelBar(orientation=1, value=0.7),
            ),
        ),
    )


def factory():
    f = G.SignalListItemFactory()
    f.connect("setup", lambda _, i: i.set_child(pad(G.Label(xalign=0), 9)))
    f.connect("bind", lambda _, i: i.get_child().set_label(i.get_item().get_string()))
    return f


def lists():
    names = G.StringList.new(
        ["Documents", "Pictures", "Downloads", "Music", "Videos", "Templates"]
    )
    l = G.ListView(model=G.SingleSelection(model=names), factory=factory())
    grid = G.GridView(
        model=G.MultiSelection(model=names),
        factory=factory(),
        max_columns=3,
        min_columns=3,
    )
    cv = G.ColumnView(model=G.SingleSelection(model=names), show_row_separators=True)
    for colname, data in [("Folder", names), ("Type", names)]:
        f = factory()
        if colname == "Type":
            f.connect("bind", lambda _, i: i.get_child().set_label("Directory"))
        cv.append_column(G.ColumnViewColumn(title=colname, factory=f, expand=True))
    lb = G.ListBox(css_classes=["boxed-list"])
    for n in ["Local", "Network", "Recent"]:
        lb.append(pad(label(n), 12))
    return col(
        label("List box", "heading"),
        lb,
        section("List & grid", G.Paned(start_child=l, end_child=grid, position=200)),
        section("Column view", cv),
    )


def navigation():
    def nb(pos):
        w = G.Notebook(tab_pos=pos)
        for n in ["General", "Details", "History"]:
            w.append_page(pad(label(n), 20), label(n))
        return w

    return col(
        *(
            section(n, nb(pos))
            for n, pos in [
                ("Top", G.PositionType.TOP),
                ("Left", G.PositionType.LEFT),
                ("Bottom", G.PositionType.BOTTOM),
                ("Right", G.PositionType.RIGHT),
            ]
        )
    )


def layouts():
    flow = G.FlowBox()
    for n in ["Blue", "Green", "Pink", "Teal", "Orange", "Purple"]:
        flow.append(pad(label(n), 8))
    r = G.Revealer(child=pad(label("Revealed content"), 18), reveal_child=True)
    return col(
        section("Flow box", flow),
        section(
            "Transitions",
            btn(
                "Toggle revealer", lambda: r.set_reveal_child(not r.get_reveal_child())
            ),
            r,
            G.Expander(label="Expand", child=pad(label("Expanded"), 20)),
        ),
        section(
            "Window controls",
            G.HeaderBar(),
            G.WindowControls(
                side=G.PackType.END, decoration_layout=":minimize,maximize,close"
            ),
        ),
    )


def dialogs():
    def alert():
        d = G.AlertDialog(
            message="Discard changes?",
            detail="Preview only. No files will be changed.",
            buttons=["Cancel", "Discard"],
        )
        d.choose(win, None, None)

    def about():
        G.AboutDialog(
            transient_for=win,
            modal=True,
            program_name="Widget Gallery",
            version="GTK 4.24",
        ).present()

    def dialog():
        w = G.Window(title="Dialog", transient_for=win, modal=True, default_width=360)
        w.set_child(pad(col(label("Example dialog"), btn("Close", w.close)), 28))
        w.present()

    return col(
        section(
            "Dialogs",
            wrap(
                btn("Alert", alert),
                btn("About", about),
                btn("Dialog", dialog),
                btn("Open file", lambda: G.FileDialog().open(win, None, None)),
                btn(
                    "Select folder",
                    lambda: G.FileDialog().select_folder(win, None, None),
                ),
            ),
        ),
        section(
            "Pickers",
            box(
                G.ColorDialogButton(dialog=G.ColorDialog()),
                G.FontDialogButton(dialog=G.FontDialog()),
            ),
        ),
        section("Messages", btn("Show message", lambda: note("Changes saved"))),
    )


def media():
    video = G.Video()
    video.set_size_request(-1, 215)
    return col(
        section("Video", video, G.MediaControls(media_stream=video.get_media_stream())),
        section(
            "Picture",
            G.Picture.new_for_filename(
                "/usr/share/icons/Adwaita/scalable/places/folder-pictures.svg"
            ),
        ),
        section(
            "Aspect frame",
            G.AspectFrame(
                child=G.Image(icon_name="image-x-generic-symbolic", pixel_size=64)
            ),
        ),
    )


def legacy():
    combo = G.ComboBoxText()
    for n in ["First", "Second", "Third"]:
        combo.append_text(n)
    combo.set_active(0)
    st = G.ListStore(str)
    for name in ["Desktop", "Music", "Videos"]:
        st.append([name])
    tree = G.TreeView(model=st)
    tree.append_column(G.TreeViewColumn("Folders", G.CellRendererText(), text=0))
    status = G.Statusbar()
    status.push(1, "Ready")
    ib = G.InfoBar()
    ib.add_child(label("Information"))
    return col(
        section(
            "Compatibility widgets",
            combo,
            tree,
            G.IconView(model=st, text_column=0),
            ib,
            status,
            G.AppChooserButton(content_type="text/plain"),
        ),
        section(
            "File browser",
            G.FileChooserWidget(action=G.FileChooserAction.OPEN, height_request=330),
        ),
    )


def sidebars():
    st = G.Stack(hexpand=True, transition_type=G.StackTransitionType.CROSSFADE)
    for n in ["Documents", "Music", "Videos", "Pictures"]:
        st.add_titled(pad(label(n), 30), n, n)
    return col(
        section("Stack switcher", G.StackSwitcher(stack=st)),
        section(
            "Sidebar",
            G.Paned(start_child=G.StackSidebar(stack=st), end_child=st, position=200),
        ),
        section(
            "Paned",
            G.Paned(
                start_child=pad(label("Left"), 18),
                end_child=pad(label("Right"), 18),
                position=300,
                wide_handle=True,
            ),
        ),
    )


def containers():

    ab = G.ActionBar()
    ab.pack_start(btn("Add"))
    ab.pack_end(btn("Apply", None, "suggested-action"))
    grid = G.Grid(column_spacing=12, row_spacing=8)
    for i, k in enumerate(["One", "Two", "Three", "Four"]):
        grid.attach(btn(k), i % 2, i // 2, 1, 1)
    fixed = G.Fixed(height_request=56)
    fixed.put(btn("Fixed position"), 64, 10)
    ov = G.Overlay(child=G.Frame(child=pad(label("Overlay"))))
    ov.add_overlay(G.Image(icon_name="starred-symbolic", halign=G.Align.END))
    center = G.CenterBox()
    center.set_start_widget(label("Start"))
    center.set_center_widget(label("Center"))
    center.set_end_widget(label("End"))
    return col(
        section("Grid & fixed", grid, fixed),
        section("Center box & overlay", center, ov),
        section("Action bar", ab),
        section(
            "Expanding rows",
            G.TreeExpander(child=label("Tree expander")),
            G.ListBoxRow(child=label("List box row")),
        ),
    )


def inventory():
    info = []
    for lib, prefix in [(G, "Gtk")]:
        for name in dir(lib):
            cls = getattr(lib, name)
            if isinstance(cls, type) and issubclass(cls, G.Widget):
                info.append(prefix + "." + name)
    query = G.SearchEntry(placeholder_text="Filter installed widget classes")
    listing = G.ListBox(css_classes=["boxed-list"], selection_mode=G.SelectionMode.NONE)
    for n in info:
        listing.append(pad(label(n, "monospace"), 9))
    listing.set_filter_func(
        lambda row: query.get_text().lower() in row.get_child().get_text().lower()
    )
    query.connect("search-changed", lambda *_: listing.invalidate_filter())
    return col(
        label(f"{len(info)} installed widget classes", "title-2"),
        label(
            "Includes abstract classes, legacy widgets and supporting containers.",
            "dim-label",
        ),
        query,
        listing,
    )


if args.adwaita:
    def prefs():
        g = A.PreferencesGroup(
            title="Preferences", description="Changes here apply only to this preview."
        )
        a = A.ActionRow(title="Action row", subtitle="Secondary label")
        a.add_prefix(icon("folder-symbolic"))
        a.add_suffix(icon("go-next-symbolic"))
        a.set_activatable(True)
        a.connect("activated", lambda *_: note())
        x = A.ExpanderRow(title="More options")
        x.add_row(A.SwitchRow(title="Nested switch"))
        for w in [
            a,
            A.SwitchRow(title="Notifications", active=True),
            A.ComboRow(title="Appearance", model=choices()),
            A.SpinRow(
                title="Interval",
                adjustment=G.Adjustment(value=10, lower=1, upper=60, step_increment=1),
            ),
            x,
            A.EntryRow(title="Name"),
            A.PasswordEntryRow(title="Password"),
            A.ButtonRow(title="Add item", start_icon_name="list-add-symbolic"),
        ]:
            g.add(w)
        return g
    
    
    def navigation():
        stack = A.ViewStack()
        for title_, ico in [
            ("Home", "user-home"),
            ("Library", "folder"),
            ("Favorites", "starred"),
        ]:
            stack.add_titled_with_icon(
                pad(label(title_, "title-2"), 24), title_, title_, ico + "-symbolic"
            )
        tabs = A.TabView()
        for n in ["Overview", "Files", "Activity"]:
            tabs.append(pad(label(n), 18)).set_title(n)
        nb = G.Notebook()
        for n in ["General", "Details", "History"]:
            nb.append_page(pad(label(n), 16), label(n))
        cr = A.Carousel(height_request=80)
        for i in range(1, 5):
            cr.append(label("Page " + str(i), "title-2"))
    
        def move(d):
            cr.scroll_to(cr.get_nth_page((round(cr.get_position()) + d) % 4), True)
    
        return col(
            section(
                "View switchers",
                A.ViewSwitcher(stack=stack),
                A.InlineViewSwitcher(stack=stack),
                stack,
                A.ViewSwitcherBar(stack=stack, reveal=True),
            ),
            section(
                "Tabs",
                box(
                    A.TabBar(view=tabs, autohide=False, hexpand=True),
                    A.TabButton(view=tabs),
                ),
                tabs,
                nb,
            ),
            section(
                "Carousel",
                box(
                    btn("‹", lambda: move(-1)),
                    A.Clamp(child=cr, hexpand=True),
                    btn("›", lambda: move(1)),
                ),
                A.CarouselIndicatorDots(carousel=cr),
                A.CarouselIndicatorLines(carousel=cr),
            ),
        )
    
    
    def layouts():
        stack = G.Stack()
        for n in ["Inbox", "Archive", "Trash"]:
            stack.add_titled(label(n, "title-2"), n, n)
        reveal = G.Revealer(child=label("Revealed content"), reveal_child=True)
        nav = A.NavigationView()
        nav.add(
            A.NavigationPage.new(
                btn(
                    "Open next page",
                    lambda: nav.push(
                        A.NavigationPage.new(btn("Back", lambda: nav.pop()), "Details")
                    ),
                ),
                "Start",
            )
        )
        sheet = A.BottomSheet(
            content=btn("Open bottom sheet", lambda: sheet.set_open(True)),
            sheet=pad(btn("Dismiss", lambda: sheet.set_open(False)), 25),
            height_request=150,
        )
        flow = G.FlowBox()
        for n in ["Blue", "Green", "Pink", "Teal", "Orange", "Purple"]:
            flow.append(pad(label(n), 8))
        return col(
            section(
                "Stack & sidebar",
                G.StackSwitcher(stack=stack),
                box(G.StackSidebar(stack=stack), G.Separator(orientation=1), stack),
            ),
            section(
                "Flow box",
                flow,
                G.Expander(label="Expand", child=pad(label("Expanded content"))),
                btn(
                    "Toggle revealer",
                    lambda: reveal.set_reveal_child(not reveal.get_reveal_child()),
                ),
                reveal,
            ),
            section("Navigation & sheets", nav, sheet),
        )
    
    
    def sidebars():
        view = A.ViewStack()
        side = A.Sidebar()
        group = A.SidebarSection.new()
        for name, ico in [
            ("Overview", "user-home"),
            ("Network", "network-wired"),
            ("Appearance", "applications-graphics"),
        ]:
            group.append(A.SidebarItem.new(name))
            view.add_titled_with_icon(
                pad(label(name, "title-2"), 10), name, name, ico + "-symbolic"
            )
        side.append(group)
        split = A.OverlaySplitView(
            sidebar=side, content=label("Content", "title-2"), height_request=168
        )
        toggle = btn(
            "Toggle sidebar", lambda: split.set_show_sidebar(not split.get_show_sidebar())
        )
        ns = A.NavigationSplitView(height_request=132)
        ns.set_sidebar(A.NavigationPage.new(label("Sidebar"), "Sidebar"))
        ns.set_content(A.NavigationPage.new(label("Detail"), "Detail"))
        return col(
            section("Sidebar", toggle, split),
            section(
                "View switcher sidebar",
                box(A.ViewSwitcherSidebar(stack=view), G.Separator(orientation=1), view),
            ),
            section("Navigation split view", ns),
        )
    
    
    def containers():
        multi = A.MultiLayoutView()
        layout = A.Layout.new(A.LayoutSlot.new("item"))
        multi.add_layout(layout)
        multi.set_child("item", A.Bin(child=label("Layout slot")))
        ab = G.ActionBar()
        ab.pack_start(btn("Add"))
        ab.pack_end(btn("Apply", None, "suggested-action"))
        grid = G.Grid(column_spacing=12, row_spacing=8)
        for i, k in enumerate(["One", "Two", "Three", "Four"]):
            grid.attach(btn(k), i % 2, i // 2, 1, 1)
        fixed = G.Fixed(height_request=56)
        fixed.put(btn("Fixed position"), 64, 10)
        ov = G.Overlay(child=G.Frame(child=pad(label("Overlay"))))
        ov.add_overlay(G.Image(icon_name="starred-symbolic", halign=G.Align.END))
        center = G.CenterBox()
        center.set_start_widget(label("Start"))
        center.set_center_widget(label("Center"))
        center.set_end_widget(label("End"))
        return col(
            section("Multi-layout view", multi),
            section("Grid & fixed", grid, fixed),
            section("Center box & overlay", center, ov),
            section("Action bar", ab),
            section(
                "Expanding rows",
                G.TreeExpander(child=label("Tree expander")),
                G.ListBoxRow(child=label("List box row")),
            ),
        )
    
    
    def dialogs():
        def alert():
            d = A.AlertDialog(
                heading="Discard changes?",
                body="This is a preview. No files will be changed.",
            )
            d.add_response("cancel", "Cancel")
            d.add_response("ok", "Discard")
            d.set_response_appearance("ok", A.ResponseAppearance.DESTRUCTIVE)
            d.present(win)
    
        def about():
            A.AboutDialog(
                application_name="Widget Gallery",
                version="1.0",
                developer_name="GTK Preview",
                application_icon="applications-graphics-symbolic",
            ).present(win)
    
        def preferences():
            d = A.PreferencesDialog()
            p = A.PreferencesPage(title="General")
            p.add(prefs())
            d.add(p)
            d.present(win)
    
        def dialog():
            d = A.Dialog(title="Preview", content_width=400, content_height=240)
            d.set_child(col(A.HeaderBar(), pad(btn("Close", d.close))))
            d.present(win)
    
        banner = A.Banner(
            title="This is an example notification", revealed=True, button_label="Dismiss"
        )
        banner.connect("button-clicked", lambda *_: banner.set_revealed(False))
        return col(
            section(
                "Notifications",
                banner,
                wrap(
                    btn("Show banner", lambda: banner.set_revealed(True)),
                    btn("Show toast", lambda: note("Changes saved")),
                ),
            ),
            section(
                "Dialogs",
                wrap(
                    btn("Alert", alert),
                    btn("About", about),
                    btn("Preferences", preferences),
                    btn("Dialog", dialog),
                    btn("Open file", lambda: G.FileDialog().open(win, None, None)),
                    btn(
                        "Select folder",
                        lambda: G.FileDialog().select_folder(win, None, None),
                    ),
                ),
            ),
            A.StatusPage(
                title="No results",
                description="Try another search.",
                icon_name="system-search-symbolic",
                child=btn("Try again", lambda: note("Searching…")),
            ),
        )

pages = {
    "Overview": overview,
    "Buttons & menus": buttons,
    "Text input & calendar": inputs,
    "Preferences": prefs,
    "Type & icons": text,
    "Sliders & progress": levels,
    "Lists & grids": lists,
    "Notebook tabs": navigation,
    "Layouts & navigation": layouts,
    "Dialogs & notifications": dialogs,
    "Pictures & video": media,
    "Sidebars & split views": sidebars,
    "Containers": containers,
    "Legacy GTK": legacy,
    "Widget index": inventory,
}
stack = G.Stack(vexpand=True, hhomogeneous=False, vhomogeneous=False)
picker = G.DropDown(model=G.StringList.new(list(pages)), hexpand=True)
prev = btn("‹", lambda: picker.set_selected((picker.get_selected() - 1) % len(pages)))
nxt = btn("›", lambda: picker.set_selected((picker.get_selected() + 1) % len(pages)))
count = label("", "dim-label")


def select(*_):
    i = picker.get_selected()
    n = list(pages)[i]
    if stack.get_child_by_name(n) is None:
        widget = pages[n]()
        scroll = G.ScrolledWindow(
            hscrollbar_policy=G.PolicyType.NEVER, child=pad(widget, 20)
        )
        stack.add_named(scroll, n)
    stack.set_visible_child_name(n)
    count.set_label(f"{i + 1} / {len(pages)}")


picker.connect("notify::selected", select)
bar.set_child(
    col(pad(box(prev, picker, nxt, count), 12), G.Separator(), stack, spacing=0)
)
loop = GLib.MainLoop()
win.connect("close-request", lambda *_: loop.quit())
select()
if "test" in sys.argv:
    for i, n in enumerate(pages):
        print(n, flush=True)
        picker.set_selected(i)
        select()
    picker.set_selected(0)
    GLib.timeout_add(1200, loop.quit)
picker.set_selected(args.page)
win.present()

if __name__ == "__main__":
    loop.run()
