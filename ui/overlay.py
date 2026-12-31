import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


CSS = b"""
window.cleaner-root {
    background-color: transparent;
}

box.cleaner-card {
    background-color: rgba(45, 45, 48, 0.80);
    border: 1px solid rgba(255, 255, 255, 0.16);
}

label.overlay-title {
    color: #f0f0f0;
    font-size: 16px;
    font-weight: 600;
    letter-spacing: 0.4px;
}

label.overlay-sub {
    color: rgba(240, 240, 240, 0.78);
    font-size: 12px;
}
"""


class CleanerOverlay(Gtk.Window):
    def __init__(self):
        super().__init__(type=Gtk.WindowType.TOPLEVEL)

        self.set_decorated(False)
        self.set_keep_above(True)
        self.set_skip_taskbar_hint(True)
        self.set_skip_pager_hint(True)
        self.set_resizable(False)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_accept_focus(False)
        self.set_app_paintable(True)

        screen = self.get_screen()
        visual = screen.get_rgba_visual()
        if visual and screen.is_composited():
            self.set_visual(visual)

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        self.get_style_context().add_class("cleaner-root")

        # Put the 80% gray tint on the inner box so GTK/Wayland actually paints it
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.get_style_context().add_class("cleaner-card")
        box.set_size_request(320, 110)
        box.set_valign(Gtk.Align.CENTER)
        box.set_halign(Gtk.Align.CENTER)
        box.set_margin_top(0)
        box.set_margin_bottom(0)
        box.set_margin_start(0)
        box.set_margin_end(0)

        # Inner padding wrapper so text stays centered inside the box
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        inner.set_valign(Gtk.Align.CENTER)
        inner.set_halign(Gtk.Align.CENTER)
        inner.set_margin_top(20)
        inner.set_margin_bottom(20)
        inner.set_margin_start(28)
        inner.set_margin_end(28)

        self.title_label = Gtk.Label(label="KEYBOARD LOCKED")
        self.title_label.get_style_context().add_class("overlay-title")

        self.sub_label = Gtk.Label(label="Safe to wipe. Toggle from tray to unlock.")
        self.sub_label.get_style_context().add_class("overlay-sub")

        inner.pack_start(self.title_label, False, False, 0)
        inner.pack_start(self.sub_label, False, False, 0)
        box.pack_start(inner, True, True, 0)
        self.add(box)

    def show_overlay(self):
        self.show_all()

    def hide_overlay(self):
        self.hide()
    
    def set_count(self, count: int) -> None:
        self.title_label.set_text("KEYBOARD LOCKED")
        word = "keypress" if count == 1 else "keypresses"
        self.sub_label.set_text(f"Safe to wipe • {count} {word} blocked")

    def show_summary(self, count: int) -> None:
        self.title_label.set_text("ALL CLEAN")
        word = "keypress" if count == 1 else "keypresses"
        self.sub_label.set_text(
            f"Cleaned {count} {word} without sending a single email."
        )
        self.show_all()
        