#!/usr/bin/env python3
"""
Car Inspector App Launcher
Optimized launcher with performance improvements for mobile devices
"""

import os
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if all required dependencies are installed"""
    required_packages = ['kivymd', 'kivy', 'cv2', 'numpy', 'PIL']
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'PIL':
                import PIL
            else:
                __import__(package)
            logger.info(f"✓ {package} - OK")
        except ImportError:
            missing_packages.append(package)
            logger.error(f"✗ {package} - MISSING")
    
    if missing_packages:
        logger.error(f"Missing packages: {missing_packages}")
        logger.error("Run: pip install kivymd kivy[base] opencv-python numpy pillow")
        return False
    
    return True

def setup_environment():
    """Setup environment variables for optimal performance"""
    # Kivy configuration for mobile optimization
    os.environ['KIVY_WINDOW'] = 'sdl2'
    os.environ['KIVY_GL_BACKEND'] = 'gl'
    
    # OpenCV optimization
    os.environ['OPENCV_VIDEOIO_PRIORITY_MSMF'] = '0'
    
    # Create necessary directories
    Path("photos").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)
    
    logger.info("Environment configured for mobile optimization")

def main():
    """Main launcher function"""
    print("🚗 Car Inspector App")
    print("=" * 40)
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Dependencies check failed!")
        print("Please install required packages first.")
        return 1
    
    # Setup environment
    setup_environment()
    
    # Import and run the main app
    try:
        from main import CarInspectorApp
        logger.info("Starting Car Inspector App...")
        app = CarInspectorApp()
        app.run()
        return 0
    except Exception as e:
        logger.error(f"Failed to start app: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
