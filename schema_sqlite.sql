-- TallyPrime Clone Database Schema
-- SQLite Version (for single-user mode)

-- Drop existing tables (for clean setup)
DROP TABLE IF EXISTS voucher_entries;
DROP TABLE IF EXISTS vouchers;
DROP TABLE IF EXISTS voucher_types;
DROP TABLE IF EXISTS gst_details;
DROP TABLE IF EXISTS ledgers;
DROP TABLE IF EXISTS account_groups;
DROP TABLE IF EXISTS stock_items;
DROP TABLE IF EXISTS cost_centers;
DROP TABLE IF EXISTS cost_allocations;
DROP TABLE IF EXISTS companies;

-- Companies table
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    address TEXT,
    financial_year_from DATE NOT NULL,
    financial_year_to DATE NOT NULL,
    base_currency VARCHAR(10) DEFAULT 'INR',
    books_beginning_from DATE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Account Groups (Chart of Accounts)
CREATE TABLE account_groups (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    parent_group_id INTEGER REFERENCES account_groups(id),
    is_primary INTEGER DEFAULT 0,
    affects_gross_profit INTEGER DEFAULT 0,
    nature VARCHAR(50) CHECK (nature IN ('Assets', 'Liabilities', 'Income', 'Expenses')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, name)
);

-- Ledgers (Accounts)
CREATE TABLE ledgers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    alias VARCHAR(255),
    group_name VARCHAR(255) NOT NULL,
    group_id INTEGER REFERENCES account_groups(id),
    mailing_name VARCHAR(255),
    address TEXT,
    country VARCHAR(100) DEFAULT 'India',
    state VARCHAR(100),
    pincode VARCHAR(20),
    phone VARCHAR(50),
    email VARCHAR(255),
    gstin VARCHAR(15),
    pan VARCHAR(10),
    opening_balance REAL DEFAULT 0.00,
    current_balance REAL DEFAULT 0.00,
    credit_limit REAL DEFAULT 0.00,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, name)
);

-- GST Details (for ledgers)
CREATE TABLE gst_details (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ledger_id INTEGER REFERENCES ledgers(id) ON DELETE CASCADE,
    gstin VARCHAR(15) NOT NULL,
    registration_type VARCHAR(50),
    gst_rate REAL,
    state_code VARCHAR(2),
    is_rcm_applicable INTEGER DEFAULT 0,
    hsn_sac_code VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ledger_id)
);

-- Voucher Types
CREATE TABLE voucher_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    abbreviation VARCHAR(20),
    is_active INTEGER DEFAULT 1,
    method_of_voucher_numbering VARCHAR(50) DEFAULT 'Automatic',
    use_effective_dates INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, name)
);

-- Vouchers (Transaction Headers)
CREATE TABLE vouchers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    voucher_type_id INTEGER REFERENCES voucher_types(id),
    voucher_number VARCHAR(50) NOT NULL,
    voucher_date DATE NOT NULL,
    effective_date DATE,
    reference_number VARCHAR(100),
    reference_date DATE,
    narration TEXT,
    total_amount REAL DEFAULT 0.00,
    is_cancelled INTEGER DEFAULT 0,
    is_optional INTEGER DEFAULT 0,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, voucher_type_id, voucher_number)
);

-- Voucher Entries (Transaction Details - Double Entry)
CREATE TABLE voucher_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voucher_id INTEGER REFERENCES vouchers(id) ON DELETE CASCADE,
    ledger_id INTEGER REFERENCES ledgers(id),
    debit_amount REAL DEFAULT 0.00,
    credit_amount REAL DEFAULT 0.00,
    amount_forex REAL,
    currency VARCHAR(10),
    exchange_rate REAL,
    narration TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CHECK (debit_amount >= 0 AND credit_amount >= 0),
    CHECK (NOT (debit_amount > 0 AND credit_amount > 0))
);

-- Stock Items (for inventory management)
CREATE TABLE stock_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    alias VARCHAR(255),
    parent_group VARCHAR(100),
    category VARCHAR(100),
    unit VARCHAR(50) DEFAULT 'Nos',
    opening_stock REAL DEFAULT 0.000,
    opening_value REAL DEFAULT 0.00,
    opening_rate REAL,
    current_stock REAL DEFAULT 0.000,
    minimum_level REAL,
    maximum_level REAL,
    reorder_level REAL,
    hsn_code VARCHAR(20),
    gst_rate REAL,
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, name)
);

-- Cost Centers (for cost tracking)
CREATE TABLE cost_centers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER REFERENCES companies(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    parent_center_id INTEGER REFERENCES cost_centers(id),
    category VARCHAR(100),
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(company_id, name)
);

-- Cost Allocations (linking vouchers to cost centers)
CREATE TABLE cost_allocations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voucher_entry_id INTEGER REFERENCES voucher_entries(id) ON DELETE CASCADE,
    cost_center_id INTEGER REFERENCES cost_centers(id),
    amount REAL NOT NULL,
    percentage REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_ledgers_company ON ledgers(company_id);
CREATE INDEX idx_ledgers_group ON ledgers(group_name);
CREATE INDEX idx_vouchers_company ON vouchers(company_id);
CREATE INDEX idx_vouchers_date ON vouchers(voucher_date);
CREATE INDEX idx_vouchers_type ON vouchers(voucher_type_id);
CREATE INDEX idx_voucher_entries_voucher ON voucher_entries(voucher_id);
CREATE INDEX idx_voucher_entries_ledger ON voucher_entries(ledger_id);
CREATE INDEX idx_stock_items_company ON stock_items(company_id);

-- Triggers for updating timestamps
CREATE TRIGGER update_companies_timestamp 
AFTER UPDATE ON companies
BEGIN
    UPDATE companies SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER update_ledgers_timestamp 
AFTER UPDATE ON ledgers
BEGIN
    UPDATE ledgers SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER update_vouchers_timestamp 
AFTER UPDATE ON vouchers
BEGIN
    UPDATE vouchers SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

CREATE TRIGGER update_stock_items_timestamp 
AFTER UPDATE ON stock_items
BEGIN
    UPDATE stock_items SET updated_at = CURRENT_TIMESTAMP WHERE id = NEW.id;
END;

-- Trigger to update ledger balances on voucher entry
CREATE TRIGGER update_ledger_balance_insert
AFTER INSERT ON voucher_entries
BEGIN
    UPDATE ledgers 
    SET current_balance = current_balance + (NEW.debit_amount - NEW.credit_amount)
    WHERE id = NEW.ledger_id;
END;

CREATE TRIGGER update_ledger_balance_update
AFTER UPDATE ON voucher_entries
BEGIN
    UPDATE ledgers 
    SET current_balance = current_balance - (OLD.debit_amount - OLD.credit_amount) + (NEW.debit_amount - NEW.credit_amount)
    WHERE id = NEW.ledger_id;
END;

CREATE TRIGGER update_ledger_balance_delete
AFTER DELETE ON voucher_entries
BEGIN
    UPDATE ledgers 
    SET current_balance = current_balance - (OLD.debit_amount - OLD.credit_amount)
    WHERE id = OLD.ledger_id;
END;

-- Views for reporting

-- Trial Balance View
CREATE VIEW trial_balance AS
SELECT 
    l.company_id,
    l.id as ledger_id,
    l.name as ledger_name,
    l.group_name,
    l.opening_balance,
    COALESCE(SUM(ve.debit_amount), 0) as total_debit,
    COALESCE(SUM(ve.credit_amount), 0) as total_credit,
    l.opening_balance + COALESCE(SUM(ve.debit_amount - ve.credit_amount), 0) as closing_balance
FROM ledgers l
LEFT JOIN voucher_entries ve ON l.id = ve.ledger_id
GROUP BY l.id, l.company_id, l.name, l.group_name, l.opening_balance;

-- Day Book View
CREATE VIEW day_book AS
SELECT 
    v.id as voucher_id,
    v.company_id,
    v.voucher_date,
    vt.name as voucher_type,
    v.voucher_number,
    v.narration,
    v.total_amount,
    l.name as ledger_name,
    ve.debit_amount,
    ve.credit_amount
FROM vouchers v
JOIN voucher_types vt ON v.voucher_type_id = vt.id
JOIN voucher_entries ve ON v.id = ve.voucher_id
JOIN ledgers l ON ve.ledger_id = l.id
ORDER BY v.voucher_date DESC, v.id, ve.id;