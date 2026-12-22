@echo off
rem Builds and runs the host tests and the host-runnable examples with Visual Studio 2022 (Build Tools or Community).
rem Usage: tests\host\build_msvc.bat
setlocal
set VCVARS=%ProgramFiles(x86)%\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat
if not exist "%VCVARS%" set VCVARS=%ProgramFiles%\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat
call "%VCVARS%" >nul || exit /b 1
cd /d "%~dp0"
if not exist out mkdir out
set CL_FLAGS=/nologo /std:c++17 /W4 /WX /EHsc /D_CRT_SECURE_NO_WARNINGS /I..\..\include /I..\..\examples /Foout\
cl %CL_FLAGS% test_main.cpp /Fe:out\nxci_tests.exe || exit /b 1
cl %CL_FLAGS% ..\..\examples\input-mapping\export_manifest.cpp /Fe:out\export_manifest.exe || exit /b 1
cl %CL_FLAGS% ..\..\examples\controller-settings\controls_screen.cpp /Fe:out\controls_screen.exe || exit /b 1
cl %CL_FLAGS% ..\..\examples\prompt-selection\first_launch.cpp /Fe:out\first_launch.exe || exit /b 1
out\nxci_tests.exe || exit /b 1
out\export_manifest.exe > out\generated_manifest.json || exit /b 1
out\controls_screen.exe > out\controls_screen.txt || exit /b 1
out\first_launch.exe > out\first_launch.txt || exit /b 1
echo examples built and run: see tests\host\out
