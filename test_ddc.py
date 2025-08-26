#!/usr/bin/env python3
"""
Simple test script to verify ddcutil functionality
"""

import subprocess
import sys

def test_ddcutil():
    """Test if ddcutil is working correctly"""
    print("🧪 Testing ddcutil functionality...")
    
    # Check if ddcutil is installed
    try:
        result = subprocess.run(['which', 'ddcutil'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ ddcutil is not installed or not in PATH")
            return False
        print(f"✅ ddcutil found at: {result.stdout.strip()}")
    except Exception as e:
        print(f"❌ Error checking ddcutil: {e}")
        return False
    
    # Test ddcutil version
    try:
        result = subprocess.run(['ddcutil', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ ddcutil version: {result.stdout.strip()}")
        else:
            print(f"⚠️  Could not get ddcutil version: {result.stderr}")
    except Exception as e:
        print(f"⚠️  Error getting ddcutil version: {e}")
    
    # Test display detection
    print("\n🔍 Testing display detection...")
    try:
        result = subprocess.run(['ddcutil', 'detect'], capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print("✅ ddcutil detect command successful")
            print("\n📺 Display information:")
            print(result.stdout)
        else:
            print(f"❌ ddcutil detect failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print("❌ ddcutil detect timed out")
        return False
    except Exception as e:
        print(f"❌ Error running ddcutil detect: {e}")
        return False
    
    # Test brightness reading (if displays found)
    print("\n💡 Testing brightness reading...")
    try:
        # Try to get brightness from first available display
        result = subprocess.run(['ddcutil', 'getvcp', '10'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✅ Brightness reading successful")
            print(f"   Output: {result.stdout.strip()}")
        else:
            print(f"⚠️  Brightness reading failed: {result.stderr}")
            print("   This might be normal if no displays are connected or DDC is not supported")
    except subprocess.TimeoutExpired:
        print("⚠️  Brightness reading timed out")
    except Exception as e:
        print(f"⚠️  Error reading brightness: {e}")
    
    print("\n🎯 ddcutil test completed!")
    return True

def main():
    """Main function"""
    print("=" * 50)
    print("DDC Brightness GUI - ddcutil Test")
    print("=" * 50)
    
    success = test_ddcutil()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ All tests passed! You can now run the GUI application.")
        print("   Run: python3 ddc_brightness_gui.py")
    else:
        print("❌ Some tests failed. Please check the issues above.")
        print("   Common solutions:")
        print("   1. Install ddcutil: sudo apt install ddcutil (Ubuntu/Debian)")
        print("   2. Add user to i2c group: sudo usermod -a -G i2c $USER")
        print("   3. Log out and log back in after adding to i2c group")
        print("   4. Ensure your display supports DDC/CI")
    print("=" * 50)
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())

