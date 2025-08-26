# DDC Display Brightness GUI

A modern GTK4 application for adjusting the brightness of external displays using ddcutil in GNOME.

## Features

- 🔍 **Automatic Display Detection**: Automatically detects external displays using ddcutil
- 💡 **Real-time Brightness Control**: Adjust brightness with intuitive sliders
- 💾 **Settings Persistence**: Remembers your brightness preferences
- 🎯 **System Tray Integration**: Quick access from the system tray
- 🎨 **Modern GTK4 Interface**: Clean, responsive design that fits GNOME
- ⚡ **Efficient**: Lightweight and fast operation

## Prerequisites

- Linux system with GNOME
- `ddcutil` installed and configured
- Python 3.8+
- GTK4 development libraries

## Installation

### 1. Install ddcutil

```bash
# Ubuntu/Debian
sudo apt install ddcutil

# Fedora
sudo dnf install ddcutil

# Arch Linux
sudo pacman -S ddcutil
```

### 2. Configure ddcutil

```bash
# Test if ddcutil can detect your displays
ddcutil detect

# If you get permission errors, add your user to the i2c group
sudo usermod -a -G i2c $USER
# Then log out and back in
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python ddc_brightness_gui.py
```

## Usage

1. **Launch the application** - it will automatically detect your external displays
2. **Adjust brightness** using the sliders for each display
3. **Save settings** - your preferences will be remembered
4. **System tray** - right-click the tray icon for quick access

## Troubleshooting

### ddcutil Permission Issues
If you get permission errors:
```bash
sudo usermod -a -G i2c $USER
# Log out and back in
```

### Display Not Detected
- Ensure your display supports DDC/CI
- Check if ddcutil can detect it: `ddcutil detect`
- Some displays may require specific ddcutil flags

### Brightness Not Changing
- Verify ddcutil works: `ddcutil getvcp 10`
- Check if your display supports brightness control
- Some displays may have brightness locked

## Development

This application is built with:
- **GTK4** for the modern interface
- **PyGObject** for GTK bindings
- **ddcutil** for display communication
- **Python** for the backend logic

## Logo

The application includes a custom logo designed specifically for display brightness control:
- **SVG source** (`logo.svg`) - Vector format for easy editing
- **Multiple PNG sizes** - Generated automatically for various use cases
- **Automatic generation** - Use `make logo` to regenerate all sizes
- **Professional appearance** - Clean, modern design that fits GNOME

## License

MIT License - feel free to modify and distribute!
