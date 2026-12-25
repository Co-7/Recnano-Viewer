@echo off
where py >nul 2>nul && (py -3 "%~dp0recnano.py" %*) || (python "%~dp0recnano.py" %*)
pause
