"""The drawing on the side tray tab (IngeTrazo 0.6.2 and later show tabs as
icons only; without one the host draws the title's initial).

Drawn like the host's tool icons: the shape in the palette's text colour,
the detail that defines it in the host accent, redrawn when either changes.
The SVG lives here, not in a file, because the release zip carries only
``.py`` and ``.json`` files.
"""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, QTimer
from PySide6.QtGui import QIcon, QPalette, QPixmap
from PySide6.QtWidgets import QApplication, QTabBar

# A component box and the arrow it stretches along: what the extension
# adds to a component is that its size drives its parts.
INK = ('<path d="M3 9h10v10H3zM3 9l4-4h10l-4 4M17 5v10l-4 4"/>')
ACCENT = ('<path d="M17 12h5M19 9l3 3-3 3"/>')


def svg(ink: str, accent: str, size: int = 48) -> str:
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" '
            'viewBox="0 0 24 24"><g fill="none" stroke="%s" stroke-width="1.75" '
            'stroke-linecap="round" stroke-linejoin="round" '
            'transform="translate(12 12) scale(0.86) translate(-12 -12)">'
            '%s<g stroke="%s">%s</g></g></svg>' % (size, size, ink, INK, accent, ACCENT))


def colours() -> tuple[str, str]:
    app = QApplication.instance()
    ink = app.palette().color(QPalette.WindowText).name() if app else "#30343a"
    try:
        from views.theme import accent_color
        accent = accent_color().name()
    except Exception:  # noqa: BLE001 - an older or headless host: IngeTrazo orange
        accent = "#f37329"
    return ink, accent


def panel_icon() -> QIcon:
    pix = QPixmap()
    pix.loadFromData(svg(*colours()).encode(), "SVG")
    pix.setDevicePixelRatio(2.0)
    return QIcon(pix)


def _main_window(dock):
    """The host window: the dock's parent, or (a floating tray in 0.6.3) the
    one above it."""
    window = dock.parentWidget() if hasattr(dock, "parentWidget") else None
    while window is not None and not hasattr(window, "set_dock_icon"):
        window = window.parentWidget()
    return window


def _apply(dock) -> None:
    window = _main_window(dock)
    if window is None:
        return
    drawn = panel_icon()
    dock.setWindowIcon(drawn)
    # Qt copies a dock's icon into its tab only as the tab forms; an existing
    # tab (a theme change) is found by the dock's address in the tab's data.
    import shiboken6
    address = shiboken6.getCppPointer(dock)[0]
    for bar in window.findChildren(QTabBar):
        for i in range(bar.count()):
            try:
                if int(bar.tabData(i) or 0) == address:
                    bar.setTabIcon(i, drawn)
            except (TypeError, ValueError):
                pass


class _Repaint(QObject):
    """Redraws the tab icon after a palette, theme or accent change."""

    def __init__(self, dock, watched) -> None:
        super().__init__(watched)
        self.dock = dock
        self.timer = QTimer(self, singleShot=True, interval=0)
        self.timer.timeout.connect(self.repaint)

    def repaint(self) -> None:
        import shiboken6
        if shiboken6.isValid(self.dock):
            _apply(self.dock)

    def eventFilter(self, obj, event) -> bool:
        if event.type() in (QEvent.PaletteChange, QEvent.ApplicationPaletteChange,
                            QEvent.ThemeChange, QEvent.StyleChange):
            self.timer.start()
        return False


def decorate(dock, widget) -> None:
    """Give ``dock`` the drawing on hosts that show tabs as icons (they have
    ``set_dock_icon``); on 0.6.0 and 0.6.1 the tab keeps its name."""
    if _main_window(dock) is None:
        return
    _apply(dock)
    watcher = _Repaint(dock, widget)
    widget.installEventFilter(watcher)
