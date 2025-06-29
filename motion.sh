@echo off

REM Path to Inkscape executable
set INKSCAPE="C:\Program Files\Inkscape\bin\inkscape.exe"

REM Path to blank SVG template
set BLANK_SVG_TEMPLATE="C:\Users\fishh\OneDrive\Desktop\svgDirectory\notecard.svg"

REM List of SVG files to import with their respective coordinates
set SVG_FILES=(
    "C:\Users\fishh\Downloads\handwriting-synthesis-master (3)\generated_4.svg 100 100"
    "C:\Users\fishh\Downloads\handwriting-synthesis-master (3)\generated_7.svg 200 200"
)

REM Create a new temporary SVG file to work with
set TMP_SVG=%TEMP%\temp.svg
copy %BLANK_SVG_TEMPLATE% %TMP_SVG%

REM Iterate over SVG files and import them into the temporary SVG file
for %%i in (%SVG_FILES%) do (
    for /f "tokens=1-3 delims= " %%a in ("%%i") do (
        set svg_file=%%a
        set x=%%b
        set y=%%c
        %INKSCAPE% --without-gui --file=%TMP_SVG% --export-plain-svg=%TMP_SVG% --import=%svg_file% --export-type=svg --export-x=%x% --export-y=%y%
    )
)

REM Open the temporary SVG file in Inkscape
%INKSCAPE% %TMP_SVG%
