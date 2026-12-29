@echo off
rem Spusti editor vyberu projektu; kdyz uz bezi, jen otevre stranku.
chcp 65001 >nul
title Editor webu LukasWana (zavrenim okna se ukonci)
cd /d "%~dp0.."
netstat -ano | findstr /c:"127.0.0.1:30020 " | findstr LISTENING >nul
if not errorlevel 1 (
  start "" http://127.0.0.1:30020/
  exit /b
)
python tools\vyber.py
if errorlevel 1 pause
