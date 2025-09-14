"""
Photo Gallery Integration for Car Inspector
Интеграция галереи фотографий для Car Inspector
"""

from kivymd.uix.filemanager import MDFileManager
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from kivy.utils import platform
import os
from pathlib import Path

class PhotoGalleryManager:
    """Manages photo gallery integration across platforms"""
    
    def __init__(self, app_instance):
        self.app = app_instance
        self.file_manager = None
        self.current_callback = None
        self.setup_file_manager()
    
    def setup_file_manager(self):
        """Initialize file manager for photo selection"""
        self.file_manager = MDFileManager(
            exit_manager=self.exit_manager,
            select_path=self.select_path,
            preview=True
        )
        
        # Set initial path based on platform
        if platform == 'android':
            self.file_manager.path = '/storage/emulated/0/DCIM/Camera'
        elif platform == 'ios':
            self.file_manager.path = '/var/mobile/Media/DCIM'
        else:
            # Windows/Linux/Mac
            home = Path.home()
            pictures_path = home / 'Pictures'
            if pictures_path.exists():
                self.file_manager.path = str(pictures_path)
            else:
                self.file_manager.path = str(home)
    
    def open_gallery(self, callback=None):
        """Open photo gallery for image selection"""
        self.current_callback = callback
        
        # Check if we have permission to access storage
        if platform == 'android':
            self._request_android_permissions()
        
        try:
            self.file_manager.show(self.file_manager.path)
        except Exception as e:
            self._show_error(f"Не удалось открыть галерею: {str(e)}")
    
    def _request_android_permissions(self):
        """Request storage permissions on Android"""
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE
            ])
        except ImportError:
            # Not on Android or permissions module not available
            pass
    
    def select_path(self, path):
        """Handle file selection"""
        self.exit_manager()
        
        # Check if selected file is an image
        if self._is_image_file(path):
            if self.current_callback:
                self.current_callback(path)
        else:
            self._show_error("Выберите файл изображения (JPG, PNG, BMP)")
    
    def exit_manager(self, *args):
        """Close file manager"""
        self.file_manager.close()
    
    def _is_image_file(self, filepath):
        """Check if file is a supported image format"""
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.webp'}
        return Path(filepath).suffix.lower() in image_extensions
    
    def _show_error(self, message):
        """Show error dialog"""
        dialog = MDDialog(
            title="Ошибка",
            text=message,
            buttons=[
                MDFlatButton(
                    text="OK",
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()
    
    def get_recent_photos(self, limit=10):
        """Get recently taken photos"""
        recent_photos = []
        
        try:
            # Check photos directory first
            photos_dir = Path("photos")
            if photos_dir.exists():
                for photo in photos_dir.glob("*.jpg"):
                    recent_photos.append({
                        'path': str(photo),
                        'name': photo.name,
                        'modified': photo.stat().st_mtime
                    })
            
            # Sort by modification time (newest first)
            recent_photos.sort(key=lambda x: x['modified'], reverse=True)
            
            return recent_photos[:limit]
            
        except Exception as e:
            print(f"Error getting recent photos: {e}")
            return []
    
    def save_analysis_result(self, image_path, analysis_result):
        """Save analysis result alongside the image"""
        try:
            # Create reports directory
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)
            
            # Generate report filename
            image_name = Path(image_path).stem
            report_path = reports_dir / f"{image_name}_analysis.txt"
            
            # Format analysis result
            report_content = self._format_analysis_report(analysis_result)
            
            # Save report
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report_content)
            
            return str(report_path)
            
        except Exception as e:
            print(f"Error saving analysis result: {e}")
            return None
    
    def _format_analysis_report(self, result):
        """Format analysis result for saving"""
        from datetime import datetime
        
        report = f"""CAR INSPECTOR - ОТЧЕТ АНАЛИЗА
{'='*50}
Дата анализа: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}

РЕЗУЛЬТАТЫ:
Общее состояние: {result.get('overall_status', 'Неизвестно')}
Чистота: {result.get('cleanliness_status', 'Неизвестно')}
Оценка чистоты: {result.get('cleanliness_score', 0):.1f}%

ДЕТАЛИ:
"""
        
        if 'risk_factors' in result and result['risk_factors']:
            report += "Обнаруженные проблемы:\n"
            for factor in result['risk_factors']:
                report += f"- {factor}\n"
        else:
            report += "Проблемы не обнаружены\n"
        
        if 'recommendations' in result and result['recommendations']:
            report += "\nРекомендации:\n"
            for rec in result['recommendations']:
                report += f"- {rec}\n"
        
        report += f"\n{'='*50}\n"
        report += "Создано приложением Car Inspector\n"
        
        return report

# Integration with main app screens
def integrate_gallery_with_camera_screen(camera_screen, gallery_manager):
    """Integrate gallery functionality with camera screen"""
    
    def on_gallery_photo_selected(photo_path):
        """Handle photo selection from gallery"""
        try:
            # Show analysis screen with selected photo
            camera_screen.manager.get_screen("analysis").analyze_image(photo_path)
            camera_screen.manager.current = "analysis"
        except Exception as e:
            camera_screen.show_error(f"Ошибка при загрузке фото: {str(e)}")
    
    # Override the open_gallery method
    def open_gallery_enhanced(self, *args):
        gallery_manager.open_gallery(callback=on_gallery_photo_selected)
    
    # Replace the method
    camera_screen.open_gallery = open_gallery_enhanced.__get__(camera_screen, type(camera_screen))

def create_recent_photos_widget(gallery_manager):
    """Create widget showing recent photos"""
    from kivymd.uix.boxlayout import MDBoxLayout
    from kivymd.uix.label import MDLabel
    from kivymd.uix.card import MDCard
    from kivymd.uix.button import MDIconButton
    
    layout = MDBoxLayout(
        orientation="vertical",
        spacing="10dp",
        adaptive_height=True
    )
    
    # Title
    title = MDLabel(
        text="Недавние фото",
        font_style="H6",
        theme_text_color="Primary",
        size_hint_y=None,
        height="40dp"
    )
    layout.add_widget(title)
    
    # Recent photos
    recent_photos = gallery_manager.get_recent_photos(5)
    
    if recent_photos:
        for photo in recent_photos:
            card = MDCard(
                orientation="horizontal",
                padding="10dp",
                spacing="10dp",
                size_hint_y=None,
                height="60dp",
                elevation=2
            )
            
            # Photo name
            name_label = MDLabel(
                text=photo['name'],
                font_style="Body1",
                theme_text_color="Primary"
            )
            card.add_widget(name_label)
            
            # Open button
            open_btn = MDIconButton(
                icon="eye",
                theme_icon_color="Custom",
                icon_color="#2196F3"
            )
            card.add_widget(open_btn)
            
            layout.add_widget(card)
    else:
        no_photos = MDLabel(
            text="Нет недавних фото",
            font_style="Body2",
            theme_text_color="Hint",
            halign="center",
            size_hint_y=None,
            height="40dp"
        )
        layout.add_widget(no_photos)
    
    return layout
