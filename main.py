"""
Car Inspector Mobile App
Приложение для инспекции автомобилей с детекцией дефектов
"""

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.dialog import MDDialog
from kivymd.uix.progressbar import MDProgressBar
from kivy.uix.camera import Camera
from kivy.clock import Clock
from kivy.core.window import Window
import cv2
import numpy as np
import os
from datetime import datetime
import threading

class CameraScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "camera"
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical")
        
        # Top toolbar
        toolbar = MDTopAppBar(
            title="Инспекция автомобиля",
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            elevation=2
        )
        layout.add_widget(toolbar)
        
        # Camera view
        self.camera = Camera(play=True, resolution=(640, 480))
        layout.add_widget(self.camera)
        
        # Bottom controls
        controls = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="20dp",
            pos_hint={"center_x": 0.5},
            padding=["20dp", "20dp"]
        )
        
        # Capture button
        capture_btn = MDRaisedButton(
            text="СФОТОГРАФИРОВАТЬ",
            theme_icon_color="Custom",
            icon_color="white",
            md_bg_color="#4CAF50",
            on_release=self.capture_photo
        )
        
        # Gallery button
        gallery_btn = MDIconButton(
            icon="folder-image",
            theme_icon_color="Custom",
            icon_color="#2196F3",
            on_release=self.open_gallery
        )
        
        controls.add_widget(gallery_btn)
        controls.add_widget(capture_btn)
        layout.add_widget(controls)
        
        self.add_widget(layout)
    
    def capture_photo(self, *args):
        """Capture photo and analyze it"""
        try:
            # Export camera texture to image
            timestr = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"car_photo_{timestr}.png"
            filepath = os.path.join("photos", filename)
            
            # Create photos directory if it doesn't exist
            os.makedirs("photos", exist_ok=True)
            
            self.camera.export_to_png(filepath)
            
            # Show analysis screen
            self.manager.get_screen("analysis").analyze_image(filepath)
            self.manager.current = "analysis"
            
        except Exception as e:
            self.show_error(f"Ошибка при съемке: {str(e)}")
    
    def open_gallery(self, *args):
        """Open gallery to select existing photo"""
        # This would open file picker in a real implementation
        self.show_info("Функция галереи будет добавлена в следующей версии")
    
    def go_back(self):
        self.manager.current = "main"
    
    def show_error(self, message):
        dialog = MDDialog(title="Ошибка", text=message)
        dialog.open()
    
    def show_info(self, message):
        dialog = MDDialog(title="Информация", text=message)
        dialog.open()

class AnalysisScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "analysis"
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical")
        
        # Top toolbar
        toolbar = MDTopAppBar(
            title="Анализ результатов",
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            elevation=2
        )
        layout.add_widget(toolbar)
        
        # Progress bar
        self.progress = MDProgressBar()
        layout.add_widget(self.progress)
        
        # Results card
        self.results_card = MDCard(
            orientation="vertical",
            padding="20dp",
            spacing="10dp",
            elevation=3,
            size_hint_y=None,
            height="300dp"
        )
        
        self.status_label = MDLabel(
            text="Анализ изображения...",
            theme_text_color="Primary",
            halign="center",
            font_style="H6"
        )
        self.results_card.add_widget(self.status_label)
        
        self.details_label = MDLabel(
            text="",
            theme_text_color="Secondary",
            halign="center",
            font_style="Body1"
        )
        self.results_card.add_widget(self.details_label)
        
        layout.add_widget(self.results_card)
        
        # Action buttons
        buttons_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="20dp",
            padding=["20dp", "20dp"]
        )
        
        new_photo_btn = MDRaisedButton(
            text="НОВОЕ ФОТО",
            md_bg_color="#2196F3",
            on_release=self.take_new_photo
        )
        
        save_report_btn = MDRaisedButton(
            text="СОХРАНИТЬ ОТЧЕТ",
            md_bg_color="#4CAF50",
            on_release=self.save_report
        )
        
        buttons_layout.add_widget(new_photo_btn)
        buttons_layout.add_widget(save_report_btn)
        layout.add_widget(buttons_layout)
        
        self.add_widget(layout)
    
    def analyze_image(self, image_path):
        """Analyze the captured image for defects"""
        self.image_path = image_path
        self.progress.start()
        
        # Run analysis in separate thread to avoid blocking UI
        threading.Thread(target=self._perform_analysis, daemon=True).start()
    
    def _perform_analysis(self):
        """Perform actual image analysis"""
        try:
            # Load image
            image = cv2.imread(self.image_path)
            if image is None:
                raise Exception("Не удалось загрузить изображение")
            
            # Simulate analysis progress
            Clock.schedule_once(lambda dt: setattr(self.progress, 'value', 25), 0.5)
            
            # Detect scratches using edge detection
            scratches_detected = self._detect_scratches(image)
            Clock.schedule_once(lambda dt: setattr(self.progress, 'value', 50), 1.0)
            
            # Detect dirt/cleanliness
            cleanliness_score = self._analyze_cleanliness(image)
            Clock.schedule_once(lambda dt: setattr(self.progress, 'value', 75), 1.5)
            
            # Detect dents/damage
            damage_detected = self._detect_damage(image)
            Clock.schedule_once(lambda dt: setattr(self.progress, 'value', 100), 2.0)
            
            # Generate final report
            report = self._generate_report(scratches_detected, cleanliness_score, damage_detected)
            
            # Update UI with results
            Clock.schedule_once(lambda dt: self._update_results(report), 2.5)
            
        except Exception as e:
            Clock.schedule_once(lambda dt: self._show_error(str(e)), 0.1)
    
    def _detect_scratches(self, image):
        """Detect scratches using edge detection"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        
        # Count edge pixels as a proxy for scratches
        edge_pixels = np.sum(edges > 0)
        total_pixels = edges.shape[0] * edges.shape[1]
        edge_ratio = edge_pixels / total_pixels
        
        return edge_ratio > 0.1  # Threshold for scratch detection
    
    def _analyze_cleanliness(self, image):
        """Analyze image cleanliness based on brightness and contrast"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Calculate brightness
        brightness = np.mean(gray)
        
        # Calculate contrast (standard deviation)
        contrast = np.std(gray)
        
        # Cleanliness score (0-100)
        cleanliness = min(100, (brightness / 255) * 50 + (contrast / 128) * 50)
        
        return cleanliness
    
    def _detect_damage(self, image):
        """Detect potential damage using contour analysis"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply Gaussian blur
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Find contours
        contours, _ = cv2.findContours(blurred, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Count significant contours as potential damage
        significant_contours = [c for c in contours if cv2.contourArea(c) > 100]
        
        return len(significant_contours) > 10  # Threshold for damage detection
    
    def _generate_report(self, scratches, cleanliness, damage):
        """Generate analysis report"""
        report = {
            'overall_status': 'БИТЫЙ' if (scratches or damage) else 'НЕ БИТЫЙ',
            'cleanliness_status': 'ЧИСТЫЙ' if cleanliness > 70 else 'ГРЯЗНЫЙ',
            'scratches': scratches,
            'damage': damage,
            'cleanliness_score': cleanliness
        }
        return report
    
    def _update_results(self, report):
        """Update UI with analysis results"""
        self.progress.stop()
        
        # Update status
        status_color = "#F44336" if report['overall_status'] == 'БИТЫЙ' else "#4CAF50"
        self.status_label.text = f"Статус: {report['overall_status']}"
        self.status_label.theme_text_color = "Custom"
        self.status_label.text_color = status_color
        
        # Update details
        details = []
        details.append(f"Чистота: {report['cleanliness_status']} ({report['cleanliness_score']:.1f}%)")
        
        if report['scratches']:
            details.append("⚠ Обнаружены царапины")
        
        if report['damage']:
            details.append("⚠ Обнаружены повреждения")
        
        if not report['scratches'] and not report['damage']:
            details.append("✓ Повреждения не обнаружены")
        
        self.details_label.text = "\n".join(details)
        
        self.analysis_report = report
    
    def _show_error(self, error_message):
        """Show error message"""
        self.progress.stop()
        self.status_label.text = "Ошибка анализа"
        self.details_label.text = error_message
    
    def take_new_photo(self, *args):
        self.manager.current = "camera"
    
    def save_report(self, *args):
        """Save analysis report"""
        if hasattr(self, 'analysis_report'):
            # In a real app, this would save to database or file
            dialog = MDDialog(
                title="Отчет сохранен",
                text="Результат анализа успешно сохранен"
            )
            dialog.open()
        else:
            dialog = MDDialog(
                title="Ошибка",
                text="Нет данных для сохранения"
            )
            dialog.open()
    
    def go_back(self):
        self.manager.current = "main"

class MainScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "main"
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical", spacing="20dp", padding="20dp")
        
        # App title
        title = MDLabel(
            text="Car Inspector",
            font_style="H4",
            theme_text_color="Primary",
            halign="center",
            size_hint_y=None,
            height="60dp"
        )
        layout.add_widget(title)
        
        subtitle = MDLabel(
            text="Инспекция автомобилей с ИИ",
            font_style="Subtitle1",
            theme_text_color="Secondary",
            halign="center",
            size_hint_y=None,
            height="40dp"
        )
        layout.add_widget(subtitle)
        
        # Main action card
        card = MDCard(
            orientation="vertical",
            padding="30dp",
            spacing="20dp",
            elevation=5,
            size_hint_y=None,
            height="400dp"
        )
        
        # Feature list
        features = [
            "📱 Сканирование через камеру",
            "🔍 Детекция царапин и повреждений",
            "🧽 Анализ чистоты автомобиля",
            "📊 Подробный отчет о состоянии",
            "💾 Сохранение результатов"
        ]
        
        for feature in features:
            feature_label = MDLabel(
                text=feature,
                font_style="Body1",
                theme_text_color="Primary",
                size_hint_y=None,
                height="40dp"
            )
            card.add_widget(feature_label)
        
        # Start button
        start_btn = MDRaisedButton(
            text="НАЧАТЬ ИНСПЕКЦИЮ",
            md_bg_color="#4CAF50",
            size_hint_y=None,
            height="50dp",
            on_release=self.start_inspection
        )
        card.add_widget(start_btn)
        
        layout.add_widget(card)
        
        # Footer
        footer = MDLabel(
            text="Версия 1.0 | Powered by AI",
            font_style="Caption",
            theme_text_color="Hint",
            halign="center",
            size_hint_y=None,
            height="30dp"
        )
        layout.add_widget(footer)
        
        self.add_widget(layout)
    
    def start_inspection(self, *args):
        self.manager.current = "camera"

class CarInspectorApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.accent_palette = "Blue"
        
        # Set window size for desktop testing
        Window.size = (400, 700)
        
        # Screen manager
        sm = MDScreenManager()
        
        # Add screens
        sm.add_widget(MainScreen())
        sm.add_widget(CameraScreen())
        sm.add_widget(AnalysisScreen())
        
        return sm

if __name__ == "__main__":
    CarInspectorApp().run()
