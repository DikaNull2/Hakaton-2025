"""
Mobile-Optimized Computer Vision Module
Оптимизированный модуль компьютерного зрения для мобильных устройств
"""

import cv2
import numpy as np
import threading
from concurrent.futures import ThreadPoolExecutor
import time

class MobileCarAnalyzer:
    """Optimized car analyzer for mobile devices"""
    
    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=2)
        self.analysis_cache = {}
        
    def analyze_image_mobile(self, image_path, callback=None):
        """Mobile-optimized image analysis with threading"""
        def _analyze():
            try:
                # Load and resize image for faster processing
                image = cv2.imread(image_path)
                if image is None:
                    return None
                
                # Resize for mobile processing (max 800px width)
                height, width = image.shape[:2]
                if width > 800:
                    scale = 800 / width
                    new_width = 800
                    new_height = int(height * scale)
                    image = cv2.resize(image, (new_width, new_height))
                
                # Parallel analysis
                with ThreadPoolExecutor(max_workers=3) as executor:
                    scratch_future = executor.submit(self._detect_scratches_fast, image)
                    clean_future = executor.submit(self._analyze_cleanliness_fast, image)
                    damage_future = executor.submit(self._detect_damage_fast, image)
                    
                    # Get results
                    scratches = scratch_future.result()
                    cleanliness = clean_future.result()
                    damage = damage_future.result()
                
                # Generate report
                report = self._generate_mobile_report(scratches, cleanliness, damage)
                
                if callback:
                    callback(report)
                
                return report
                
            except Exception as e:
                error_report = {'error': str(e), 'status': 'failed'}
                if callback:
                    callback(error_report)
                return error_report
        
        # Run analysis in background thread
        return self.executor.submit(_analyze)
    
    def _detect_scratches_fast(self, image):
        """Fast scratch detection optimized for mobile"""
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Fast blur
        blurred = cv2.medianBlur(gray, 3)
        
        # Edge detection with optimized parameters
        edges = cv2.Canny(blurred, 30, 100)
        
        # Quick edge analysis
        edge_pixels = np.count_nonzero(edges)
        total_pixels = edges.size
        edge_ratio = edge_pixels / total_pixels
        
        return {
            'detected': edge_ratio > 0.06,
            'confidence': min(100, edge_ratio * 1200),
            'severity': 'high' if edge_ratio > 0.12 else 'medium' if edge_ratio > 0.08 else 'low'
        }
    
    def _analyze_cleanliness_fast(self, image):
        """Fast cleanliness analysis"""
        # Convert to LAB color space for better brightness analysis
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l_channel = lab[:, :, 0]
        
        # Quick statistics
        brightness = np.mean(l_channel)
        contrast = np.std(l_channel)
        
        # Dirt detection using texture analysis
        texture_score = cv2.Laplacian(l_channel, cv2.CV_64F).var()
        
        # Calculate cleanliness score
        brightness_score = (brightness / 255) * 50
        contrast_score = min(30, (contrast / 100) * 30)
        texture_penalty = min(20, texture_score / 1000)
        
        cleanliness_score = brightness_score + contrast_score - texture_penalty
        cleanliness_score = max(0, min(100, cleanliness_score))
        
        return {
            'score': cleanliness_score,
            'is_clean': cleanliness_score > 60,
            'brightness': brightness,
            'dirt_level': 'low' if cleanliness_score > 75 else 'medium' if cleanliness_score > 50 else 'high'
        }
    
    def _detect_damage_fast(self, image):
        """Fast damage detection using simplified contour analysis"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Morphological operations for damage detection
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        processed = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, kernel)
        
        # Threshold for damage areas
        _, thresh = cv2.threshold(processed, 30, 255, cv2.THRESH_BINARY)
        
        # Count damage pixels
        damage_pixels = np.count_nonzero(thresh)
        total_pixels = thresh.size
        damage_ratio = damage_pixels / total_pixels
        
        return {
            'detected': damage_ratio > 0.02,
            'confidence': min(100, damage_ratio * 2000),
            'damage_area_percent': damage_ratio * 100
        }
    
    def _generate_mobile_report(self, scratches, cleanliness, damage):
        """Generate mobile-optimized report"""
        # Overall assessment
        is_damaged = scratches['detected'] or damage['detected']
        overall_status = 'БИТЫЙ' if is_damaged else 'НЕ БИТЫЙ'
        cleanliness_status = 'ЧИСТЫЙ' if cleanliness['is_clean'] else 'ГРЯЗНЫЙ'
        
        # Risk assessment
        risk_factors = []
        if scratches['detected']:
            risk_factors.append(f"Царапины ({scratches['severity']})")
        if damage['detected']:
            risk_factors.append(f"Повреждения ({damage['confidence']:.0f}%)")
        if not cleanliness['is_clean']:
            risk_factors.append(f"Загрязнение ({cleanliness['dirt_level']})")
        
        return {
            'overall_status': overall_status,
            'cleanliness_status': cleanliness_status,
            'cleanliness_score': cleanliness['score'],
            'risk_factors': risk_factors,
            'is_damaged': is_damaged,
            'confidence_score': (scratches['confidence'] + damage['confidence']) / 2,
            'recommendations': self._get_recommendations(scratches, cleanliness, damage),
            'analysis_time': time.time()
        }
    
    def _get_recommendations(self, scratches, cleanliness, damage):
        """Generate recommendations based on analysis"""
        recommendations = []
        
        if scratches['detected']:
            if scratches['severity'] == 'high':
                recommendations.append("Требуется профессиональная полировка")
            else:
                recommendations.append("Рекомендуется косметический ремонт")
        
        if damage['detected']:
            recommendations.append("Необходима оценка кузовных работ")
        
        if not cleanliness['is_clean']:
            if cleanliness['dirt_level'] == 'high':
                recommendations.append("Требуется глубокая мойка")
            else:
                recommendations.append("Рекомендуется обычная мойка")
        
        if not recommendations:
            recommendations.append("Автомобиль в хорошем состоянии")
        
        return recommendations

# Performance testing function
def test_mobile_performance():
    """Test mobile analyzer performance"""
    analyzer = MobileCarAnalyzer()
    
    # Create test image
    test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    cv2.imwrite("test_performance.jpg", test_image)
    
    # Time the analysis
    start_time = time.time()
    future = analyzer.analyze_image_mobile("test_performance.jpg")
    result = future.result()
    end_time = time.time()
    
    print(f"Mobile analysis completed in {end_time - start_time:.2f} seconds")
    print(f"Result: {result['overall_status']} - {result['cleanliness_status']}")
    
    # Cleanup
    import os
    os.remove("test_performance.jpg")

if __name__ == "__main__":
    test_mobile_performance()
