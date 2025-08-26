#!/usr/bin/env python3
"""
DDC Display Brightness GUI
A GTK4 application for adjusting external display brightness using ddcutil
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
gi.require_version('Gio', '2.0')
gi.require_version('Notify', '0.7')

from gi.repository import Gtk, Gdk, Gio, Notify, GLib
import subprocess
import json
import os
import threading
import time
from typing import Dict, List, Optional, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class Display:
    """Represents a display with DDC capabilities"""
    
    def __init__(self, bus: int, edid: str, name: str):
        self.bus = bus
        self.edid = edid
        self.name = name
        self.current_brightness = 0
        self.max_brightness = 100
        self._load_brightness()
    
    def _load_brightness(self):
        """Load current brightness from display"""
        try:
            result = subprocess.run(
                ['ddcutil', 'getvcp', '10', '--bus', str(self.bus)],
                capture_output=True, text=True, timeout=5
            )
            if result.returncode == 0:
                # Parse output like "VCP code 0x10 (Brightness): current value = 75, max value = 100"
                output = result.stdout.strip()
                logger.debug(f"Brightness output for {self.name}: {output}")
                
                # Look for current value and max value
                import re
                current_match = re.search(r'current value\s*=\s*(\d+)', output)
                max_match = re.search(r'max value\s*=\s*(\d+)', output)
                
                if current_match and max_match:
                    self.current_brightness = int(current_match.group(1))
                    self.max_brightness = int(max_match.group(1))
                    logger.debug(f"Parsed brightness: {self.current_brightness}/{self.max_brightness}")
                else:
                    logger.warning(f"Could not parse brightness values from: {output}")
                    self.current_brightness = 50
                    self.max_brightness = 100
        except Exception as e:
            logger.warning(f"Failed to load brightness for {self.name}: {e}")
            self.current_brightness = 50
            self.max_brightness = 100
    
    def set_brightness(self, value: int) -> bool:
        """Set brightness value (0-100)"""
        try:
            # Clamp value
            value = max(0, min(100, value))
            
            result = subprocess.run(
                ['ddcutil', 'setvcp', '10', str(value), '--bus', str(self.bus)],
                capture_output=True, text=True, timeout=5
            )
            
            if result.returncode == 0:
                self.current_brightness = value
                return True
            else:
                logger.error(f"Failed to set brightness: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error setting brightness: {e}")
            return False
    
    def refresh_brightness(self):
        """Refresh current brightness from display"""
        self._load_brightness()

class DDCDisplayManager:
    """Manages DDC displays and operations"""
    
    def __init__(self):
        self.displays: Dict[int, Display] = {}
        self.settings_file = os.path.expanduser("~/.config/ddc-brightness-gui/settings.json")
        self._ensure_config_dir()
        self._load_displays()
        self._load_settings()
    
    def _ensure_config_dir(self):
        """Ensure configuration directory exists"""
        config_dir = os.path.dirname(self.settings_file)
        os.makedirs(config_dir, exist_ok=True)
    
    def _load_displays(self):
        """Detect and load available displays"""
        try:
            result = subprocess.run(
                ['ddcutil', 'detect'],
                capture_output=True, text=True, timeout=10
            )
            
            if result.returncode != 0:
                logger.error(f"ddcutil detect failed: {result.stderr}")
                return
            
            current_bus = None
            current_name = None
            current_edid = "default"  # We don't actually need the full EDID for functionality
            is_invalid_display = False
            
            for line in result.stdout.split('\n'):
                line = line.strip()
                
                if line.startswith('Display'):
                    # Parse: "Display 1"
                    parts = line.split()
                    if len(parts) >= 2:
                        current_bus = int(parts[1])
                        current_name = None  # Reset for new display
                        current_edid = "default"
                        is_invalid_display = False
                elif line.startswith('Invalid display'):
                    # Mark this display as invalid/unsupported
                    is_invalid_display = True
                elif line.startswith('I2C bus:'):
                    # Parse: "I2C bus: /dev/i2c-4"
                    parts = line.split()
                    if len(parts) >= 3:
                        current_bus = int(parts[2].split('-')[1])
                elif line.startswith('Model:'):
                    # Parse: "Model: Pixio PX277P"
                    current_name = line.split(':', 1)[1].strip()
                    
                    # Create display if we have both bus and name
                    if current_bus is not None and current_name:
                        # Skip invalid/laptop displays that don't support DDC/CI
                        if not is_invalid_display:
                            self.displays[current_bus] = Display(current_bus, current_edid, current_name)
                            logger.info(f"Added display: {current_name} on bus {current_bus}")
                        else:
                            logger.info(f"Skipping invalid/unsupported display: {current_name} on bus {current_bus}")
                        
                        # Reset for next display
                        current_bus = None
                        current_name = None
                        current_edid = "default"
                        is_invalid_display = False
                        
        except Exception as e:
            logger.error(f"Error detecting displays: {e}")
    
    def _load_settings(self):
        """Load saved brightness settings"""
        if not os.path.exists(self.settings_file):
            return
        
        try:
            with open(self.settings_file, 'r') as f:
                settings = json.load(f)
                
            for bus_str, brightness in settings.items():
                bus = int(bus_str)
                if bus in self.displays:
                    self.displays[bus].set_brightness(brightness)
                    
        except Exception as e:
            logger.error(f"Error loading settings: {e}")
    
    def save_settings(self):
        """Save current brightness settings"""
        try:
            settings = {str(bus): display.current_brightness 
                       for bus, display in self.displays.items()}
            
            with open(self.settings_file, 'w') as f:
                json.dump(settings, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving settings: {e}")
    
    def refresh_all_displays(self):
        """Refresh all display information"""
        for display in self.displays.values():
            display.refresh_brightness()
    
    def get_display_list(self) -> List[Display]:
        """Get list of available displays"""
        return list(self.displays.values())

class BrightnessSlider(Gtk.Box):
    """Custom widget for brightness control"""
    
    def __init__(self, display: Display, manager: DDCDisplayManager):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.display = display
        self.manager = manager
        self._setup_ui()
    
    def _setup_ui(self):
        """Setup the slider UI"""
        # Display name and current value
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        
        name_label = Gtk.Label(label=self.display.name)
        name_label.set_xalign(0)
        name_label.set_hexpand(True)
        name_label.add_css_class("heading")
        
        value_label = Gtk.Label(label=f"{self.display.current_brightness}%")
        value_label.set_xalign(1)
        
        header_box.append(name_label)
        header_box.append(value_label)
        
        # Brightness slider
        self.slider = Gtk.Scale.new_with_range(
            Gtk.Orientation.HORIZONTAL, 0, 100, 1
        )
        self.slider.set_value(self.display.current_brightness)
        self.slider.set_hexpand(True)
        self.slider.set_digits(0)
        
        # Connect slider change
        self.slider.connect("value-changed", self._on_slider_changed)
        
        # Add to main box
        self.append(header_box)
        self.append(self.slider)
        
        # Add some padding
        self.set_margin_start(12)
        self.set_margin_end(12)
        self.set_margin_top(8)
        self.set_margin_bottom(8)
    
    def _on_slider_changed(self, slider):
        """Handle slider value change"""
        value = int(slider.get_value())
        
        # Update display brightness
        if self.display.set_brightness(value):
            # Update value label
            value_label = self.get_first_child().get_last_child()
            value_label.set_label(f"{value}%")
            
            # Save settings
            self.manager.save_settings()
        else:
            # Revert slider if setting failed
            slider.set_value(self.display.current_brightness)
    
    def update_value(self):
        """Update slider value from display"""
        self.slider.set_value(self.display.current_brightness)

class MainWindow(Gtk.ApplicationWindow):
    """Main application window"""
    
    def __init__(self, app, manager: DDCDisplayManager):
        super().__init__(application=app, title="DDC Display Brightness")
        self.manager = manager
        self._setup_ui()
        self._setup_shortcuts()
    
    def _setup_ui(self):
        """Setup the main window UI"""
        self.set_default_size(400, 300)
        self.set_resizable(True)
        
        # Set window icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), 'logo.png')
            if os.path.exists(icon_path):
                icon = Gio.File.new_for_path(icon_path)
                self.set_icon(icon)
        except Exception as e:
            logger.debug(f"Could not set window icon: {e}")
        
        # Main container
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        main_box.set_margin_start(16)
        main_box.set_margin_end(16)
        main_box.set_margin_top(16)
        main_box.set_margin_bottom(16)
        
        # Header
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        
        # Logo and title
        logo_title_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        
        # Logo
        try:
            logo_path = os.path.join(os.path.dirname(__file__), 'logo-32x32.png')
            if os.path.exists(logo_path):
                logo_image = Gtk.Image.new_from_file(logo_path)
                logo_title_box.append(logo_image)
        except Exception as e:
            logger.debug(f"Could not load logo: {e}")
        
        title_label = Gtk.Label(label="Display Brightness Control")
        title_label.add_css_class("title-1")
        title_label.set_xalign(0)
        title_label.set_hexpand(True)
        logo_title_box.append(title_label)
        
        refresh_button = Gtk.Button()
        refresh_button.set_icon_name("view-refresh-symbolic")
        refresh_button.set_tooltip_text("Refresh displays")
        refresh_button.connect("clicked", self._on_refresh_clicked)
        
        header_box.append(logo_title_box)
        header_box.append(refresh_button)
        
        # Displays container
        self.displays_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        
        # Status label
        self.status_label = Gtk.Label(label="")
        self.status_label.add_css_class("dim-label")
        self.status_label.set_xalign(0)
        
        # Add to main box
        main_box.append(header_box)
        main_box.append(self.displays_box)
        main_box.append(self.status_label)
        
        # Set as child
        self.set_child(main_box)
        
        # Initial display load
        self._load_displays()
    
    def _setup_shortcuts(self):
        """Setup keyboard shortcuts"""
        # F5 to refresh
        refresh_action = Gio.SimpleAction.new("refresh", None)
        refresh_action.connect("activate", self._on_refresh_clicked)
        self.add_action(refresh_action)
        
        # Ctrl+R to refresh - using proper GTK4 shortcut API
        try:
            refresh_shortcut = Gtk.Shortcut.new(
                Gtk.ShortcutTrigger.parse_string("<Control>r"),
                Gtk.ShortcutAction.parse_string("refresh")
            )
            self.add_shortcut(refresh_shortcut)
        except Exception as e:
            logger.warning(f"Could not set up Ctrl+R shortcut: {e}")
    
    def _load_displays(self):
        """Load and display available displays"""
        # Clear existing displays
        for child in self.displays_box:
            self.displays_box.remove(child)
        
        displays = self.manager.get_display_list()
        
        if not displays:
            # No displays found
            no_displays_label = Gtk.Label(label="No displays detected")
            no_displays_label.add_css_class("dim-label")
            no_displays_label.set_xalign(0.5)
            no_displays_label.set_margin_top(32)
            no_displays_label.set_margin_bottom(32)
            
            self.displays_box.append(no_displays_label)
            self.status_label.set_label("No DDC-capable displays found. Make sure ddcutil is properly configured.")
        else:
            # Add display sliders
            for display in displays:
                slider = BrightnessSlider(display, self.manager)
                self.displays_box.append(slider)
            
            self.status_label.set_label(f"Found {len(displays)} display(s). Adjust brightness using the sliders above.")
    
    def _on_refresh_clicked(self, button):
        """Handle refresh button click"""
        self.manager.refresh_all_displays()
        self._load_displays()

class DDCBrightnessApp(Gtk.Application):
    """Main application class"""
    
    def __init__(self):
        super().__init__(application_id="com.github.ddc-brightness-gui")
        self.manager = None
        self.window = None
        
        # Initialize notification system
        try:
            Notify.init("DDC Brightness GUI")
        except Exception as e:
            logger.warning(f"Could not initialize notifications: {e}")
    
    def do_startup(self):
        """Application startup"""
        Gtk.Application.do_startup(self)
        
        # Load CSS styling
        self._load_css()
        
        # Initialize display manager
        self.manager = DDCDisplayManager()
    
    def _load_css(self):
        """Load CSS styling for the application"""
        try:
            css_file = os.path.join(os.path.dirname(__file__), 'style.css')
            if os.path.exists(css_file):
                css_provider = Gtk.CssProvider()
                css_provider.load_from_file(Gio.File.new_for_path(css_file))
                Gtk.StyleContext.add_provider_for_display(
                    Gdk.Display.get_default(),
                    css_provider,
                    Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
                )
                logger.info("CSS styling loaded successfully")
        except Exception as e:
            logger.warning(f"Could not load CSS styling: {e}")
    
    def do_activate(self):
        """Application activation"""
        if not self.window:
            self.window = MainWindow(self, self.manager)
        
        self.window.present()
    
    def do_shutdown(self):
        """Application shutdown"""
        if self.manager:
            self.manager.save_settings()
        
        try:
            Notify.uninit()
        except Exception as e:
            logger.warning(f"Could not uninitialize notifications: {e}")
            
        Gtk.Application.do_shutdown(self)

def main():
    """Main entry point"""
    app = DDCBrightnessApp()
    return app.run(None)

if __name__ == "__main__":
    main()
