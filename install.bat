@echo off
echo ========================================
echo Car Inspector App - Installation Script
echo ========================================
echo.

echo Installing Python dependencies...
pip install --upgrade pip
pip install kivymd kivy[base] opencv-python numpy pillow plyer

echo.
echo Testing installation...
python -c "import kivymd, cv2, numpy; print('All dependencies installed successfully!')"

if %errorlevel% == 0 (
    echo.
    echo ========================================
    echo Installation completed successfully!
    echo ========================================
    echo.
    echo To run the app:
    echo   python main.py
    echo.
    echo To build for Android:
    echo   pip install buildozer
    echo   buildozer android debug
    echo.
) else (
    echo.
    echo ========================================
    echo Installation failed!
    echo ========================================
    echo Please check the error messages above.
)

pause
