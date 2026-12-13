@echo off
setlocal
for %%I in ("%~dp0..\..") do set "JSTS_PAD_ROOT=%%~fI"

where py >nul 2>&1
if not errorlevel 1 goto use_py

where python >nul 2>&1
if not errorlevel 1 goto use_python

echo JSTS Pad requires Python 3. Install Python or make py/python available on PATH. 1>&2
exit /b 1

:use_py
py -3 "%JSTS_PAD_ROOT%\main.py" %*
exit /b %ERRORLEVEL%

:use_python
python "%JSTS_PAD_ROOT%\main.py" %*
exit /b %ERRORLEVEL%
