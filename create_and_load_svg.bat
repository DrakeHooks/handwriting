@echo off

REM Path to Adobe Illustrator executable
set ILLUSTRATOR_PATH="C:\Program Files\Adobe\Adobe Illustrator 2024\Support Files\Contents\Windows\Illustrator.exe"

REM Path to the JavaScript file containing the Illustrator script
set SCRIPT_FILE="C:\Users\fishh\Downloads\handwriting-synthesis-master (3)\handwriting-synthesis-master\import-svg.jsx"

REM Execute the JavaScript file in Illustrator
%ILLUSTRATOR_PATH% %SCRIPT_FILE%
