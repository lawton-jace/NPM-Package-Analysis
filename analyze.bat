@echo off
REM NPM Package Analyzer - Quick Launch Script
REM Usage: analyze.bat <package-name> [version] [compare-version]

echo.
echo ========================================
echo NPM Package Analyzer
echo ========================================
echo.

if "%1"=="" (
    echo Usage:
    echo   analyze.bat ^<package-name^>                    - Analyze latest version
    echo   analyze.bat ^<package-name^> ^<version^>         - Analyze specific version
    echo   analyze.bat ^<package-name^> ^<version^> ^<old^>  - Compare two versions
    echo.
    echo Examples:
    echo   analyze.bat lodash
    echo   analyze.bat lodash 4.17.21
    echo   analyze.bat lodash 4.17.21 4.17.20
    echo.
    goto :end
)

if "%3"=="" (
    if "%2"=="" (
        echo Analyzing latest version of %1...
        python main.py analyze %1
    ) else (
        echo Analyzing %1 version %2...
        python main.py analyze %1 --version %2
    )
) else (
    echo Comparing %1 versions %2 and %3...
    python main.py analyze %1 --version %2 --compare-with %3
)

echo.
echo ========================================
echo Done! Check the reports folder for HTML dashboard.
echo ========================================
echo.

:end
