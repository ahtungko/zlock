"""
System tray application using pystray.
"""

import asyncio
import threading
from typing import Optional, Callable

try:
    import pystray
    from PIL import Image, ImageDraw
    PYSTRAY_AVAILABLE = True
except ImportError:
    pystray = None
    Image = None
    ImageDraw = None
    PYSTRAY_AVAILABLE = False
except Exception as e:
    # Handle cases where pystray is available but can't initialize (e.g., no display)
    pystray = None
    Image = None
    ImageDraw = None
    PYSTRAY_AVAILABLE = False

# Import typing for type hints
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from PIL import Image as PILImage
    import pystray as PystrayModule


class SystemTrayApp:
    """System tray application for ZLock."""
    
    def __init__(self, config, scanner=None, lock_manager=None):
        self.config = config
        self.scanner = scanner
        self.lock_manager = lock_manager
        self.icon: Optional[pystray.Icon] = None
        self._running = False
        self._loop = None
        self._thread = None
    
    async def start(self) -> None:
        """Start the system tray application."""
        if not PYSTRAY_AVAILABLE:
            print("System tray not available (pystray not installed or no display)")
            return
        
        if self._running:
            return
        
        self._running = True
        
        # Create tray icon
        self.icon = pystray.Icon(
            "zlock",
            icon=self._create_icon(),
            title="ZLock - Bluetooth Proximity Unlock",
            menu=self._create_menu()
        )
        
        # Run icon in separate thread
        self._thread = threading.Thread(target=self._run_icon, daemon=True)
        self._thread.start()
    
    async def stop(self) -> None:
        """Stop the system tray application."""
        if not self._running or not self.icon:
            return
        
        self._running = False
        self.icon.stop()
        
        if self._thread:
            self._thread.join(timeout=5)
    
    def _run_icon(self) -> None:
        """Run the pystray icon."""
        if self.icon:
            self.icon.run()
    
    def _create_icon(self) -> Optional['PILImage.Image']:
        """Create the tray icon image."""
        if not Image or not ImageDraw:
            return None
        
        # Create a simple blue lock icon
        image = Image.new('RGB', (64, 64), color='white')
        draw = ImageDraw.Draw(image)
        
        # Draw a simple lock shape
        draw.rectangle([16, 28, 48, 56], fill='blue', outline='darkblue')
        draw.rectangle([20, 16, 44, 32], fill='none', outline='darkblue', width=4)
        draw.ellipse([28, 36, 36, 44], fill='white')
        
        return image
    
    def _create_menu(self) -> Optional['PystrayModule.Menu']:
        """Create the context menu."""
        if not pystray:
            return None
        
        return pystray.Menu(
            pystray.MenuItem("Status", self._show_status, enabled=False),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Lock Now", self._lock_now),
            pystray.MenuItem("Unlock Now", self._unlock_now),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Settings", self._open_settings),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Exit", self._exit)
        )
    
    def _show_status(self, icon, item) -> None:
        """Show current status."""
        if self.lock_manager:
            state = self.lock_manager.get_current_state()
            print(f"Current status: {state.value}")
    
    def _lock_now(self, icon, item) -> None:
        """Lock the system now."""
        if self.lock_manager:
            asyncio.create_task(self.lock_manager.lock_system())
    
    def _unlock_now(self, icon, item) -> None:
        """Unlock the system now."""
        if self.lock_manager:
            asyncio.create_task(self.lock_manager.unlock_system())
    
    def _open_settings(self, icon, item) -> None:
        """Open settings dialog."""
        print("Settings dialog not implemented yet")
    
    def _exit(self, icon, item) -> None:
        """Exit the application."""
        if self.icon:
            self.icon.stop()
    
    def update_status(self, status: str) -> None:
        """Update the tray icon tooltip."""
        if self.icon:
            self.icon.title = f"ZLock - {status}"
    
    def update_icon(self, locked: bool) -> None:
        """Update the icon based on lock state."""
        if self.icon:
            self.icon.icon = self._create_icon(locked=locked)