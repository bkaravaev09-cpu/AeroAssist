"""Window icon helper."""

import logging

from core.paths import resource_path

logger = logging.getLogger(__name__)
ICON_FILE = "assets/app_icon.ico"


def apply_icon(window):
    """Set the application icon on a CustomTkinter window.

    CustomTkinter installs its own default icon about 200 ms after a window is
    created, which would overwrite ours; set it just after that.
    """
    path = resource_path(ICON_FILE)

    def set_icon():
        try:
            if window.winfo_exists() and path.exists():
                window.iconbitmap(str(path))
        except Exception:
            logger.debug("Unable to set the window icon", exc_info=True)

    try:
        window.after(300, set_icon)
    except Exception:
        logger.debug("Unable to schedule the window icon", exc_info=True)
