"""
Generate app icon and splash screen for Car Inspector
Генерация иконки и заставки для приложения Car Inspector
"""

import cv2
import numpy as np
from pathlib import Path

def create_app_icon():
    """Create app icon with car and inspection theme"""
    # Create icon background (512x512 for high resolution)
    icon_size = 512
    icon = np.ones((icon_size, icon_size, 3), dtype=np.uint8) * 255
    
    # Green gradient background (InDriver style)
    for y in range(icon_size):
        gradient = int(76 + (175 - 76) * (y / icon_size))  # Green gradient
        icon[y, :, 1] = gradient
        icon[y, :, 0] = int(gradient * 0.6)  # Less blue
        icon[y, :, 2] = int(gradient * 0.8)  # Less red
    
    # Draw car silhouette
    car_color = (255, 255, 255)  # White car
    
    # Car body
    cv2.ellipse(icon, (256, 300), (150, 80), 0, 0, 180, car_color, -1)
    cv2.rectangle(icon, (106, 220), (406, 300), car_color, -1)
    
    # Car windows
    window_color = (100, 120, 140)
    cv2.rectangle(icon, (130, 240), (200, 290), window_color, -1)
    cv2.rectangle(icon, (220, 240), (290, 290), window_color, -1)
    cv2.rectangle(icon, (310, 240), (380, 290), window_color, -1)
    
    # Wheels
    wheel_color = (50, 50, 50)
    cv2.circle(icon, (170, 350), 35, wheel_color, -1)
    cv2.circle(icon, (340, 350), 35, wheel_color, -1)
    
    # Inspection magnifying glass
    glass_center = (380, 180)
    cv2.circle(icon, glass_center, 40, (255, 255, 255), 3)
    cv2.circle(icon, glass_center, 35, (255, 255, 255), -1)
    
    # Magnifying glass handle
    cv2.line(icon, (415, 215), (450, 250), (100, 100, 100), 8)
    
    # Checkmark inside magnifying glass
    check_points = np.array([[365, 180], [375, 190], [395, 170]], np.int32)
    cv2.polylines(icon, [check_points], False, (76, 175, 80), 4)
    
    # App title
    cv2.putText(icon, "CAR", (180, 450), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
    cv2.putText(icon, "INSPECTOR", (120, 490), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 2)
    
    return icon

def create_splash_screen():
    """Create splash screen for app startup"""
    # Create splash screen (720x1280 for mobile)
    splash = np.ones((1280, 720, 3), dtype=np.uint8) * 255
    
    # Green gradient background
    for y in range(1280):
        gradient = int(76 + (175 - 76) * (y / 1280))
        splash[y, :, 1] = gradient
        splash[y, :, 0] = int(gradient * 0.6)
        splash[y, :, 2] = int(gradient * 0.8)
    
    # Large car icon in center
    car_y = 500
    car_color = (255, 255, 255)
    
    # Car body
    cv2.ellipse(splash, (360, car_y), (200, 100), 0, 0, 180, car_color, -1)
    cv2.rectangle(splash, (160, car_y - 80), (560, car_y), car_color, -1)
    
    # Car details
    window_color = (100, 120, 140)
    cv2.rectangle(splash, (180, car_y - 60), (280, car_y - 10), window_color, -1)
    cv2.rectangle(splash, (300, car_y - 60), (420, car_y - 10), window_color, -1)
    cv2.rectangle(splash, (440, car_y - 60), (540, car_y - 10), window_color, -1)
    
    # Wheels
    wheel_color = (50, 50, 50)
    cv2.circle(splash, (230, car_y + 60), 45, wheel_color, -1)
    cv2.circle(splash, (490, car_y + 60), 45, wheel_color, -1)
    
    # App title
    cv2.putText(splash, "CAR INSPECTOR", (120, 300), cv2.FONT_HERSHEY_SIMPLEX, 3, (255, 255, 255), 4)
    cv2.putText(splash, "AI-Powered Vehicle Inspection", (150, 350), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
    cv2.putText(splash, "Инспекция автомобилей с ИИ", (160, 800), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 2)
    
    # Loading indicator
    cv2.putText(splash, "Loading...", (300, 1100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    
    return splash

def generate_all_icons():
    """Generate all required icon sizes and splash screen"""
    # Create directories
    Path("assets").mkdir(exist_ok=True)
    Path("assets/icons").mkdir(exist_ok=True)
    
    # Generate main icon
    print("Generating app icon...")
    icon = create_app_icon()
    
    # Save different icon sizes
    icon_sizes = [
        (512, "icon-512.png"),
        (256, "icon-256.png"),
        (128, "icon-128.png"),
        (64, "icon-64.png"),
        (48, "icon-48.png"),
        (32, "icon-32.png")
    ]
    
    for size, filename in icon_sizes:
        resized_icon = cv2.resize(icon, (size, size))
        cv2.imwrite(f"assets/icons/{filename}", resized_icon)
        print(f"Created {filename}")
    
    # Generate splash screen
    print("Generating splash screen...")
    splash = create_splash_screen()
    cv2.imwrite("assets/splash.png", splash)
    print("Created splash.png")
    
    # Create favicon for web version
    favicon = cv2.resize(icon, (32, 32))
    cv2.imwrite("assets/favicon.png", favicon)
    print("Created favicon.png")
    
    print("\nAll icons and splash screen generated successfully!")
    print("Files created in 'assets/' directory")

if __name__ == "__main__":
    generate_all_icons()
