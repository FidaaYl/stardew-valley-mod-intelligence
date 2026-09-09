# -*- coding: utf-8 -*-
"""Desktop application launcher creating native Windows window using pywebview."""
import time
from typing import Optional
import webview

from stardew_mod_intel.ui.bridge import DesktopBridge
from stardew_mod_intel.ui.server import LocalUIServer
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("ui.app")

def launch_gui(browser_only: bool = False, port: int = 8765, open_browser: bool = False) -> str:
    """Launch the Stardew Valley Mod Intelligence Desktop GUI."""
    bridge = DesktopBridge()
    server = LocalUIServer(port=port, bridge=bridge)
    url = server.start()

    if browser_only:
        print(f"Desktop GUI server active at {url} (Browser Testing Mode)")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        return url

    # Create native Windows desktop window powered by Edge WebView2
    window = webview.create_window(
        title="Stardew Valley Mod Intelligence",
        url=url,
        js_api=bridge,
        width=1280,
        height=820,
        min_size=(1024, 700),
        background_color="#090d16"
    )
    bridge.set_window(window)

    logger.info("Starting native desktop window via Edge WebView2...")
    webview.start(debug=False)
    return url
