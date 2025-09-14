# Car Inspector - Руководство по установке

## 🚀 Быстрая установка

### Windows
1. Скачайте и установите Python 3.8+ с [python.org](https://python.org)
2. Откройте командную строку в папке проекта
3. Запустите: `install.bat`
4. Запустите приложение: `python run_app.py`

### Linux/Mac
```bash
# Установка зависимостей
pip3 install kivymd kivy[base] opencv-python numpy pillow plyer

# Запуск приложения
python3 run_app.py
```

## 📱 Сборка для Android

### Подготовка среды разработки

1. **Установите Java Development Kit (JDK)**
   ```bash
   # Ubuntu/Debian
   sudo apt install openjdk-11-jdk
   
   # Windows - скачайте с oracle.com
   ```

2. **Установите Android SDK**
   - Скачайте Android Studio
   - Установите SDK Tools и Platform Tools
   - Добавьте в PATH: `ANDROID_HOME` и `ANDROID_SDK_ROOT`

3. **Установите Buildozer**
   ```bash
   pip install buildozer
   ```

### Сборка APK

```bash
# Инициализация (первый раз)
buildozer init

# Сборка debug версии
buildozer android debug

# Сборка release версии
buildozer android release
```

### Настройка buildozer.spec

Основные параметры уже настроены в файле `buildozer.spec`:
- Разрешения камеры
- Поддержка хранилища
- Минимальная версия Android API 21
- Архитектуры ARM64 и ARMv7

## 🍎 Сборка для iOS

### Требования
- macOS с Xcode
- iOS SDK
- Kivy-iOS

```bash
# Установка kivy-ios
pip install kivy-ios
toolchain build python3 kivy

# Создание проекта
toolchain create <название> <путь к main.py>

# Открытие в Xcode
open ios-build/<название>.xcodeproj
```

## 🌐 Веб-версия

Для создания веб-версии используйте Kivy Web:

```bash
pip install kivymd[web]
python -m kivymd.tools.web main.py
```

## 🔧 Устранение неполадок

### Проблемы с камерой
- **Windows**: Убедитесь, что камера не используется другими приложениями
- **Android**: Проверьте разрешения в настройках приложения
- **Linux**: Установите `v4l-utils`

### Проблемы с OpenCV
```bash
# Переустановка OpenCV
pip uninstall opencv-python
pip install opencv-python-headless
```

### Проблемы с KivyMD
```bash
# Очистка кэша
pip cache purge
pip install --no-cache-dir kivymd
```

## 📋 Системные требования

### Минимальные требования
- **RAM**: 2 GB
- **Свободное место**: 500 MB
- **Python**: 3.8+
- **Камера**: Любая поддерживаемая ОС

### Рекомендуемые требования
- **RAM**: 4 GB+
- **Процессор**: Dual-core 2 GHz+
- **Камера**: HD (720p) или выше

### Поддерживаемые платформы
- ✅ Windows 10/11
- ✅ macOS 10.14+
- ✅ Ubuntu 18.04+
- ✅ Android 5.0+ (API 21+)
- ✅ iOS 11.0+

## 🎯 Оптимизация производительности

### Для мобильных устройств
- Используйте `mobile_optimized.py` для лучшей производительности
- Ограничьте разрешение изображений до 800px
- Включите аппаратное ускорение GPU

### Для слабых устройств
```python
# В main.py добавьте:
os.environ['KIVY_WINDOW'] = 'sdl2'
os.environ['KIVY_GL_BACKEND'] = 'gl'
```

## 📦 Распространение

### APK для Android
1. Соберите release версию: `buildozer android release`
2. Подпишите APK цифровой подписью
3. Загрузите в Google Play Store или распространяйте напрямую

### Исполняемый файл для Windows
```bash
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

### Установщик для Windows
```bash
pip install cx_Freeze
python setup.py build
```

## 🔐 Безопасность

### Разрешения Android
- `CAMERA` - для съемки фотографий
- `WRITE_EXTERNAL_STORAGE` - для сохранения фото
- `READ_EXTERNAL_STORAGE` - для загрузки из галереи

### Конфиденциальность
- Все анализы выполняются локально
- Фотографии не передаются в интернет
- Данные хранятся только на устройстве

## 📞 Поддержка

### Часто задаваемые вопросы

**Q: Приложение не запускается**
A: Проверьте установку всех зависимостей: `python -c "import kivymd, cv2, numpy"`

**Q: Камера не работает**
A: Убедитесь, что приложение имеет разрешение на использование камеры

**Q: Медленный анализ**
A: Используйте модуль `mobile_optimized.py` для лучшей производительности

**Q: Ошибки при сборке Android**
A: Проверьте настройки Android SDK и Java JDK

### Контакты
- GitHub Issues: [создать issue](https://github.com/your-repo/car-inspector)
- Email: support@car-inspector.app
- Telegram: @car_inspector_support
