#!/usr/bin/env python3
"""
Generate PNG logos from SVG in various sizes
"""

import os
import subprocess
import sys

def check_dependencies():
    """Check if required tools are available"""
    tools = {
        'inkscape': 'Inkscape (recommended)',
        'rsvg-convert': 'rsvg-convert (librsvg2-bin)',
        'convert': 'ImageMagick'
    }
    
    available_tools = {}
    for tool, description in tools.items():
        try:
            result = subprocess.run([tool, '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                available_tools[tool] = description
        except FileNotFoundError:
            pass
    
    return available_tools

def generate_png_with_inkscape(svg_file, output_file, size):
    """Generate PNG using Inkscape"""
    cmd = [
        'inkscape', 
        svg_file, 
        '--export-filename=' + output_file,
        f'--export-width={size}',
        f'--export-height={size}'
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0

def generate_png_with_rsvg(svg_file, output_file, size):
    """Generate PNG using rsvg-convert"""
    cmd = [
        'rsvg-convert',
        svg_file,
        '-o', output_file,
        '-w', str(size),
        '-h', str(size)
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0

def generate_png_with_imagemagick(svg_file, output_file, size):
    """Generate PNG using ImageMagick"""
    cmd = [
        'convert',
        svg_file,
        '-resize', f'{size}x{size}',
        output_file
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode == 0

def main():
    """Main function"""
    print("🎨 Generating PNG logos from SVG...")
    
    svg_file = 'logo.svg'
    if not os.path.exists(svg_file):
        print(f"❌ SVG file '{svg_file}' not found!")
        return 1
    
    # Check available tools
    available_tools = check_dependencies()
    if not available_tools:
        print("❌ No suitable tools found for SVG to PNG conversion!")
        print("\nPlease install one of:")
        print("  - Inkscape: sudo apt install inkscape (Ubuntu/Debian)")
        print("  - librsvg2-bin: sudo apt install librsvg2-bin (Ubuntu/Debian)")
        print("  - ImageMagick: sudo apt install imagemagick (Ubuntu/Debian)")
        return 1
    
    print(f"✅ Found tools: {', '.join(available_tools.values())}")
    
    # Sizes needed for different use cases
    sizes = {
        16: 'logo-16x16.png',    # System tray, small icons
        32: 'logo-32x32.png',    # Taskbar, small icons
        48: 'logo-48x48.png',    # Desktop icons
        64: 'logo-64x64.png',    # Medium icons
        128: 'logo-128x128.png', # Large icons
        256: 'logo-256x256.png'  # High DPI, app store
    }
    
    # Choose the best available tool
    if 'inkscape' in available_tools:
        tool_name = 'Inkscape'
        generate_func = generate_png_with_inkscape
    elif 'rsvg-convert' in available_tools:
        tool_name = 'rsvg-convert'
        generate_func = generate_png_with_rsvg
    else:
        tool_name = 'ImageMagick'
        generate_func = generate_png_with_imagemagick
    
    print(f"Using {tool_name} for conversion...")
    
    # Generate PNGs
    success_count = 0
    for size, filename in sizes.items():
        print(f"Generating {filename} ({size}x{size})...")
        if generate_func(svg_file, filename, size):
            print(f"✅ Generated {filename}")
            success_count += 1
        else:
            print(f"❌ Failed to generate {filename}")
    
    print(f"\n🎉 Generated {success_count}/{len(sizes)} logo files!")
    
    # Create a default logo.png (48x48 is a good default)
    if os.path.exists('logo-48x48.png'):
        try:
            os.symlink('logo-48x48.png', 'logo.png')
            print("✅ Created logo.png symlink")
        except FileExistsError:
            print("ℹ️  logo.png already exists")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
