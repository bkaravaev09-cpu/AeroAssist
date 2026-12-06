"""System tray icon (pystray). Commands are queued for the GUI thread, never run here."""

import logging

from core.i18n import t
from core.paths import resource_path
from core.version import APP_NAME, __version__

logger = logging.getLogger(__name__)


def _load_image():
    from PIL import Image, ImageDraw

    path = resource_path("assets/app_icon.ico")
    try:
        if path.exists():
            image = Image.open(path)
            image.load()
            return image.convert("RGBA")
    except Exception:
        logger.exception("Unable to load the tray icon")
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    ImageDraw.Draw(image).ellipse((4, 4, 60, 60), fill=(31, 83, 141, 255))
    return image


class TrayIcon:
    """``on_command(name)`` receives show / toggle / voice / keyboard / exit."""

    def __init__(self, on_command, is_running):
        self._on_command = on_command
        self._is_running = is_running
        self._icon = None

    @property
    def active(self):
        return self._icon is not None

    def start(self):
        """Create and show the icon; False when pystray or the tray is unavailable."""
        try:
            import pystray
        except ImportError:
            logger.warning("pystray is not installed: no tray icon")
            return False

        def command(name):
            return lambda icon, item: self._on_command(name)

        menu = pystray.Menu(
            pystray.MenuItem(lambda item: t("tray_show"), command("show"), default=True),
            pystray.MenuItem(
                lambda item: t("stop_tracking" if self._is_running() else "start_tracking"),
                command("toggle"),
            ),
            pystray.MenuItem(lambda item: t("tray_voice"), command("voice")),
            pystray.MenuItem(lambda item: t("keyboard_button"), command("keyboard")),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(lambda item: t("tray_exit"), command("exit")),
        )
        try:
            self._icon = pystray.Icon(APP_NAME, _load_image(), f"{APP_NAME} {__version__}", menu)
            self._icon.run_detached()
        except Exception:
            logger.exception("Unable to start the tray icon")
            self._icon = None
            return False
        return True

    def stop(self):
        icon, self._icon = self._icon, None
        if icon is not None:
            try:
                icon.stop()
            except Exception:
                logger.exception("Unable to stop the tray icon")
