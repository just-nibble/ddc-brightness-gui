# Quick Start Guide

## 🚀 Get Running in 5 Minutes

### 1. Install ddcutil
```bash
# Ubuntu/Debian
sudo apt install ddcutil

# Fedora
sudo dnf install ddcutil

# Arch Linux
sudo pacman -S ddcutil
```

### 2. Set up permissions
```bash
sudo usermod -a -G i2c $USER
# Log out and log back in
```

### 3. Test ddcutil
```bash
ddcutil detect
```

### 4. Install Python dependencies
```bash
pip3 install -r requirements.txt
```

### 5. Run the application
```bash
python3 ddc_brightness_gui.py
```

## 🎯 What You'll See

- **Main Window**: Clean interface with brightness sliders for each display
- **Auto-detection**: Automatically finds your external displays
- **Real-time Control**: Adjust brightness with immediate effect
- **Settings Saved**: Your preferences are remembered

## 🔧 Troubleshooting

### "No displays detected"
- Ensure ddcutil is working: `ddcutil detect`
- Check if your display supports DDC/CI
- Verify USB/HDMI connection

### Permission errors
- Make sure you're in the i2c group: `groups $USER`
- Log out and back in after adding to i2c group

### Application won't start
- Check Python dependencies: `python3 -c "import gi; gi.require_version('Gtk', '4.0')"`
- Install GTK4: `sudo apt install python3-gi gir1.2-gtk-4.0`

## 📱 Features

- ✅ **Modern GTK4 Interface**
- ✅ **Automatic Display Detection**
- ✅ **Real-time Brightness Control**
- ✅ **Settings Persistence**
- ✅ **Error Handling**
- ✅ **Responsive Design**

## 🎨 Customization

The application includes a `style.css` file for custom styling. Edit it to match your desktop theme!

## 📖 Full Documentation

See `README.md` for complete documentation and advanced features.
