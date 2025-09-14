"""
Final Car Inspector Mobile App - Camera Optional Version
Финальная версия приложения для инспекции автомобилей
"""

from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDFlatButton
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.toolbar import MDTopAppBar
from kivymd.uix.dialog import MDDialog
from kivymd.uix.progressbar import MDProgressBar
from kivymd.uix.gridlayout import MDGridLayout
from kivy.core.window import Window
import cv2
import numpy as np
import os
from datetime import datetime
import threading
from pathlib import Path

# Import our modules
from mobile_optimized import MobileCarAnalyzer

class CameraOptionalScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "camera"
        self.camera_available = self.check_camera_availability()
        self.build_ui()
        
    def check_camera_availability(self):
        """Check if camera is available"""
        try:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                cap.release()
                return True
            return False
        except:
            return False
    
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical")
        
        # Top toolbar
        toolbar = MDTopAppBar(
            title="Инспекция автомобиля",
            left_action_items=[["arrow-left", lambda x: self.go_back()]],
            elevation=2
        )
        layout.add_widget(toolbar)
        
        # Camera section or placeholder
        if self.camera_available:
            self.setup_camera_view(layout)
        else:
            self.setup_placeholder_view(layout)
        
        # Controls
        self.setup_controls(layout)
        
        self.add_widget(layout)
    
    def setup_camera_view(self, layout):
        """Setup actual camera view"""
        try:
            from kivy.uix.camera import Camera
            self.camera = Camera(play=True, resolution=(640, 480))
            layout.add_widget(self.camera)
        except Exception as e:
            self.setup_placeholder_view(layout)
    
    def setup_placeholder_view(self, layout):
        """Setup placeholder when camera is not available"""
        placeholder_card = MDCard(
            orientation="vertical",
            padding="40dp",
            spacing="20dp",
            elevation=3,
            size_hint=(1, 0.6)
        )
        
        camera_icon = MDLabel(
            text="📷",
            font_style="H1",
            halign="center",
            theme_text_color="Secondary"
        )
        placeholder_card.add_widget(camera_icon)
        
        placeholder_text = MDLabel(
            text="Камера недоступна\nИспользуйте галерею для загрузки фото",
            font_style="H6",
            halign="center",
            theme_text_color="Secondary"
        )
        placeholder_card.add_widget(placeholder_text)
        
        layout.add_widget(placeholder_card)
    
    def setup_controls(self, layout):
        """Setup control buttons"""
        controls = MDBoxLayout(
            orientation="vertical",
            adaptive_height=True,
            spacing="15dp",
            padding=["20dp", "20dp"]
        )
        
        # Main buttons
        main_buttons = MDBoxLayout(
            orientation="horizontal",
            spacing="15dp",
            adaptive_height=True
        )
        
        # Gallery button (always available)
        gallery_btn = MDRaisedButton(
            text="ВЫБРАТЬ ИЗ ГАЛЕРЕИ",
            md_bg_color="#2196F3",
            on_release=self.open_file_dialog
        )
        main_buttons.add_widget(gallery_btn)
        
        # Camera button (only if available)
        if self.camera_available:
            capture_btn = MDRaisedButton(
                text="СФОТОГРАФИРОВАТЬ",
                md_bg_color="#4CAF50",
                on_release=self.capture_photo
            )
            main_buttons.add_widget(capture_btn)
        
        controls.add_widget(main_buttons)
        
        # Demo button
        demo_btn = MDFlatButton(
            text="ДЕМО АНАЛИЗ",
            theme_text_color="Custom",
            text_color="#FF9800",
            on_release=self.run_demo_analysis
        )
        controls.add_widget(demo_btn)
        
        # Recent photos section
        self.add_recent_photos_section(controls)
        
        layout.add_widget(controls)
    
    def add_recent_photos_section(self, parent_layout):
        """Add recent photos section"""
        recent_photos = self.get_recent_photos()
        
        if recent_photos:
            recent_label = MDLabel(
                text="Недавние фото:",
                font_style="Subtitle2",
                theme_text_color="Primary",
                size_hint_y=None,
                height="30dp"
            )
            parent_layout.add_widget(recent_label)
            
            photos_layout = MDBoxLayout(
                orientation="horizontal",
                spacing="10dp",
                adaptive_height=True
            )
            
            for photo in recent_photos[:3]:  # Show max 3 recent photos
                photo_btn = MDRaisedButton(
                    text=photo['name'][:8] + "...",
                    md_bg_color="#E0E0E0",
                    theme_text_color="Custom",
                    text_color="#424242",
                    size_hint_x=None,
                    width="100dp",
                    on_release=lambda x, path=photo['path']: self.analyze_photo(path)
                )
                photos_layout.add_widget(photo_btn)
            
            parent_layout.add_widget(photos_layout)
    
    def get_recent_photos(self):
        """Get recent photos from photos directory"""
        photos_dir = Path("photos")
        if not photos_dir.exists():
            return []
        
        photos = []
        for photo_file in photos_dir.glob("*.png"):
            photos.append({
                'name': photo_file.name,
                'path': str(photo_file),
                'modified': photo_file.stat().st_mtime
            })
        
        # Sort by modification time (newest first)
        photos.sort(key=lambda x: x['modified'], reverse=True)
        return photos
    
    def capture_photo(self, *args):
        """Capture photo from camera"""
        if not self.camera_available or not hasattr(self, 'camera'):
            self.show_error("Камера недоступна")
            return
        
        try:
            timestr = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"car_photo_{timestr}.png"
            filepath = os.path.join("photos", filename)
            
            os.makedirs("photos", exist_ok=True)
            self.camera.export_to_png(filepath)
            
            self.analyze_photo(filepath)
            
        except Exception as e:
            self.show_error(f"Ошибка съемки: {str(e)}")
    
    def open_file_dialog(self, *args):
        """Open file dialog to select image"""
        try:
            from tkinter import filedialog
            import tkinter as tk
            
            root = tk.Tk()
            root.withdraw()  # Hide the main window
            
            file_path = filedialog.askopenfilename(
                title="Выберите фото автомобиля",
                filetypes=[
                    ("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"),
                    ("All files", "*.*")
                ]
            )
            
            root.destroy()
            
            if file_path:
                self.analyze_photo(file_path)
            
        except ImportError:
            self.show_error("Модуль tkinter недоступен. Используйте демо анализ.")
        except Exception as e:
            self.show_error(f"Ошибка выбора файла: {str(e)}")
    
    def run_demo_analysis(self, *args):
        """Run demo analysis with generated test image"""
        try:
            # Create demo image
            os.makedirs("photos", exist_ok=True)
            demo_image = self.create_demo_car_image()
            demo_path = "photos/demo_car.png"
            cv2.imwrite(demo_path, demo_image)
            
            self.analyze_photo(demo_path)
            
        except Exception as e:
            self.show_error(f"Ошибка демо анализа: {str(e)}")
    
    def create_demo_car_image(self):
        """Create a demo car image for testing"""
        # Create a simple car-like image
        image = np.ones((480, 640, 3), dtype=np.uint8) * 200
        
        # Car body (rectangle)
        cv2.rectangle(image, (150, 200), (490, 350), (180, 180, 180), -1)
        
        # Car windows
        cv2.rectangle(image, (180, 220), (250, 280), (100, 120, 140), -1)
        cv2.rectangle(image, (270, 220), (340, 280), (100, 120, 140), -1)
        cv2.rectangle(image, (360, 220), (430, 280), (100, 120, 140), -1)
        
        # Wheels
        cv2.circle(image, (200, 380), 30, (50, 50, 50), -1)
        cv2.circle(image, (440, 380), 30, (50, 50, 50), -1)
        
        # Add some "dirt" spots for testing
        for _ in range(10):
            x, y = np.random.randint(150, 490), np.random.randint(200, 350)
            cv2.circle(image, (x, y), np.random.randint(3, 8), (120, 120, 120), -1)
        
        return image
    
    def analyze_photo(self, photo_path):
        """Analyze selected photo"""
        try:
            self.manager.get_screen("analysis").analyze_image(photo_path)
            self.manager.current = "analysis"
        except Exception as e:
            self.show_error(f"Ошибка анализа: {str(e)}")
    
    def go_back(self):
        self.manager.current = "main"
    
    def show_error(self, message):
        dialog = MDDialog(
            title="Ошибка",
            text=message,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()

class FinalAnalysisScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "analysis"
        self.mobile_analyzer = MobileCarAnalyzer()
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical")
        
        # Top toolbar
        toolbar = MDTopAppBar(
            title="Результаты анализа",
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
            padding="25dp",
            spacing="20dp",
            elevation=5,
            size_hint_y=None,
            height="450dp"
        )
        
        # Status section
        self.status_label = MDLabel(
            text="Готов к анализу",
            theme_text_color="Primary",
            halign="center",
            font_style="H5"
        )
        self.results_card.add_widget(self.status_label)
        
        # Details section
        self.details_label = MDLabel(
            text="Выберите фото для анализа",
            theme_text_color="Secondary",
            halign="center",
            font_style="Body1"
        )
        self.results_card.add_widget(self.details_label)
        
        # Recommendations section
        self.recommendations_card = MDCard(
            orientation="vertical",
            padding="15dp",
            spacing="10dp",
            elevation=2,
            size_hint_y=None,
            height="120dp"
        )
        
        rec_title = MDLabel(
            text="Рекомендации:",
            font_style="Subtitle1",
            theme_text_color="Primary"
        )
        self.recommendations_card.add_widget(rec_title)
        
        self.recommendations_label = MDLabel(
            text="Ожидание анализа...",
            theme_text_color="Secondary",
            font_style="Body2"
        )
        self.recommendations_card.add_widget(self.recommendations_label)
        
        self.results_card.add_widget(self.recommendations_card)
        layout.add_widget(self.results_card)
        
        # Action buttons
        buttons_layout = MDGridLayout(
            cols=2,
            adaptive_height=True,
            spacing="15dp",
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
        
        demo_btn = MDRaisedButton(
            text="ДЕМО АНАЛИЗ",
            md_bg_color="#FF9800",
            on_release=self.run_demo
        )
        
        info_btn = MDRaisedButton(
            text="О ПРИЛОЖЕНИИ",
            md_bg_color="#9C27B0",
            on_release=self.show_app_info
        )
        
        buttons_layout.add_widget(new_photo_btn)
        buttons_layout.add_widget(save_report_btn)
        buttons_layout.add_widget(demo_btn)
        buttons_layout.add_widget(info_btn)
        
        layout.add_widget(buttons_layout)
        self.add_widget(layout)
    
    def analyze_image(self, image_path):
        """Analyze image using mobile-optimized analyzer"""
        self.image_path = image_path
        self.progress.start()
        
        self.status_label.text = "Анализ изображения..."
        self.details_label.text = "Обработка с помощью ИИ..."
        self.recommendations_label.text = "Анализ в процессе..."
        
        def on_analysis_complete(result):
            from kivy.clock import Clock
            Clock.schedule_once(lambda dt: self._update_results(result), 0)
        
        self.mobile_analyzer.analyze_image_mobile(image_path, callback=on_analysis_complete)
    
    def _update_results(self, report):
        """Update UI with analysis results"""
        self.progress.stop()
        
        if 'error' in report:
            self.status_label.text = "❌ Ошибка анализа"
            self.details_label.text = report['error']
            self.recommendations_label.text = "Попробуйте другое изображение"
            return
        
        # Update status with color
        if report['overall_status'] == 'БИТЫЙ':
            self.status_label.text = f"⚠️ {report['overall_status']}"
            self.status_label.theme_text_color = "Custom"
            self.status_label.text_color = "#F44336"
        else:
            self.status_label.text = f"✅ {report['overall_status']}"
            self.status_label.theme_text_color = "Custom"
            self.status_label.text_color = "#4CAF50"
        
        # Update details
        details = []
        details.append(f"🧽 Чистота: {report['cleanliness_status']} ({report['cleanliness_score']:.1f}%)")
        details.append(f"🎯 Уверенность: {report['confidence_score']:.1f}%")
        
        if report['risk_factors']:
            details.append("\n⚠️ Обнаруженные проблемы:")
            for factor in report['risk_factors']:
                details.append(f"  • {factor}")
        else:
            details.append("\n✅ Проблемы не обнаружены")
        
        self.details_label.text = "\n".join(details)
        
        # Update recommendations
        if report['recommendations']:
            rec_text = "\n".join([f"• {rec}" for rec in report['recommendations']])
            self.recommendations_label.text = rec_text
        else:
            self.recommendations_label.text = "Автомобиль в отличном состоянии!"
        
        self.analysis_report = report
    
    def take_new_photo(self, *args):
        self.manager.current = "camera"
    
    def save_report(self, *args):
        """Save analysis report to file"""
        if not hasattr(self, 'analysis_report'):
            self.show_info("Нет данных для сохранения")
            return
        
        try:
            # Create reports directory
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)
            
            # Generate report filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_path = reports_dir / f"car_analysis_{timestamp}.txt"
            
            # Format and save report
            report_content = self._format_report(self.analysis_report)
            
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            self.show_success(f"Отчет сохранен: {report_path.name}")
            
        except Exception as e:
            self.show_error(f"Ошибка сохранения: {str(e)}")
    
    def _format_report(self, report):
        """Format analysis report for saving"""
        content = f"""CAR INSPECTOR - ОТЧЕТ АНАЛИЗА
{'='*50}
Дата: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}

РЕЗУЛЬТАТЫ АНАЛИЗА:
Общее состояние: {report['overall_status']}
Чистота: {report['cleanliness_status']} ({report['cleanliness_score']:.1f}%)
Уверенность анализа: {report['confidence_score']:.1f}%

ДЕТАЛИ:
"""
        
        if report['risk_factors']:
            content += "Обнаруженные проблемы:\n"
            for factor in report['risk_factors']:
                content += f"- {factor}\n"
        else:
            content += "Проблемы не обнаружены\n"
        
        content += "\nРЕКОМЕНДАЦИИ:\n"
        for rec in report['recommendations']:
            content += f"- {rec}\n"
        
        content += f"\n{'='*50}\n"
        content += "Создано приложением Car Inspector v2.0\n"
        content += "Powered by AI Computer Vision\n"
        
        return content
    
    def run_demo(self, *args):
        """Run demo analysis"""
        self.manager.get_screen("camera").run_demo_analysis()
    
    def show_app_info(self, *args):
        """Show app information"""
        info_text = """Car Inspector v2.0

🚗 Мобильное приложение для инспекции автомобилей
🤖 Использует искусственный интеллект
📱 Кроссплатформенное решение

Возможности:
• Детекция царапин и повреждений
• Анализ чистоты автомобиля
• Подробные отчеты
• Сохранение результатов

Разработано с использованием:
Python, OpenCV, KivyMD"""
        
        dialog = MDDialog(
            title="О приложении",
            text=info_text,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()
    
    def go_back(self):
        self.manager.current = "main"
    
    def show_error(self, message):
        dialog = MDDialog(
            title="Ошибка",
            text=message,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()
    
    def show_success(self, message):
        dialog = MDDialog(
            title="Успех",
            text=message,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()
    
    def show_info(self, message):
        dialog = MDDialog(
            title="Информация",
            text=message,
            buttons=[MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())]
        )
        dialog.open()

class FinalMainScreen(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = "main"
        self.build_ui()
        
    def build_ui(self):
        layout = MDBoxLayout(orientation="vertical", spacing="25dp", padding="25dp")
        
        # App header
        header_card = MDCard(
            orientation="vertical",
            padding="25dp",
            spacing="15dp",
            elevation=5,
            size_hint_y=None,
            height="200dp"
        )
        
        title = MDLabel(
            text="🚗 Car Inspector",
            font_style="H3",
            theme_text_color="Primary",
            halign="center"
        )
        header_card.add_widget(title)
        
        subtitle = MDLabel(
            text="Инспекция автомобилей с ИИ",
            font_style="H6",
            theme_text_color="Secondary",
            halign="center"
        )
        header_card.add_widget(subtitle)
        
        version_label = MDLabel(
            text="Версия 2.0 | Powered by AI",
            font_style="Caption",
            theme_text_color="Hint",
            halign="center"
        )
        header_card.add_widget(version_label)
        
        layout.add_widget(header_card)
        
        # Features card
        features_card = MDCard(
            orientation="vertical",
            padding="25dp",
            spacing="15dp",
            elevation=3,
            size_hint_y=None,
            height="300dp"
        )
        
        features_title = MDLabel(
            text="🔧 Возможности приложения:",
            font_style="H6",
            theme_text_color="Primary"
        )
        features_card.add_widget(features_title)
        
        features = [
            "🤖 ИИ-анализ повреждений",
            "🔍 Детекция царапин и вмятин",
            "🧽 Оценка чистоты автомобиля",
            "📊 Подробные отчеты",
            "💾 Сохранение результатов",
            "📱 Кроссплатформенность"
        ]
        
        for feature in features:
            feature_label = MDLabel(
                text=feature,
                font_style="Body1",
                theme_text_color="Primary",
                size_hint_y=None,
                height="35dp"
            )
            features_card.add_widget(feature_label)
        
        layout.add_widget(features_card)
        
        # Action buttons
        buttons_card = MDCard(
            orientation="vertical",
            padding="20dp",
            spacing="15dp",
            elevation=3,
            size_hint_y=None,
            height="150dp"
        )
        
        start_btn = MDRaisedButton(
            text="🚀 НАЧАТЬ ИНСПЕКЦИЮ",
            md_bg_color="#4CAF50",
            size_hint_y=None,
            height="50dp",
            on_release=self.start_inspection
        )
        buttons_card.add_widget(start_btn)
        
        demo_btn = MDRaisedButton(
            text="🎯 ДЕМО АНАЛИЗ",
            md_bg_color="#FF9800",
            size_hint_y=None,
            height="50dp",
            on_release=self.run_demo
        )
        buttons_card.add_widget(demo_btn)
        
        layout.add_widget(buttons_card)
        
        self.add_widget(layout)
    
    def start_inspection(self, *args):
        self.manager.current = "camera"
    
    def run_demo(self, *args):
        self.manager.get_screen("camera").run_demo_analysis()

class FinalCarInspectorApp(MDApp):
    def build(self):
        self.title = "Car Inspector"
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Green"
        self.theme_cls.accent_palette = "Blue"
        
        # Set window size for desktop testing
        Window.size = (400, 700)
        
        # Screen manager
        sm = MDScreenManager()
        
        # Add screens
        sm.add_widget(FinalMainScreen())
        sm.add_widget(CameraOptionalScreen())
        sm.add_widget(FinalAnalysisScreen())
        
        return sm

if __name__ == "__main__":
    FinalCarInspectorApp().run()
