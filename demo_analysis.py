"""
Demo script to test car defect detection algorithms
Демо-скрипт для тестирования алгоритмов обнаружения дефектов автомобиля
"""

import cv2
import numpy as np
from pathlib import Path

class CarDefectAnalyzer:
    def __init__(self):
        self.results = {}
    
    def analyze_image(self, image_path):
        """Analyze car image for defects"""
        print(f"Анализ изображения: {image_path}")
        
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            print("Ошибка: не удалось загрузить изображение")
            return None
        
        print(f"Размер изображения: {image.shape}")
        
        # Perform analysis
        scratches = self._detect_scratches(image)
        cleanliness = self._analyze_cleanliness(image)
        damage = self._detect_damage(image)
        
        # Generate report
        report = self._generate_report(scratches, cleanliness, damage)
        
        return report
    
    def _detect_scratches(self, image):
        """Detect scratches using edge detection"""
        print("Поиск царапин...")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Edge detection
        edges = cv2.Canny(blurred, 50, 150)
        
        # Count edge pixels
        edge_pixels = np.sum(edges > 0)
        total_pixels = edges.shape[0] * edges.shape[1]
        edge_ratio = edge_pixels / total_pixels
        
        print(f"Соотношение краев: {edge_ratio:.4f}")
        
        # Threshold for scratch detection
        has_scratches = edge_ratio > 0.08
        
        return {
            'detected': has_scratches,
            'edge_ratio': edge_ratio,
            'confidence': min(100, edge_ratio * 1000)
        }
    
    def _analyze_cleanliness(self, image):
        """Analyze image cleanliness"""
        print("Анализ чистоты...")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate brightness
        brightness = np.mean(gray)
        
        # Calculate contrast (standard deviation)
        contrast = np.std(gray)
        
        # Calculate histogram to detect dirt patterns
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        hist_variance = np.var(hist)
        
        print(f"Яркость: {brightness:.2f}")
        print(f"Контраст: {contrast:.2f}")
        print(f"Вариация гистограммы: {hist_variance:.2f}")
        
        # Cleanliness score (0-100)
        brightness_score = (brightness / 255) * 40
        contrast_score = min(40, (contrast / 128) * 40)
        texture_score = min(20, (hist_variance / 10000) * 20)
        
        cleanliness_score = brightness_score + contrast_score + texture_score
        
        return {
            'score': cleanliness_score,
            'brightness': brightness,
            'contrast': contrast,
            'is_clean': cleanliness_score > 65
        }
    
    def _detect_damage(self, image):
        """Detect potential damage using contour analysis"""
        print("Поиск повреждений...")
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply morphological operations to enhance features
        kernel = np.ones((3, 3), np.uint8)
        processed = cv2.morphologyEx(gray, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(processed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Analyze contours
        significant_contours = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 50:  # Filter small contours
                # Calculate aspect ratio and solidity
                x, y, w, h = cv2.boundingRect(contour)
                aspect_ratio = float(w) / h
                hull = cv2.convexHull(contour)
                hull_area = cv2.contourArea(hull)
                solidity = float(area) / hull_area if hull_area > 0 else 0
                
                significant_contours.append({
                    'area': area,
                    'aspect_ratio': aspect_ratio,
                    'solidity': solidity
                })
        
        print(f"Найдено значимых контуров: {len(significant_contours)}")
        
        # Damage detection based on contour analysis
        damage_indicators = len([c for c in significant_contours if c['area'] > 200])
        has_damage = damage_indicators > 15
        
        return {
            'detected': has_damage,
            'contour_count': len(significant_contours),
            'damage_indicators': damage_indicators,
            'confidence': min(100, damage_indicators * 5)
        }
    
    def _generate_report(self, scratches, cleanliness, damage):
        """Generate comprehensive analysis report"""
        print("\n" + "="*50)
        print("ОТЧЕТ АНАЛИЗА АВТОМОБИЛЯ")
        print("="*50)
        
        # Overall status
        is_damaged = scratches['detected'] or damage['detected']
        overall_status = 'БИТЫЙ' if is_damaged else 'НЕ БИТЫЙ'
        
        # Cleanliness status
        cleanliness_status = 'ЧИСТЫЙ' if cleanliness['is_clean'] else 'ГРЯЗНЫЙ'
        
        print(f"ОБЩЕЕ СОСТОЯНИЕ: {overall_status}")
        print(f"ЧИСТОТА: {cleanliness_status} ({cleanliness['score']:.1f}%)")
        print()
        
        # Detailed analysis
        print("ДЕТАЛЬНЫЙ АНАЛИЗ:")
        print("-" * 30)
        
        # Scratches
        if scratches['detected']:
            print(f"[!] ЦАРАПИНЫ: Обнаружены (уверенность: {scratches['confidence']:.1f}%)")
        else:
            print("[+] ЦАРАПИНЫ: Не обнаружены")
        
        # Damage
        if damage['detected']:
            print(f"[!] ПОВРЕЖДЕНИЯ: Обнаружены (уверенность: {damage['confidence']:.1f}%)")
        else:
            print("[+] ПОВРЕЖДЕНИЯ: Не обнаружены")
        
        # Cleanliness details
        print(f"[i] ЯРКОСТЬ: {cleanliness['brightness']:.1f}/255")
        print(f"[i] КОНТРАСТ: {cleanliness['contrast']:.1f}")
        
        print("="*50)
        
        return {
            'overall_status': overall_status,
            'cleanliness_status': cleanliness_status,
            'cleanliness_score': cleanliness['score'],
            'scratches': scratches,
            'damage': damage,
            'cleanliness': cleanliness,
            'is_damaged': is_damaged
        }

def create_test_images():
    """Create test images for demonstration"""
    print("Создание тестовых изображений...")
    
    # Create photos directory
    Path("photos").mkdir(exist_ok=True)
    
    # Clean car image (bright, uniform)
    clean_car = np.ones((480, 640, 3), dtype=np.uint8) * 200
    clean_car[:, :, 0] = 180  # Slightly blue tint
    clean_car[:, :, 1] = 200  # Green
    clean_car[:, :, 2] = 220  # Red
    
    # Add some car-like features
    cv2.rectangle(clean_car, (100, 150), (540, 350), (160, 180, 200), -1)
    cv2.rectangle(clean_car, (150, 200), (490, 300), (140, 160, 180), -1)
    
    cv2.imwrite("photos/clean_car_demo.jpg", clean_car)
    
    # Dirty/damaged car image
    dirty_car = clean_car.copy()
    
    # Add dirt (dark spots)
    for _ in range(20):
        x, y = np.random.randint(50, 590), np.random.randint(50, 430)
        cv2.circle(dirty_car, (x, y), np.random.randint(5, 15), (80, 90, 100), -1)
    
    # Add scratches (lines)
    for _ in range(5):
        x1, y1 = np.random.randint(100, 540), np.random.randint(150, 350)
        x2, y2 = x1 + np.random.randint(-50, 50), y1 + np.random.randint(-20, 20)
        cv2.line(dirty_car, (x1, y1), (x2, y2), (60, 70, 80), 2)
    
    cv2.imwrite("photos/dirty_car_demo.jpg", dirty_car)
    
    print("Тестовые изображения созданы:")
    print("- photos/clean_car_demo.jpg")
    print("- photos/dirty_car_demo.jpg")

def main():
    """Main demo function"""
    print("CAR INSPECTOR - ДЕМО АНАЛИЗА")
    print("="*50)
    
    # Create test images
    create_test_images()
    
    # Initialize analyzer
    analyzer = CarDefectAnalyzer()
    
    # Test images
    test_images = [
        "photos/clean_car_demo.jpg",
        "photos/dirty_car_demo.jpg"
    ]
    
    for image_path in test_images:
        print(f"\n{'='*60}")
        print(f"ТЕСТИРОВАНИЕ: {image_path}")
        print('='*60)
        
        result = analyzer.analyze_image(image_path)
        
        if result:
            print(f"\nРезультат сохранен для {image_path}")
        else:
            print(f"Ошибка анализа {image_path}")
    
    print(f"\n{'='*60}")
    print("ДЕМО ЗАВЕРШЕНО")
    print("Запустите main.py для полного приложения")
    print('='*60)

if __name__ == "__main__":
    main()
