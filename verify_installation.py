#!/usr/bin/env python3
"""
Verification script for DDC Brightness GUI installation
"""

import subprocess
import sys
import os

def check_ddcutil():
    """Check if ddcutil is working"""
    print("🔍 Checking ddcutil...")
    
    try:
        result = subprocess.run(['ddcutil', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ ddcutil found: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ ddcutil failed: {result.stderr}")
            return False
    except FileNotFoundError:
        print("❌ ddcutil not found in PATH")
        return False

def check_i2c_access():
    """Check I2C device access"""
    print("\n🔍 Checking I2C device access...")
    
    # Check if i2c devices exist
    i2c_devices = [f for f in os.listdir('/dev') if f.startswith('i2c-')]
    if not i2c_devices:
        print("❌ No I2C devices found in /dev")
        return False
    
    print(f"✅ Found {len(i2c_devices)} I2C devices")
    
    # Check permissions on first device
    first_device = f"/dev/{i2c_devices[0]}"
    try:
        stat = os.stat(first_device)
        mode = stat.st_mode
        
        # Check if user has read/write access
        if os.access(first_device, os.R_OK | os.W_OK):
            print(f"✅ User has read/write access to {first_device}")
            return True
        else:
            print(f"❌ User lacks read/write access to {first_device}")
            return False
    except Exception as e:
        print(f"❌ Error checking {first_device}: {e}")
        return False

def check_python_deps():
    """Check Python dependencies"""
    print("\n🔍 Checking Python dependencies...")
    
    try:
        import gi
        gi.require_version('Gtk', '4.0')
        from gi.repository import Gtk, Gdk, Gio
        print("✅ GTK4 Python bindings available")
        return True
    except Exception as e:
        print(f"❌ GTK4 Python bindings error: {e}")
        return False

def check_display_detection():
    """Check if displays can be detected"""
    print("\n🔍 Checking display detection...")
    
    try:
        from ddc_brightness_gui import DDCDisplayManager
        dm = DDCDisplayManager()
        
        if dm.displays:
            print(f"✅ Display detection working - found {len(dm.displays)} display(s):")
            for display in dm.displays.values():
                print(f"  - {display.name} on bus {display.bus}")
            return True
        else:
            print("⚠️  No displays detected (this might be normal if no external displays are connected)")
            return True  # Not necessarily an error
    except Exception as e:
        print(f"❌ Display detection error: {e}")
        return False

def main():
    """Main verification function"""
    print("=" * 60)
    print("DDC Brightness GUI - Installation Verification")
    print("=" * 60)
    
    checks = [
        check_ddcutil,
        check_i2c_access,
        check_python_deps,
        check_display_detection
    ]
    
    passed = 0
    total = len(checks)
    
    for check in checks:
        if check():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"Verification Results: {passed}/{total} checks passed")
    
    if passed == total:
        print("🎉 All checks passed! Your DDC Brightness GUI is ready to use.")
        print("\nYou can now:")
        print("1. Run: python3 ddc_brightness_gui.py")
        print("2. Or launch from your applications menu")
    else:
        print("⚠️  Some checks failed. Please review the issues above.")
        print("See README.md for troubleshooting information.")
    
    print("=" * 60)
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())
