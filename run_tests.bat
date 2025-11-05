@echo off
REM NPM Package Analyzer - Test Runner Script

echo.
echo ========================================
echo Running NPM Package Analyzer Tests
echo ========================================
echo.

if "%1"=="quick" (
    echo Running quick test...
    python -m unittest test_hash_calculator.TestHashCalculator.test_calculate_file_hash_sha256
    goto :end
)

if "%1"=="verbose" (
    echo Running all tests with verbose output...
    python -m unittest discover -s . -p "test_*.py" -v
    goto :end
)

if "%1"=="-h" goto :help
if "%1"=="--help" goto :help
if "%1"=="/?" goto :help

echo Running all tests...
python -m unittest discover -s . -p "test_*.py"

echo.
echo ========================================
echo Test run complete!
echo ========================================
echo.
goto :end

:help
echo Usage:
echo   run_tests.bat              - Run all tests
echo   run_tests.bat verbose      - Run with verbose output
echo   run_tests.bat quick        - Run a single quick test
echo.
echo Examples:
echo   run_tests.bat
echo   run_tests.bat verbose
echo   run_tests.bat quick
echo.

:end
