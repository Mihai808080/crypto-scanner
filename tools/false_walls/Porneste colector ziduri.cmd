@echo off
chcp 65001 >nul
cd /d "D:\FalseWalls"
if exist colector.pid (
  for /f %%p in (colector.pid) do tasklist /FI "PID eq %%p" | find /i "python" >nul && (echo Colectorul merge deja. & timeout /t 5 >nul & exit /b)
)
if exist STOP del STOP
powershell -NoProfile -Command "Start-Process -FilePath 'D:\vibe-trading\Scripts\pythonw.exe' -ArgumentList '-I','-X','utf8','D:\FalseWalls\colector.py' -WorkingDirectory 'D:\FalseWalls' -WindowStyle Hidden"
timeout /t 3 >nul
echo Colectorul de ziduri a pornit (merge in fundal, fara fereastra).
echo Il opresti oricand cu "Opreste colector ziduri".
timeout /t 6 >nul
