@echo off
chcp 65001 >nul
cd /d "D:\FalseWalls"
if not exist colector.pid (echo Colectorul nu merge. & timeout /t 5 >nul & exit /b)
echo stop> STOP
echo Opresc colectorul...
for /L %%i in (1,1,20) do (if not exist colector.pid goto gata) & timeout /t 1 >nul
for /f %%p in (colector.pid) do taskkill /PID %%p /F >nul 2>&1
if exist colector.pid del colector.pid
:gata
if exist STOP del STOP
echo Colectorul e oprit. Datele stranse raman in D:\FalseWalls\date.
timeout /t 6 >nul
