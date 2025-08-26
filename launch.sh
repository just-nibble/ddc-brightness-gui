#!/bin/bash

# DDC Brightness GUI Launcher Script

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Change to the script directory
cd "$SCRIPT_DIR"

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    echo "Please install Python 3 and try again."
    exit 1
fi

# Check if ddcutil is available
if ! command -v ddcutil &> /dev/null; then
    echo "⚠️  ddcutil is not installed or not in PATH"
    echo "The application may not work properly without ddcutil."
    echo "Consider installing it:"
    echo "  Ubuntu/Debian: sudo apt install ddcutil"
    echo "  Fedora: sudo dnf install ddcutil"
    echo "  Arch Linux: sudo pacman -S ddcutil"
    echo ""
    echo "Press Enter to continue anyway, or Ctrl+C to abort..."
    read
fi

# Check if required Python packages are available
echo "🔍 Checking Python dependencies..."
if ! python3 -c "import gi; gi.require_version('Gtk', '4.0'); from gi.repository import Gtk" 2>/dev/null; then
    echo "❌ Required GTK4 Python bindings not found."
    echo "Please install the required packages:"
    echo "  Ubuntu/Debian: sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0"
    echo "  Fedora: sudo dnf install python3-gobject gtk4"
    echo "  Arch Linux: sudo pacman -S python-gobject gtk4"
    exit 1
fi

echo "✅ Dependencies check passed"

# Launch the application
echo "🚀 Starting DDC Brightness GUI..."
python3 ddc_brightness_gui.py

# Check exit code
if [ $? -eq 0 ]; then
    echo "✅ Application exited successfully"
else
    echo "❌ Application exited with error code $?"
    echo "Check the output above for error messages."
fi
