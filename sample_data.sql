-- Sample Data for TallyPrime Clone
-- Insert after running schema.sql

-- Insert sample company
INSERT INTO companies (name, address, financial_year_from, financial_year_to, base_currency)
VALUES 
('ABC Industries Ltd.', '123 Business Park, Mumbai, Maharashtra, India', '2024-04-01', '2025-03-31', 'INR'),
('XYZ Traders', '456 Market Street, Delhi, India', '2024-04-01', '2025-03-31', 'INR');

-- Insert default account groups (Primary Groups)
INSERT INTO account_groups (company_id, name, parent_group_id, is_primary, nature)
VALUES 
(1, 'Capital Account', NULL, TRUE, 'Liabilities'),
(1, 'Current Assets', NULL, TRUE, 'Assets'),
(1, 'Current Liabilities', NULL, TRUE, 'Liabilities'),
(1, 'Fixed Assets', NULL, TRUE, 'Assets'),
(1, 'Loans (Liability)', NULL, TRUE, 'Liabilities'),
(1, 'Sundry Creditors', NULL, TRUE, 'Liabilities'),
(1, 'Sundry Debtors', NULL, TRUE, 'Assets'),
(1, 'Purchase Accounts', NULL, TRUE, 'Expenses'),
(1, 'Sales Accounts', NULL, TRUE, 'Income'),
(1, 'Direct Expenses', NULL, TRUE, 'Expenses'),
(1, 'Direct Incomes', NULL, TRUE, 'Income'),
(1, 'Indirect Expenses', NULL, TRUE, 'Expenses'),
(1, 'Indirect Incomes', NULL, TRUE, 'Income'),
(1, 'Bank Accounts', NULL, TRUE, 'Assets'),
(1, 'Cash-in-Hand', NULL, TRUE, 'Assets'),
(1, 'Duties & Taxes', NULL, TRUE, 'Liabilities');

-- Insert sample ledgers for company 1
INSERT INTO ledgers (company_id, name, group_name, mailing_name, address, state, gstin, opening_balance)
VALUES 
-- Assets
(1, 'Cash', 'Cash-in-Hand', 'Cash Account', 'Head Office', 'Maharashtra', '', 50000.00),
(1, 'HDFC Bank', 'Bank Accounts', 'HDFC Bank Ltd', 'Branch: Andheri, Mumbai', 'Maharashtra', '', 250000.00),
(1, 'State Bank of India', 'Bank Accounts', 'State Bank of India', 'Branch: Fort, Mumbai', 'Maharashtra', '', 150000.00),

-- Capital
(1, 'Capital Account', 'Capital Account', 'Owner Capital', '', 'Maharashtra', '', -450000.00),

-- Debtors
(1, 'Reliance Retail Ltd', 'Sundry Debtors', 'Reliance Retail Ltd', '234 Corporate Tower, Mumbai', 'Maharashtra', '27AABCR1234F1Z5', 75000.00),
(1, 'Future Group', 'Sundry Debtors', 'Future Group', '567 Business Plaza, Navi Mumbai', 'Maharashtra', '27AABCF5678G1Z8', 45000.00),
(1, 'Big Bazaar', 'Sundry Debtors', 'Big Bazaar', '890 Mall Road, Pune', 'Maharashtra', '27AABCB9012H1Z3', 0.00),

-- Creditors
(1, 'Suppliers India Pvt Ltd', 'Sundry Creditors', 'Suppliers India', '123 Industrial Estate, Mumbai', 'Maharashtra', '27AABCS1234K1Z9', -35000.00),
(1, 'Wholesale Traders', 'Sundry Creditors', 'Wholesale Traders', '456 Market Yard, Thane', 'Maharashtra', '27AABCW5678L1Z2', -28000.00),

-- Sales
(1, 'Sales Account', 'Sales Accounts', 'Sales', '', 'Maharashtra', '', 0.00),
(1, 'Sales Returns', 'Sales Accounts', 'Sales Returns', '', 'Maharashtra', '', 0.00),

-- Purchase
(1, 'Purchase Account', 'Purchase Accounts', 'Purchase', '', 'Maharashtra', '', 0.00),
(1, 'Purchase Returns', 'Purchase Accounts', 'Purchase Returns', '', 'Maharashtra', '', 0.00),

-- Expenses
(1, 'Salary & Wages', 'Direct Expenses', 'Salary Expenses', '', 'Maharashtra', '', 0.00),
(1, 'Rent Expense', 'Indirect Expenses', 'Rent', '', 'Maharashtra', '', 0.00),
(1, 'Electricity Charges', 'Indirect Expenses', 'Electricity', '', 'Maharashtra', '', 0.00),
(1, 'Telephone Expenses', 'Indirect Expenses', 'Telephone', '', 'Maharashtra', '', 0.00),
(1, 'Transport Charges', 'Direct Expenses', 'Transport', '', 'Maharashtra', '', 0.00),
(1, 'Freight Outward', 'Direct Expenses', 'Freight', '', 'Maharashtra', '', 0.00),

-- Income
(1, 'Interest Received', 'Indirect Incomes', 'Interest Income', '', 'Maharashtra', '', 0.00),
(1, 'Commission Received', 'Indirect Incomes', 'Commission', '', 'Maharashtra', '', 0.00),

-- GST Accounts
(1, 'CGST Payable', 'Duties & Taxes', 'CGST', '', 'Maharashtra', '', 0.00),
(1, 'SGST Payable', 'Duties & Taxes', 'SGST', '', 'Maharashtra', '', 0.00),
(1, 'IGST Payable', 'Duties & Taxes', 'IGST', '', 'Maharashtra', '', 0.00),
(1, 'CGST Receivable', 'Duties & Taxes', 'CGST Input', '', 'Maharashtra', '', 0.00),
(1, 'SGST Receivable', 'Duties & Taxes', 'SGST Input', '', 'Maharashtra', '', 0.00),
(1, 'IGST Receivable', 'Duties & Taxes', 'IGST Input', '', 'Maharashtra', '', 0.00);

-- Insert voucher types
INSERT INTO voucher_types (company_id, name, abbreviation, is_active)
VALUES 
(1, 'Payment', 'PMT', TRUE),
(1, 'Receipt', 'RCT', TRUE),
(1, 'Contra', 'CNT', TRUE),
(1, 'Journal', 'JNL', TRUE),
(1, 'Sales', 'SLS', TRUE),
(1, 'Purchase', 'PUR', TRUE),
(1, 'Credit Note', 'CRN', TRUE),
(1, 'Debit Note', 'DBN', TRUE);

-- Insert sample vouchers

-- Sample Payment Voucher
INSERT INTO vouchers (company_id, voucher_type_id, voucher_number, voucher_date, narration, total_amount)
VALUES (1, 1, '1', '2024-10-01', 'Paid rent for October 2024', 25000.00);

-- Voucher entries for Payment
INSERT INTO voucher_entries (voucher_id, ledger_id, debit_amount, credit_amount)
VALUES 
(1, (SELECT id FROM ledgers WHERE name = 'Rent Expense' AND company_id = 1), 25000.00, 0.00),
(1, (SELECT id FROM ledgers WHERE name = 'Cash' AND company_id = 1), 0.00, 25000.00);

-- Sample Receipt Voucher
INSERT INTO vouchers (company_id, voucher_type_id, voucher_number, voucher_date, narration, total_amount)
VALUES (1, 2, '1', '2024-10-02', 'Received payment from Reliance Retail Ltd', 50000.00);

-- Voucher entries for Receipt
INSERT INTO voucher_entries (voucher_id, ledger_id, debit_amount, credit_amount)
VALUES 
(2, (SELECT id FROM ledgers WHERE name = 'Cash' AND company_id = 1), 50000.00, 0.00),
(2, (SELECT id FROM ledgers WHERE name = 'Reliance Retail Ltd' AND company_id = 1), 0.00, 50000.00);

-- Sample Contra Voucher (Cash to Bank)
INSERT INTO vouchers (company_id, voucher_type_id, voucher_number, voucher_date, narration, total_amount)
VALUES (1, 3, '1', '2024-10-03', 'Cash deposited to HDFC Bank', 20000.00);

-- Voucher entries for Contra
INSERT INTO voucher_entries (voucher_id, ledger_id, debit_amount, credit_amount)
VALUES 
(3, (SELECT id FROM ledgers WHERE name = 'HDFC Bank' AND company_id = 1), 20000.00, 0.00),
(3, (SELECT id FROM ledgers WHERE name = 'Cash' AND company_id = 1), 0.00, 20000.00);

-- Sample Journal Voucher
INSERT INTO vouchers (company_id, voucher_type_id, voucher_number, voucher_date, narration, total_amount)
VALUES (1, 4, '1', '2024-10-04', 'Adjustment entry for depreciation', 10000.00);

-- Voucher entries for Journal
INSERT INTO voucher_entries (voucher_id, ledger_id, debit_amount, credit_amount)
VALUES 
(4, (SELECT id FROM ledgers WHERE name = 'Rent Expense' AND company_id = 1), 10000.00, 0.00),
(4, (SELECT id FROM ledgers WHERE name = 'Capital Account' AND company_id = 1), 0.00, 10000.00);

-- Sample Sales Voucher
INSERT INTO vouchers (company_id, voucher_type_id, voucher_number, voucher_date, narration, total_amount)
VALUES (1, 5, '1', '2024-10-05', 'Sale to Future Group - Invoice #INV001', 100000.00);

-- Voucher entries for Sales (with GST)
INSERT INTO voucher_entries (voucher_id, ledger_id, debit_amount, credit_amount)
VALUES 
(5, (SELECT id FROM ledgers WHERE name = 'Future Group' AND company_id = 1), 118000.00, 0.00),
(5, (SELECT id FROM ledgers WHERE name = 'Sales Account' AND company_id = 1), 0.00, 100000.00),
(5, (SELECT id FROM ledgers WHERE name = 'CGST Payable' AND company_id = 1), 0.00, 9000.00),
(5, (SELECT id FROM ledgers WHERE name = 'SGST Payable' AND company_id = 1), 0.00, 9000.00);

-- Sample Purchase Voucher
INSERT INTO vouchers (company_id, voucher_type_id, voucher_number, voucher_date, narration, total_amount)
VALUES (1, 6, '1', '2024-10-06', 'Purchase from Suppliers India - Bill #BILL001', 60000.00);

-- Voucher entries for Purchase (with GST)
INSERT INTO voucher_entries (voucher_id, ledger_id, debit_amount, credit_amount)
VALUES 
(6, (SELECT id FROM ledgers WHERE name = 'Purchase Account' AND company_id = 1), 60000.00, 0.00),
(6, (SELECT id FROM ledgers WHERE name = 'CGST Receivable' AND company_id = 1), 5400.00, 0.00),
(6, (SELECT id FROM ledgers WHERE name = 'SGST Receivable' AND company_id = 1), 5400.00, 0.00),
(6, (SELECT id FROM ledgers WHERE name = 'Suppliers India Pvt Ltd' AND company_id = 1), 0.00, 70800.00);

-- Insert sample stock items
INSERT INTO stock_items (company_id, name, parent_group, unit, opening_stock, opening_rate, current_stock, hsn_code, gst_rate)
VALUES 
(1, 'Product A', 'Raw Materials', 'Kg', 100.000, 500.00, 100.000, '1234', 18.00),
(1, 'Product B', 'Finished Goods', 'Nos', 50.000, 1200.00, 50.000, '5678', 18.00),
(1, 'Product C', 'Trading Goods', 'Pcs', 200.000, 250.00, 200.000, '9012', 12.00),
(1, 'Raw Material X', 'Raw Materials', 'Litre', 500.000, 80.00, 500.000, '3456', 5.00),
(1, 'Component Y', 'Components', 'Nos', 1000.000, 45.00, 1000.000, '7890', 18.00);

-- Insert sample cost centers
INSERT INTO cost_centers (company_id, name, category)
VALUES 
(1, 'Mumbai Branch', 'Branch'),
(1, 'Delhi Branch', 'Branch'),
(1, 'Sales Department', 'Department'),
(1, 'Production Department', 'Department'),
(1, 'Admin Department', 'Department');

-- Update ledger current balances (will be auto-calculated by trigger, but setting initial values)
UPDATE ledgers SET current_balance = opening_balance WHERE company_id = 1;

-- Verify data
SELECT 'Companies Created:' as Info, COUNT(*) as Count FROM companies;
SELECT 'Ledgers Created:' as Info, COUNT(*) as Count FROM ledgers WHERE company_id = 1;
SELECT 'Vouchers Created:' as Info, COUNT(*) as Count FROM vouchers WHERE company_id = 1;
SELECT 'Voucher Entries Created:' as Info, COUNT(*) as Count FROM voucher_entries;
SELECT 'Stock Items Created:' as Info, COUNT(*) as Count FROM stock_items WHERE company_id = 1;