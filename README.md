# TallyPrime Clone - Desktop Accounting Application

A fully-featured desktop accounting application built with Python and PyQt6, replicating the TallyPrime interface and workflow with complete double-entry bookkeeping functionality.

## Features

### Core Functionality
- **Gateway of Tally Interface** - Authentic TallyPrime-style main screen
- **Company Management** - Create and manage multiple companies
- **Master Data Management** - Create and manage ledgers, groups, stock items
- **Voucher Entry** - Support for all standard voucher types:
  - Payment (F5)
  - Receipt (F6)
  - Contra (F4)
  - Journal (F7)
  - Sales (F8)
  - Purchase (F9)
  - Credit Note
  - Debit Note
- **Reports** - Balance Sheet, Profit & Loss, Trial Balance, Day Book
- **GST Compliance** - GSTIN tracking, GST calculations
- **Keyboard Navigation** - Full keyboard shortcuts like TallyPrime
- **Double-Entry Accounting** - Automatic validation of debit/credit balance

### Technical Features
- PostgreSQL database with SQLite fallback
- Normalized database schema
- Real-time ledger balance updates via triggers
- Multi-company support
- Type-hinted Python code
- Modular architecture

## Prerequisites

- Python 3.8 or higher
- PostgreSQL 12+ (optional, falls back to SQLite)
- 4GB RAM minimum
- Windows/Linux/macOS

## Installation

### Step 1: Install Python Dependencies

```bash
# Clone or download the project
cd tally-prime-clone

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Setup PostgreSQL Database

#### Option A: Using PostgreSQL (Recommended)

1. **Install PostgreSQL:**
   - Windows: Download from https://www.postgresql.org/download/windows/
   - Linux: `sudo apt-get install postgresql postgresql-contrib`
   - Mac: `brew install postgresql`

2. **Create Database:**
```bash
# Login to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE tallydb;

# Exit
\q
```

3. **Initialize Schema:**
```bash
# Run schema creation
psql -U postgres -d tallydb -f schema.sql

# Insert sample data (optional)
psql -U postgres -d tallydb -f sample_data.sql
```

#### Option B: Using SQLite (Automatic Fallback)

If PostgreSQL is not available, the application automatically uses SQLite. You'll need to adapt the schema:

```bash
# Create SQLite database
sqlite3 tally.db < schema_sqlite.sql
```

### Step 3: Configure Database Connection

Edit `config.py` or set environment variables:

```bash
# Using environment variables
export DB_HOST=localhost
export DB_PORT=5432
export DB_NAME=tallydb
export DB_USER=postgres
export DB_PASSWORD=your_password

# Or create .env file
cat > .env << EOF
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tallydb
DB_USER=postgres
DB_PASSWORD=your_password
EOF
```

### Step 4: Run the Application

```bash
python main.py
```

## Usage Guide

### First Time Setup

1. **Launch Application** - Run `python main.py`
2. **Select/Create Company** - Press `F3` or click "K: Company"
3. **Create Company** - Fill in company details:
   - Company Name
   - Address
   - Financial Year dates
4. **Create Ledgers** - Navigate to "Create / Alter Masters" > "Create Ledger"

### Keyboard Shortcuts

#### Function Keys
- `F1` - Help
- `F2` - Change Date
- `F3` - Select Company
- `F4` - Contra Voucher
- `F5` - Payment Voucher
- `F6` - Receipt Voucher
- `F7` - Journal Voucher
- `F8` - Sales Voucher
- `F9` - Purchase Voucher
- `Alt+F1` - Toggle Detail View

#### Navigation Keys
- `K` - Company menu
- `Y` - Data menu
- `G` - Go To menu
- `Ctrl+A` - Accept/Save

### Creating a Ledger

1. Press `F3` to select company
2. Navigate to "Create / Alter Masters"
3. Select "Create Ledger"
4. Fill in details:
   - Name: Ledger name (required)
   - Under: Select group (Sundry Debtors, Bank Accounts, etc.)
   - Mailing Name: Optional
   - Address: Optional
   - GSTIN: GST number (if applicable)
   - State: Select state
   - Opening Balance: Initial balance
   - Balance Type: Debit or Credit
5. Press `Ctrl+A` to save

### Recording a Payment Voucher

1. Press `F5` or navigate to Vouchers > Payment
2. Enter details:
   - Date: Transaction date
   - Voucher No: Auto-generated
   - Narration: Description
3. Add entries:
   - Press `F2` to add entry
   - Select expense ledger (Debit)
   - Select payment method ledger (Credit)
   - Enter amounts
4. Verify: Total Debit = Total Credit
5. Press `Ctrl+A` to save

### Recording a Sales Transaction

1. Press `F8` or navigate to Vouchers > Sales
2. Enter customer details and items
3. System automatically calculates:
   - CGST (Central GST)
   - SGST (State GST)
   - Total amount
4. Save with `Ctrl+A`

### Viewing Reports

1. From main menu, select report type:
   - **Balance Sheet** - Assets & Liabilities position
   - **Profit & Loss** - Income & Expenses summary
   - **Day Book** - Daily transaction summary
   - **Trial Balance** - All ledger balances
2. Select date range
3. Click "Refresh" to generate report

## Database Schema Overview

### Core Tables

- **companies** - Company master data
- **ledgers** - Account ledgers (Chart of Accounts)
- **account_groups** - Ledger groupings
- **voucher_types** - Transaction types
- **vouchers** - Transaction headers
- **voucher_entries** - Transaction details (double-entry)
- **stock_items** - Inventory items
- **gst_details** - GST-specific information
- **cost_centers** - Cost/profit center tracking

### Key Views

- **trial_balance** - Aggregated ledger balances
- **day_book** - Daily transaction listing

## Project Structure

```
tally-prime-clone/
├── main.py              # Main application file
├── config.py            # Configuration settings
├── schema.sql           # PostgreSQL database schema
├── sample_data.sql      # Sample data for testing
├── requirements.txt     # Python dependencies
├── README.md           # This file
└── .env                # Environment variables (create this)
```

## Troubleshooting

### Database Connection Issues

**Problem:** Cannot connect to PostgreSQL
```
Solution:
1. Check PostgreSQL is running:
   - Windows: Services > PostgreSQL
   - Linux: sudo systemctl status postgresql
2. Verify credentials in config.py
3. Check firewall settings (port 5432)
4. Application will fallback to SQLite automatically
```

### Missing Dependencies

**Problem:** `ModuleNotFoundError`
```
Solution:
pip install -r requirements.txt --upgrade
```

### PyQt6 Installation Issues

**Problem:** PyQt6 fails to install
```
Solution (Windows):
pip install PyQt6 --prefer-binary

Solution (Linux):
sudo apt-get install python3-pyqt6
```

### Schema Creation Errors

**Problem:** SQL errors during schema creation
```
Solution:
1. Ensure database exists: CREATE DATABASE tallydb;
2. Check PostgreSQL version (12+)
3. Run with verbose output:
   psql -U postgres -d tallydb -f schema.sql -v ON_ERROR_STOP=1
```

## Advanced Configuration

### Multi-User Setup

1. Use PostgreSQL (not SQLite)
2. Configure proper user permissions:
```sql
CREATE USER tally_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE tallydb TO tally_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO tally_user;
```

### Backup & Restore

**Backup:**
```bash
pg_dump -U postgres tallydb > backup_$(date +%Y%m%d).sql
```

**Restore:**
```bash
psql -U postgres tallydb < backup_20241025.sql
```

### Custom Voucher Types

Add custom voucher types via SQL:
```sql
INSERT INTO voucher_types (company_id, name, abbreviation)
VALUES (1, 'Delivery Note', 'DN');
```

## Development

### Code Structure

- **DatabaseManager** - Handles all database operations
- **GatewayOfTally** - Main window (QMainWindow)
- **CompanyDialog** - Company selection
- **LedgerDialog** - Ledger creation/editing
- **VoucherDialog** - Voucher entry
- **ReportDialog** - Report generation

### Adding New Features

1. Create dialog class inheriting from QDialog
2. Add database queries using DatabaseManager
3. Register keyboard shortcuts in GatewayOfTally
4. Update menu options list

## Known Limitations

- Stock tracking is basic (placeholder)
- No batch/serial number tracking
- Limited report customization
- No data export to Excel yet
- No email integration
- Single currency per company

## Future Enhancements

- [ ] Excel export functionality
- [ ] Advanced inventory management
- [ ] Manufacturing modules
- [ ] Payroll integration
- [ ] TDS/TCS calculations
- [ ] E-invoicing integration
- [ ] Multi-currency support
- [ ] Cloud sync
- [ ] Mobile companion app

## License

This is an educational project. TallyPrime is a trademark of Tally Solutions Pvt. Ltd.

## Support

For issues and questions:
- Check troubleshooting section
- Review sample_data.sql for examples
- Ensure PostgreSQL is properly configured

## Credits

Built with:
- Python 3.x
- PyQt6 - GUI framework
- PostgreSQL - Database
- psycopg2 - PostgreSQL adapter

## Version History

### v1.0.0 (2024-10-25)
- Initial release
- Core accounting functionality
- TallyPrime-style interface
- PostgreSQL/SQLite support
- Basic GST compliance