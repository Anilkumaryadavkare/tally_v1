@echo off
REM TallyPrime Clone - Quick Start Script for Windows

echo ==========================================
echo TallyPrime Clone - Quick Start
echo ==========================================
echo.

REM Check Python
echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH!
    echo Please install Python 3.8 or higher from python.org
    pause
    exit /b 1
)

python --version
echo.

REM Create virtual environment
echo Creating virtual environment...
if not exist venv (
    python -m venv venv
    echo Virtual environment created.
) else (
    echo Virtual environment already exists.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo Installing Python dependencies...
pip install -r requirements.txt

REM Check for PostgreSQL
echo.
echo Checking for PostgreSQL...
where psql >nul 2>&1
if %errorlevel% equ 0 (
    echo PostgreSQL found!
    set /p setup_pg="Do you want to setup PostgreSQL database? (y/n): "
    
    if /i "%setup_pg%"=="y" (
        echo.
        set /p pg_user="Enter PostgreSQL username [postgres]: "
        if "%pg_user%"=="" set pg_user=postgres
        
        set /p db_name="Enter database name [tallydb]: "
        if "%db_name%"=="" set db_name=tallydb
        
        set /p pg_pass="Enter PostgreSQL password: "
        if "%pg_pass%"=="" set pg_pass=postgres
        
        echo.
        echo Creating database...
        set PGPASSWORD=%pg_pass%
        createdb -U %pg_user% %db_name% 2>nul
        
        echo Setting up schema...
        psql -U %pg_user% -d %db_name% -f schema.sql
        
        echo.
        set /p insert_sample="Do you want to insert sample data? (y/n): "
        if /i "%insert_sample%"=="y" (
            psql -U %pg_user% -d %db_name% -f sample_data.sql
        )
        
        REM Create .env file
        echo.
        echo Creating .env file...
        (
            echo DB_HOST=localhost
            echo DB_PORT=5432
            echo DB_NAME=%db_name%
            echo DB_USER=%pg_user%
            echo DB_PASSWORD=%pg_pass%
        ) > .env
        echo .env file created.
    )
) else (
    echo PostgreSQL not found. Application will use SQLite.
    echo Setting up SQLite database...
    
    if exist tally.db (
        set /p recreate="SQLite database exists. Recreate? (y/n): "
        if /i "%recreate%"=="y" (
            del tally.db
            sqlite3 tally.db < schema_sqlite.sql
            echo SQLite database created.
        )
    ) else (
        sqlite3 tally.db < schema_sqlite.sql
        echo SQLite database created.
    )
)

REM Check required files
echo.
echo Checking required files...
if exist main.py (echo [OK] main.py found) else (echo [ERROR] main.py missing! & pause & exit /b 1)
if exist config.py (echo [OK] config.py found) else (echo [ERROR] config.py missing! & pause & exit /b 1)
if exist requirements.txt (echo [OK] requirements.txt found) else (echo [ERROR] requirements.txt missing! & pause & exit /b 1)

echo.
echo ==========================================
echo Setup Complete!
echo ==========================================
echo.
echo To run the application:
echo 1. Activate virtual environment: venv\Scripts\activate
echo 2. Run application: python main.py
echo.
echo Keyboard Shortcuts:
echo   F3  - Select Company
echo   F5  - Payment Voucher
echo   F6  - Receipt Voucher
echo   F7  - Journal Voucher
echo   F8  - Sales Voucher
echo   F9  - Purchase Voucher
echo.

REM Ask if user wants to run now
set /p run_now="Do you want to run the application now? (y/n): "
if /i "%run_now%"=="y" (
    echo.
    echo Starting TallyPrime Clone...
    python main.py
)

pause