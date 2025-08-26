#!/bin/bash

# DDC Brightness GUI Installation Script

set -e

echo "🚀 Installing DDC Brightness GUI..."

# Check if running as root
if [[ $EUID -eq 0 ]]; then
   echo "❌ This script should not be run as root. Please run as a regular user."
   exit 1
fi

# Check if ddcutil is installed
if ! command -v ddcutil &> /dev/null; then
    echo "❌ ddcutil is not installed. Please install it first:"
    echo ""
    echo "Ubuntu/Debian: sudo apt install ddcutil"
    echo "Fedora: sudo dnf install ddcutil"
    echo "Arch Linux: sudo pacman -S ddcutil"
    echo ""
    echo "After installing ddcutil, run this script again."
    exit 1
fi

echo "✅ ddcutil found"

# Check I2C access
echo "🔍 Checking I2C device access..."

# Check if user has direct access through ACLs
if ls -la /dev/i2c-* 2>/dev/null | grep -q "user:$USER:rw"; then
    echo "✅ User has direct I2C access through ACLs - no group changes needed!"
elif groups $USER | grep -q i2c; then
    echo "✅ User is already in i2c group"
else
    echo "⚠️  User $USER needs I2C access."
    
    # Check if i2c group exists, create it if it doesn't
    if ! getent group i2c > /dev/null 2>&1; then
        echo "Creating i2c group (requires sudo)..."
        sudo groupadd i2c
        echo "✅ i2c group created"
    fi
    
    echo "Adding user to i2c group (requires sudo)..."
    sudo usermod -a -G i2c $USER
    echo "✅ User added to i2c group"
    echo "⚠️  You will need to log out and log back in for this to take effect."
fi

# Check if Python dependencies are available
echo "🔍 Checking Python dependencies..."

# Check PyGObject
if ! python3 -c "import gi; gi.require_version('Gtk', '4.0'); from gi.repository import Gtk" 2>/dev/null; then
    echo "❌ PyGObject/GTK4 not found. Installing..."
    
    # Try to install system packages first
    if command -v apt &> /dev/null; then
        sudo apt update
        sudo apt install -y python3-gi python3-gi-cairo gir1.2-gtk-4.0
    elif command -v dnf &> /dev/null; then
        sudo dnf install -y python3-gobject gtk4
    elif command -v pacman &> /dev/null; then
        sudo pacman -S --needed python-gobject gtk4
    else
        echo "❌ Could not automatically install GTK4. Please install manually:"
        echo "   - python3-gi or python3-gobject"
        echo "   - gtk4"
        exit 1
    fi
fi

echo "✅ Python dependencies available"

# Check if Python dependencies are available
echo "📦 Checking Python dependencies..."
if python3 -c "import gi; gi.require_version('Gtk', '4.0'); from gi.repository import Gtk" 2>/dev/null; then
    echo "✅ GTK4 Python bindings already available"
else
    echo "❌ GTK4 Python bindings not found. Please install:"
    echo "  Ubuntu/Debian: sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0"
    echo "  Fedora: sudo dnf install python3-gobject gtk4"
    echo "  Arch Linux: sudo pacman -S python-gobject gtk4"
    exit 1
fi

# Generate logos
echo "🎨 Generating logos..."
python3 generate_logo.py

# Make the main script executable
chmod +x ddc_brightness_gui.py

# Install desktop file
echo "🖥️  Installing desktop entry..."
DESKTOP_DIR="$HOME/.local/share/applications"
mkdir -p "$DESKTOP_DIR"

# Update the desktop file with the correct paths
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
sed -e "s|Exec=python3 .*|Exec=python3 $SCRIPT_DIR/ddc_brightness_gui.py|" \
    -e "s|Icon=.*|Icon=$SCRIPT_DIR/logo.png|" \
    ddc-brightness-gui.desktop > "$DESKTOP_DIR/ddc-brightness-gui.desktop"

# Make desktop file executable
chmod +x "$DESKTOP_DIR/ddc-brightness-gui.desktop"

echo "✅ Desktop entry installed"

# Test ddcutil
echo "🧪 Testing ddcutil..."
if ddcutil detect &> /dev/null; then
    echo "✅ ddcutil is working correctly"
else
    echo "⚠️  ddcutil detect failed. This might be due to:"
    echo "   - No DDC-capable displays connected"
    echo "   - Permission issues (try logging out and back in)"
    echo "   - Hardware not supporting DDC/CI"
fi

echo ""
echo "🎉 Installation complete!"
echo ""
echo "You can now:"
echo "1. Launch 'DDC Display Brightness' from your applications menu"
echo "2. Or run: python3 ddc_brightness_gui.py"
echo ""
echo "If you have permission issues, please log out and log back in."
echo ""
echo "For troubleshooting, see the README.md file."

