@echo off
echo Starting Operation Theatre Management System...
echo.
echo Setting up Python environment...
set PATH=%LOCALAPPDATA%\Programs\Python\Python311;%LOCALAPPDATA%\Programs\Python\Python311\Scripts;%PATH%
echo.
echo Installing dependencies...
python -m pip install -r requirements.txt
echo.
echo Starting Flask server...
echo The system will be available at: http://localhost:5000
echo.
echo Open your browser and go to: http://localhost:5000
echo.
echo Demo login credentials:
echo Admin: admin / admin123
echo Doctor: dr.smith / dr.smith123
echo Nurse: nurse.jane / nurse.jane123
echo.
echo Press Ctrl+C to stop the server
echo.
python app.py
pause
