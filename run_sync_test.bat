@echo off
cd /d C:\Users\Admin\krypton-automation\wirestorm-renewals
echo Activating virtual environment...
call .venv\Scripts\activate.bat
echo.
echo Running sync test...
python test_sync_now.py
echo.
pause
