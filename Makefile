# DDC Brightness GUI Makefile

.PHONY: help install test clean run build desktop-install logo

# Default target
help:
	@echo "DDC Brightness GUI - Available targets:"
	@echo ""
	@echo "  install      - Install the application and dependencies"
	@echo "  test         - Test ddcutil functionality"
	@echo "  run          - Run the application"
	@echo "  build        - Build/check the application"
	@echo "  logo         - Generate PNG logos from SVG"
	@echo "  clean        - Clean up temporary files"
	@echo "  desktop-install - Install desktop entry"
	@echo "  help         - Show this help message"

# Install dependencies and application
install:
	@echo "Installing DDC Brightness GUI..."
	@chmod +x install.sh
	@./install.sh

# Test ddcutil functionality
test:
	@echo "Testing ddcutil functionality..."
	@python3 test_ddc.py

# Run the application
run:
	@echo "Starting DDC Brightness GUI..."
	@python3 ddc_brightness_gui.py

# Build/check the application
build:
	@echo "Checking application..."
	@python3 -m py_compile ddc_brightness_gui.py
	@python3 -m py_compile test_ddc.py
	@echo "✅ Application syntax check passed"

# Generate logos
logo:
	@echo "Generating logos..."
	@python3 generate_logo.py

# Clean up temporary files
clean:
	@echo "Cleaning up..."
	@find . -type f -name "*.pyc" -delete
	@find . -type f -name "*.pyo" -delete
	@find . -type d -name "__pycache__" -delete
	@find . -type f -name "*.log" -delete
	@find . -type f -name "logo-*.png" -delete
	@find . -type l -name "logo.png" -delete
	@echo "✅ Cleanup complete"

# Install desktop entry
desktop-install:
	@echo "Installing desktop entry..."
	@mkdir -p ~/.local/share/applications
	@cp ddc-brightness-gui.desktop ~/.local/share/applications/
	@chmod +x ~/.local/share/applications/ddc-brightness-gui.desktop
	@echo "✅ Desktop entry installed"

# Uninstall
uninstall:
	@echo "Uninstalling DDC Brightness GUI..."
	@rm -f ~/.local/share/applications/ddc-brightness-gui.desktop
	@rm -rf ~/.config/ddc-brightness-gui
	@echo "✅ Uninstallation complete"

# Check if ddcutil is available
check-ddcutil:
	@echo "Checking ddcutil availability..."
	@which ddcutil || (echo "❌ ddcutil not found. Please install it first." && exit 1)
	@echo "✅ ddcutil found at: $(shell which ddcutil)"

# Quick setup for development
dev-setup:
	@echo "Setting up development environment..."
	@echo "✅ GTK4 Python bindings already available (system packages)"
	@chmod +x *.py
	@chmod +x *.sh
	@echo "✅ Development setup complete"
