"""
Enhanced Car Inspector Mobile App with Gallery Integration
Улучшенное приложение для инспекции автомобилей с интеграцией галереи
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
from kivymd.uix.gridlayout import MDGridLayout
from kivy.uix.camera import Camera
from kivy.clock import Clock
from kivy.core.window import Window
import cv2
import numpy as np
import os
from datetime import datetime
import threading
from pathlib import Path

# Import our modules
from mobile_optimized import MobileCarAnalyzer
from gallery_integration import PhotoGalleryManager, integrate_gallery_with_camera_screen

class EnhancedCameraScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "camera"
        self.gallery_manager = None
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical")
        
        # Top toolbar
        toolbar = MDTopAppBar(
            title="Инспекция автомобиля",
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            right_action_items=[["folder-image", lambda x: self.open_gallery()]],
            elevation=2
        )
        layout.add_widget(toolbar)
        
        # Camera view
        self.camera = Camera(play=True, resolution=(640, 480))
        layout.add_widget(self.camera)
        
        # Bottom controls
        controls = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="10dp",
            padding=["20dp", "20dp"]
        )
        
        # Main buttons row
        main_buttons = MDBoxLayout(
            orientation="horizontal",
            spacing="20dp",
            adaptive_height=True
        )
        
        # Gallery button
        gallery_btn = MDIconButton(
            icon="folder-image",
            theme_icon_color="Custom",
            icon_color="#2196F3",
            on_release=self.open_gallery
        )
        
        # Capture button
        capture_btn = MDRaisedButton(
            text="СФОТОГРАФИРОВАТЬ",
            theme_icon_color="Custom",
            icon_color="white",
            md_bg_color="#4CAF50",
            on_release=self.capture_photo
        )
        
        # Switch camera button
        switch_btn = MDIconButton(
            icon="camera-switch",
            theme_icon_color="Custom",
            icon_color="#FF9800",
            on_release=self.switch_camera
        )
        
        main_buttons.add_widget(gallery_btn)
        main_buttons.add_widget(capture_btn)
        main_buttons.add_widget(switch_btn)
        controls.add_widget(main_buttons)
        
        # Recent photos section
        self.recent_photos_layout = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="5dp"
        )
        controls.add_widget(self.recent_photos_layout)
        
        layout.add_widget(controls)
        self.add_widget(layout)
    
    def on_enter(self):
        """Called when screen is entered"""
        self.update_recent_photos()
    
    def update_recent_photos(self):
        """Update recent photos display"""
        if not self.gallery_manager:
            return
        
        # Clear existing widgets
        self.recent_photos_layout.clear_widgets()
        
        # Get recent photos
        recent_photos = self.gallery_manager.get_recent_photos(3)
        
        if recent_photos:
            title = MDLabel(
                text="Недавние фото:",
                font_style="Caption",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="30dp"
            )
            self.recent_photos_layout.add_widget(title)
            
            # Create horizontal layout for photos
            photos_row = MDBoxLayout(
                orientation="horizontal",
                spacing="10dp",
                adaptive_height=True
            )
            
            for photo in recent_photos:
                photo_card = MDCard(
                    orientation="vertical",
                    padding="5dp",
                    spacing="5dp",
                    size_hint=(None, None),
                    size=("100dp", "80dp"),
                    elevation=2,
                    on_release=lambda x, path=photo['path']: self.load_recent_photo(path)
                )
                
                photo_name = MDLabel(
                    text=photo['name'][:10] + "..." if len(photo['name']) > 10 else photo['name'],
                    font_style="Caption",
                    theme_text_color="Primary",
                    halign="center"
                )
                photo_card.add_widget(photo_name)
                
                photos_row.add_widget(photo_card)
            
            self.recent_photos_layout.add_widget(photos_row)
    
    def load_recent_photo(self, photo_path):
        """Load recent photo for analysis"""
        try:
            self.manager.get_screen("analysis").analyze_image(photo_path)
            self.manager.current = "analysis"
        except Exception as e:
            self.show_error(f"Ошибка загрузки фото: {str(e)}")
    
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
        if self.gallery_manager:
            def on_photo_selected(photo_path):
                self.manager.get_screen("analysis").analyze_image(photo_path)
                self.manager.current = "analysis"
            
            self.gallery_manager.open_gallery(callback=on_photo_selected)
        else:
            self.show_info("Галерея недоступна на этой платформе")
    
    def switch_camera(self, *args):
        """Switch between front and back camera"""
        # This would switch camera in a real implementation
        self.show_info("Переключение камеры будет добавлено в следующей версии")
    
    def go_back(self):
        self.manager.current = "main"
    
    def show_error(self, message):
        dialog = MDDialog(title="Ошибка", text=message)
        dialog.open()
    
    def show_info(self, message):
        dialog = MDDialog(title="Информация", text=message)
        dialog.open()

class EnhancedAnalysisScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "analysis"
        self.mobile_analyzer = MobileCarAnalyzer()
        self.gallery_manager = None
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical")
        
        # Top toolbar
        toolbar = MDTopAppBar(
            title="Анализ результатов",
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            right_action_items=[["content-save", lambda x: self.save_report()]],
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
            spacing="15dp",
            elevation=3,
            size_hint_y=None,
            height="400dp"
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
        
        # Recommendations section
        self.recommendations_label = MDLabel(
            text="",
            theme_text_color="Primary",
            font_style="Body2"
        )
        self.results_card.add_widget(self.recommendations_label)
        
        layout.add_widget(self.results_card)
        
        # Action buttons
        buttons_layout = MDGridLayout(
            cols=2,
            adaptive_height=True,
            spacing="10dp",
            padding=["20dp", "20dp"]
        )
        
        new_photo_btn = MDRaisedButton(
            text="НОВОЕ ФОТО",
            md_bg_color="#2196F3",
            on_release=self.take_new_photo
        )
        
        save_report_btn = MDRaisedButton(
            text="СОХРАНИТЬ",
            md_bg_color="#4CAF50",
            on_release=self.save_report
        )
        
        share_btn = MDRaisedButton(
            text="ПОДЕЛИТЬСЯ",
            md_bg_color="#FF9800",
            on_release=self.share_results
        )
        
        history_btn = MDRaisedButton(
            text="ИСТОРИЯ",
            md_bg_color="#9C27B0",
            on_release=self.view_history
        )
        
        buttons_layout.add_widget(new_photo_btn)
        buttons_layout.add_widget(save_report_btn)
        buttons_layout.add_widget(share_btn)
        buttons_layout.add_widget(history_btn)
        
        layout.add_widget(buttons_layout)
        
        self.add_widget(layout)
    
    def analyze_image(self, image_path):
        """Analyze the captured image for defects using mobile-optimized analyzer"""
        self.image_path = image_path
        self.progress.start()
        
        # Update UI
        self.status_label.text = "Анализ изображения..."
        self.details_label.text = "Обработка с помощью ИИ..."
        self.recommendations_label.text = ""
        
        # Run mobile-optimized analysis
        def on_analysis_complete(result):
            Clock.schedule_once(lambda dt: self._update_results(result), 0)
        
        self.mobile_analyzer.analyze_image_mobile(image_path, callback=on_analysis_complete)
    
    def _update_results(self, report):
        """Update UI with analysis results"""
        self.progress.stop()
        
        if 'error' in report:
            self.status_label.text = "Ошибка анализа"
            self.details_label.text = report['error']
            return
        
        # Update status
        status_color = "#F44336" if report['overall_status'] == 'БИТЫЙ' else "#4CAF50"
        self.status_label.text = f"Статус: {report['overall_status']}"
        self.status_label.theme_text_color = "Custom"
        self.status_label.text_color = status_color
        
        # Update details
        details = []
        details.append(f"Чистота: {report['cleanliness_status']} ({report['cleanliness_score']:.1f}%)")
        details.append(f"Уверенность: {report['confidence_score']:.1f}%")
        
        if report['risk_factors']:
            details.append("\nОбнаруженные проблемы:")
            for factor in report['risk_factors']:
                details.append(f"• {factor}")
        else:
            details.append("\n✓ Проблемы не обнаружены")
        
        self.details_label.text = "\n".join(details)
        
        # Update recommendations
        if report['recommendations']:
            rec_text = "Рекомендации:\n"
            for rec in report['recommendations']:
                rec_text += f"• {rec}\n"
            self.recommendations_label.text = rec_text
        
        self.analysis_report = report
    
    def take_new_photo(self, *args):
        self.manager.current = "camera"
    
    def save_report(self, *args):
        """Save analysis report"""
        if hasattr(self, 'analysis_report') and self.gallery_manager:
            try:
                report_path = self.gallery_manager.save_analysis_result(
                    self.image_path, 
                    self.analysis_report
                )
                if report_path:
                    self.show_success(f"Отчет сохранен: {Path(report_path).name}")
                else:
                    self.show_error("Ошибка сохранения отчета")
            except Exception as e:
                self.show_error(f"Ошибка сохранения: {str(e)}")
        else:
            self.show_error("Нет данных для сохранения")
    
    def share_results(self, *args):
        """Share analysis results"""
        if hasattr(self, 'analysis_report'):
            # This would implement sharing functionality
            self.show_info("Функция поделиться будет добавлена в следующей версии")
        else:
            self.show_error("Нет результатов для отправки")
    
    def view_history(self, *args):
        """View analysis history"""
        self.show_info("История анализов будет добавлена в следующей версии")
    
    def go_back(self):
        self.manager.current = "main"
    
    def show_error(self, message):
        dialog = MDDialog(title="Ошибка", text=message)
        dialog.open()
    
    def show_success(self, message):
        dialog = MDDialog(title="Успех", text=message)
        dialog.open()
    
    def show_info(self, message):
        dialog = MDDialog(title="Информация", text=message)
        dialog.open()

class EnhancedMainScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "main"
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical", spacing="20dp", padding="20dp")
        
        # App title with icon
        title_layout = MDBoxLayout(
            orientation="horizontal",
            adaptive_height=True,
            spacing="10dp"
        )
        
        title = MDLabel(
            text="Car Inspector",
            font_style="H4",
            theme_text_color="Primary",
            halign="center",
            size_hint_y=None,
            height="60dp"
        )
        title_layout.add_widget(title)
        layout.add_widget(title_layout)
        
        subtitle = MDLabel(
            text="Инспекция автомобилей с ИИ",
            font_style="Subtitle1",
            theme_text_color="Secondary",
            halign="center",
            size_hint_y=None,
            height="40dp"
        )
        layout.add_widget(subtitle)
        
        # Stats card
        stats_card = MDCard(
            orientation="horizontal",
            padding="20dp",
            spacing="20dp",
            elevation=3,
            size_hint_y=None,
            height="100dp"
        )
        
        # Mock statistics
        stats_layout = MDGridLayout(cols=3, spacing="10dp")
        
        for stat_name, stat_value in [("Проверено", "0"), ("Сохранено", "0"), ("Точность", "95%")]:
            stat_box = MDBoxLayout(orientation="vertical", spacing="5dp")
            
            value_label = MDLabel(
                text=stat_value,
                font_style="H5",
                theme_text_color="Primary",
                halign="center"
            )
            
            name_label = MDLabel(
                text=stat_name,
                font_style="Caption",
                theme_text_color="Secondary",
                halign="center"
            )
            
            stat_box.add_widget(value_label)
            stat_box.add_widget(name_label)
            stats_layout.add_widget(stat_box)
        
        stats_card.add_widget(stats_layout)
        layout.add_widget(stats_card)
        
        # Main action card
        card = MDCard(
            orientation="vertical",
            padding="30dp",
            spacing="20dp",
            elevation=5,
            size_hint_y=None,
            height="350dp"
        )
        
        # Feature list
        features = [
            "📱 Сканирование через камеру",
            "🔍 ИИ-детекция дефектов",
            "🧽 Анализ чистоты автомобиля",
            "📊 Подробные отчеты",
            "💾 Сохранение результатов",
            "📷 Интеграция с галереей"
        ]
        
        for feature in features:
            feature_label = MDLabel(
                text=feature,
                font_style="Body1",
                theme_text_color="Primary",
                size_hint_y=None,
                height="35dp"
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
            text="Версия 2.0 | Powered by AI | Enhanced Mobile",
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

class EnhancedCarInspectorApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.accent_palette = "Blue"
        
        # Set window size for desktop testing
        Window.size = (400, 700)
        
        # Screen manager
        sm = MDScreenManager()
        
        # Create screens
        main_screen = EnhancedMainScreen()
        camera_screen = EnhancedCameraScreen()
        analysis_screen = EnhancedAnalysisScreen()
        
        # Create gallery manager
        gallery_manager = PhotoGalleryManager(self)
        
        # Set gallery manager for screens
        camera_screen.gallery_manager = gallery_manager
        analysis_screen.gallery_manager = gallery_manager
        
        # Add screens
        sm.add_widget(main_screen)
        sm.add_widget(camera_screen)
        sm.add_widget(analysis_screen)
        
        return sm

if __name__ == "__main__":
    EnhancedCarInspectorApp().run()
