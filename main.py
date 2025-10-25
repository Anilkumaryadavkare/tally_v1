"""
TallyPrime Clone - Desktop Accounting Application
Main application entry point
"""

import sys
from typing import Optional
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QMenuBar, QStatusBar, QListWidget, QListWidgetItem,
    QDialog, QLineEdit, QComboBox, QTextEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QFrame, QGridLayout, QDateEdit, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QKeySequence, QShortcut, QColor
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime
from decimal import Decimal


class DatabaseManager:
    """Handles database connections and operations"""
    
    def __init__(self, use_postgres: bool = True):
        self.use_postgres = use_postgres
        self.conn = None
        self.connect()
        self.test_connection()
    
    def connect(self):
        """Establish database connection"""
        try:
            if self.use_postgres:
                self.conn = psycopg2.connect(
                    dbname="tallydb",
                    user="postgres",
                    password="postgres",
                    host="localhost",
                    port="5432"
                )
                print("✓ Connected to PostgreSQL database")
            else:
                import sqlite3
                self.conn = sqlite3.connect("tally.db")
                self.conn.row_factory = sqlite3.Row
                print("✓ Connected to SQLite database")
        except Exception as e:
            print(f"Database connection error: {e}")
            print("Falling back to SQLite...")
            # Fallback to SQLite
            import sqlite3
            self.use_postgres = False
            self.conn = sqlite3.connect("tally.db")
            self.conn.row_factory = sqlite3.Row
            print("✓ Connected to SQLite database (fallback)")
    
    def test_connection(self):
        """Test database connection and tables"""
        try:
            # Test if companies table exists
            result = self.execute("SELECT COUNT(*) as count FROM companies", fetch=True)
            if result:
                print(f"✓ Database tables found. Companies: {result[0]['count']}")
            else:
                print("⚠ Warning: Companies table might be empty or not exist")
        except Exception as e:
            print(f"⚠ Warning: Could not verify database tables: {e}")
            print("  Make sure you have run: psql -U postgres -d tallydb -f schema.sql")
    
    def execute(self, query: str, params: tuple = None, fetch: bool = True):
        """Execute SQL query"""
        try:
            if self.use_postgres:
                cursor = self.conn.cursor(cursor_factory=RealDictCursor)
                cursor.execute(query, params or ())
                if fetch:
                    return cursor.fetchall()
                else:
                    # Check if query has RETURNING clause
                    if 'RETURNING' in query.upper():
                        result = cursor.fetchone()
                        self.conn.commit()
                        return result['id'] if result and 'id' in result else None
                    else:
                        self.conn.commit()
                        return cursor.rowcount
            else:
                # SQLite
                cursor = self.conn.cursor()
                # Replace PostgreSQL placeholders with SQLite placeholders
                query_sqlite = query.replace('%s', '?').split('RETURNING')[0].strip()
                cursor.execute(query_sqlite, params or ())
                if fetch:
                    columns = [desc[0] for desc in cursor.description] if cursor.description else []
                    rows = cursor.fetchall()
                    return [dict(zip(columns, row)) for row in rows]
                else:
                    self.conn.commit()
                    return cursor.lastrowid
        except Exception as e:
            print(f"Query error: {e}")
            print(f"Query: {query}")
            print(f"Params: {params}")
            self.conn.rollback()
            return None


class CompanyDialog(QDialog):
    """Dialog for company selection/creation"""
    
    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.selected_company = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Select Company")
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("Select Company")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Company list
        self.company_list = QListWidget()
        self.load_companies()
        self.company_list.itemDoubleClicked.connect(self.select_company)
        layout.addWidget(self.company_list)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_select = QPushButton("Select")
        btn_select.clicked.connect(self.select_company)
        btn_create = QPushButton("Create New")
        btn_create.clicked.connect(self.create_company)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        
        btn_layout.addWidget(btn_select)
        btn_layout.addWidget(btn_create)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def load_companies(self):
        """Load companies from database"""
        companies = self.db.execute("SELECT * FROM companies ORDER BY name")
        self.company_list.clear()
        if companies:
            for company in companies:
                item = QListWidgetItem(company['name'])
                item.setData(Qt.ItemDataRole.UserRole, company['id'])
                self.company_list.addItem(item)
    
    def select_company(self):
        """Select current company"""
        current = self.company_list.currentItem()
        if current:
            self.selected_company = current.data(Qt.ItemDataRole.UserRole)
            self.accept()
    
    def create_company(self):
        """Open dialog to create new company"""
        dialog = CreateCompanyDialog(self.db, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_companies()


class CreateCompanyDialog(QDialog):
    """Dialog for creating new company"""
    
    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Create Company")
        layout = QGridLayout()
        
        layout.addWidget(QLabel("Company Name:"), 0, 0)
        self.name_input = QLineEdit()
        layout.addWidget(self.name_input, 0, 1)
        
        layout.addWidget(QLabel("Address:"), 1, 0)
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(60)
        layout.addWidget(self.address_input, 1, 1)
        
        layout.addWidget(QLabel("Financial Year From:"), 2, 0)
        self.fy_from = QDateEdit()
        self.fy_from.setDate(QDate.currentDate())
        layout.addWidget(self.fy_from, 2, 1)
        
        layout.addWidget(QLabel("Financial Year To:"), 3, 0)
        self.fy_to = QDateEdit()
        self.fy_to.setDate(QDate.currentDate().addYears(1))
        layout.addWidget(self.fy_to, 3, 1)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("Save")
        btn_save.clicked.connect(self.save_company)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        
        layout.addLayout(btn_layout, 4, 0, 1, 2)
        self.setLayout(layout)
    
    def save_company(self):
        """Save new company to database"""
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Company name is required")
            return
        
        try:
            if self.db.use_postgres:
                query = """
                    INSERT INTO companies (name, address, financial_year_from, financial_year_to)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                """
            else:
                query = """
                    INSERT INTO companies (name, address, financial_year_from, financial_year_to)
                    VALUES (?, ?, ?, ?)
                """
            
            params = (
                name,
                self.address_input.toPlainText(),
                self.fy_from.date().toString("yyyy-MM-dd"),
                self.fy_to.date().toString("yyyy-MM-dd")
            )
            
            result = self.db.execute(query, params, fetch=False)
            if result is not None:
                QMessageBox.information(self, "Success", "Company created successfully")
                self.accept()
            else:
                QMessageBox.warning(self, "Error", "Failed to create company")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Database error: {str(e)}")
            print(f"Error saving company: {e}")


class LedgerDialog(QDialog):
    """Dialog for creating/editing ledgers"""
    
    def __init__(self, db: DatabaseManager, company_id: int, parent=None):
        super().__init__(parent)
        self.db = db
        self.company_id = company_id
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Create Ledger")
        self.setMinimumWidth(600)
        
        layout = QGridLayout()
        
        # Ledger Name
        layout.addWidget(QLabel("Name:"), 0, 0)
        self.name_input = QLineEdit()
        layout.addWidget(self.name_input, 0, 1)
        
        # Under (Group)
        layout.addWidget(QLabel("Under:"), 1, 0)
        self.group_combo = QComboBox()
        self.load_groups()
        layout.addWidget(self.group_combo, 1, 1)
        
        # Mailing Details
        layout.addWidget(QLabel("Mailing Name:"), 2, 0)
        self.mailing_name = QLineEdit()
        layout.addWidget(self.mailing_name, 2, 1)
        
        layout.addWidget(QLabel("Address:"), 3, 0)
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(60)
        layout.addWidget(self.address_input, 3, 1)
        
        # GST Details
        layout.addWidget(QLabel("GSTIN:"), 4, 0)
        self.gstin_input = QLineEdit()
        layout.addWidget(self.gstin_input, 4, 1)
        
        layout.addWidget(QLabel("State:"), 5, 0)
        self.state_combo = QComboBox()
        self.load_states()
        layout.addWidget(self.state_combo, 5, 1)
        
        # Opening Balance
        layout.addWidget(QLabel("Opening Balance:"), 6, 0)
        self.opening_balance = QDoubleSpinBox()
        self.opening_balance.setRange(-999999999, 999999999)
        self.opening_balance.setDecimals(2)
        layout.addWidget(self.opening_balance, 6, 1)
        
        layout.addWidget(QLabel("Balance Type:"), 7, 0)
        self.balance_type = QComboBox()
        self.balance_type.addItems(["Debit", "Credit"])
        layout.addWidget(self.balance_type, 7, 1)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("Save (Ctrl+A)")
        btn_save.clicked.connect(self.save_ledger)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        
        layout.addLayout(btn_layout, 8, 0, 1, 2)
        self.setLayout(layout)
        
        # Keyboard shortcut
        save_shortcut = QShortcut(QKeySequence("Ctrl+A"), self)
        save_shortcut.activated.connect(self.save_ledger)
    
    def load_groups(self):
        """Load account groups"""
        groups = [
            "Sundry Debtors", "Sundry Creditors", "Cash-in-Hand", "Bank Accounts",
            "Purchase Accounts", "Sales Accounts", "Direct Expenses", "Indirect Expenses",
            "Direct Incomes", "Indirect Incomes", "Capital Account", "Loans (Liability)",
            "Current Assets", "Fixed Assets", "Duties & Taxes"
        ]
        self.group_combo.addItems(groups)
    
    def load_states(self):
        """Load Indian states"""
        states = [
            "Andhra Pradesh", "Telangana", "Karnataka", "Tamil Nadu", "Kerala",
            "Maharashtra", "Gujarat", "Rajasthan", "Uttar Pradesh", "Delhi",
            "West Bengal", "Punjab", "Haryana", "Bihar", "Madhya Pradesh"
        ]
        self.state_combo.addItems(states)
    
    def save_ledger(self):
        """Save ledger to database"""
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Ledger name is required")
            return
        
        opening_balance = self.opening_balance.value()
        if self.balance_type.currentText() == "Credit":
            opening_balance = -opening_balance
        
        try:
            if self.db.use_postgres:
                query = """
                    INSERT INTO ledgers (
                        company_id, name, group_name, mailing_name, address,
                        opening_balance, gstin, state
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """
            else:
                query = """
                    INSERT INTO ledgers (
                        company_id, name, group_name, mailing_name, address,
                        opening_balance, gstin, state
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """
            
            params = (
                self.company_id,
                name,
                self.group_combo.currentText(),
                self.mailing_name.text(),
                self.address_input.toPlainText(),
                opening_balance,
                self.gstin_input.text(),
                self.state_combo.currentText()
            )
            
            result = self.db.execute(query, params, fetch=False)
            if result is not None:
                # Update current_balance to match opening_balance
                update_query = "UPDATE ledgers SET current_balance = opening_balance WHERE id = " + (
                    "%s" if self.db.use_postgres else "?"
                )
                self.db.execute(update_query, (result,), fetch=False)
                
                QMessageBox.information(self, "Success", "Ledger created successfully")
                self.accept()
            else:
                QMessageBox.warning(self, "Error", "Failed to create ledger")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Database error: {str(e)}")
            print(f"Error saving ledger: {e}")


class VoucherDialog(QDialog):
    """Dialog for voucher entry (Payment/Receipt/Journal)"""
    
    def __init__(self, db: DatabaseManager, company_id: int, voucher_type: str, parent=None):
        super().__init__(parent)
        self.db = db
        self.company_id = company_id
        self.voucher_type = voucher_type
        self.entries = []
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(f"{self.voucher_type} Voucher")
        self.setMinimumSize(800, 600)
        
        layout = QVBoxLayout()
        
        # Header
        header_layout = QGridLayout()
        header_layout.addWidget(QLabel("Voucher Type:"), 0, 0)
        header_layout.addWidget(QLabel(self.voucher_type), 0, 1)
        
        header_layout.addWidget(QLabel("Date:"), 0, 2)
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        header_layout.addWidget(self.date_input, 0, 3)
        
        header_layout.addWidget(QLabel("Voucher No:"), 1, 0)
        self.voucher_no = QLineEdit()
        self.voucher_no.setText(self.get_next_voucher_number())
        header_layout.addWidget(self.voucher_no, 1, 1)
        
        header_layout.addWidget(QLabel("Narration:"), 1, 2)
        self.narration = QLineEdit()
        header_layout.addWidget(self.narration, 1, 3)
        
        layout.addLayout(header_layout)
        
        # Entries table
        self.entries_table = QTableWidget()
        self.entries_table.setColumnCount(4)
        self.entries_table.setHorizontalHeaderLabels(["Ledger", "Debit", "Credit", "Action"])
        self.entries_table.horizontalHeader().setStretchLastSection(False)
        layout.addWidget(self.entries_table)
        
        # Add entry button
        btn_add = QPushButton("Add Entry (F2)")
        btn_add.clicked.connect(self.add_entry)
        layout.addWidget(btn_add)
        
        # Totals
        totals_layout = QHBoxLayout()
        totals_layout.addStretch()
        totals_layout.addWidget(QLabel("Total Debit:"))
        self.total_debit = QLabel("0.00")
        totals_layout.addWidget(self.total_debit)
        totals_layout.addWidget(QLabel("Total Credit:"))
        self.total_credit = QLabel("0.00")
        totals_layout.addWidget(self.total_credit)
        layout.addLayout(totals_layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_save = QPushButton("Save (Ctrl+A)")
        btn_save.clicked.connect(self.save_voucher)
        btn_cancel = QPushButton("Cancel")
        btn_cancel.clicked.connect(self.reject)
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        
        # Shortcuts
        QShortcut(QKeySequence("F2"), self).activated.connect(self.add_entry)
        QShortcut(QKeySequence("Ctrl+A"), self).activated.connect(self.save_voucher)
    
    def get_next_voucher_number(self):
        """Get next voucher number"""
        result = self.db.execute(
            "SELECT MAX(voucher_number) as max_no FROM vouchers WHERE company_id = %s",
            (self.company_id,)
        )
        if result and result[0]['max_no']:
            return str(int(result[0]['max_no']) + 1)
        return "1"
    
    def add_entry(self):
        """Add new entry row"""
        row = self.entries_table.rowCount()
        self.entries_table.insertRow(row)
        
        # Ledger combo
        ledger_combo = QComboBox()
        self.load_ledgers(ledger_combo)
        self.entries_table.setCellWidget(row, 0, ledger_combo)
        
        # Debit
        debit_input = QDoubleSpinBox()
        debit_input.setRange(0, 999999999)
        debit_input.setDecimals(2)
        debit_input.valueChanged.connect(self.update_totals)
        self.entries_table.setCellWidget(row, 1, debit_input)
        
        # Credit
        credit_input = QDoubleSpinBox()
        credit_input.setRange(0, 999999999)
        credit_input.setDecimals(2)
        credit_input.valueChanged.connect(self.update_totals)
        self.entries_table.setCellWidget(row, 2, credit_input)
        
        # Remove button
        btn_remove = QPushButton("Remove")
        btn_remove.clicked.connect(lambda: self.remove_entry(row))
        self.entries_table.setCellWidget(row, 3, btn_remove)
    
    def load_ledgers(self, combo: QComboBox):
        """Load ledgers into combo box"""
        ledgers = self.db.execute(
            "SELECT id, name FROM ledgers WHERE company_id = %s ORDER BY name",
            (self.company_id,)
        )
        if ledgers:
            for ledger in ledgers:
                combo.addItem(ledger['name'], ledger['id'])
    
    def remove_entry(self, row: int):
        """Remove entry row"""
        self.entries_table.removeRow(row)
        self.update_totals()
    
    def update_totals(self):
        """Update debit and credit totals"""
        total_debit = 0.0
        total_credit = 0.0
        
        for row in range(self.entries_table.rowCount()):
            debit_widget = self.entries_table.cellWidget(row, 1)
            credit_widget = self.entries_table.cellWidget(row, 2)
            if debit_widget:
                total_debit += debit_widget.value()
            if credit_widget:
                total_credit += credit_widget.value()
        
        self.total_debit.setText(f"{total_debit:.2f}")
        self.total_credit.setText(f"{total_credit:.2f}")
    
    def save_voucher(self):
        """Save voucher to database"""
        # Validate
        if self.entries_table.rowCount() == 0:
            QMessageBox.warning(self, "Error", "Add at least one entry")
            return
        
        total_debit = float(self.total_debit.text())
        total_credit = float(self.total_credit.text())
        
        if abs(total_debit - total_credit) > 0.01:
            QMessageBox.warning(self, "Error", "Debit and Credit must be equal")
            return
        
        try:
            # Get voucher type id
            voucher_type_result = self.db.execute(
                "SELECT id FROM voucher_types WHERE name = " + (
                    "%s" if self.db.use_postgres else "?"
                ),
                (self.voucher_type,)
            )
            if not voucher_type_result:
                QMessageBox.warning(self, "Error", "Voucher type not found")
                return
            
            voucher_type_id = voucher_type_result[0]['id']
            
            # Insert voucher
            if self.db.use_postgres:
                voucher_query = """
                    INSERT INTO vouchers (
                        company_id, voucher_type_id, voucher_number, voucher_date, narration
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    RETURNING id
                """
            else:
                voucher_query = """
                    INSERT INTO vouchers (
                        company_id, voucher_type_id, voucher_number, voucher_date, narration
                    )
                    VALUES (?, ?, ?, ?, ?)
                """
            
            voucher_params = (
                self.company_id,
                voucher_type_id,
                self.voucher_no.text(),
                self.date_input.date().toString("yyyy-MM-dd"),
                self.narration.text()
            )
            
            voucher_id = self.db.execute(voucher_query, voucher_params, fetch=False)
            
            if voucher_id is None:
                QMessageBox.warning(self, "Error", "Failed to create voucher")
                return
            
            # Insert entries
            entry_query = """
                INSERT INTO voucher_entries (
                    voucher_id, ledger_id, debit_amount, credit_amount
                )
                VALUES ({}, {}, {}, {})
            """.format(
                "%s" if self.db.use_postgres else "?",
                "%s" if self.db.use_postgres else "?",
                "%s" if self.db.use_postgres else "?",
                "%s" if self.db.use_postgres else "?"
            )
            
            for row in range(self.entries_table.rowCount()):
                ledger_combo = self.entries_table.cellWidget(row, 0)
                debit_input = self.entries_table.cellWidget(row, 1)
                credit_input = self.entries_table.cellWidget(row, 2)
                
                ledger_id = ledger_combo.currentData()
                debit = debit_input.value()
                credit = credit_input.value()
                
                self.db.execute(entry_query, (voucher_id, ledger_id, debit, credit), fetch=False)
            
            QMessageBox.information(self, "Success", "Voucher saved successfully")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Database error: {str(e)}")
            print(f"Error saving voucher: {e}")


class ReportDialog(QDialog):
    """Dialog for displaying reports (Balance Sheet, P&L, etc.)"""
    
    def __init__(self, db: DatabaseManager, company_id: int, report_type: str, parent=None):
        super().__init__(parent)
        self.db = db
        self.company_id = company_id
        self.report_type = report_type
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle(self.report_type)
        self.setMinimumSize(800, 600)
        
        layout = QVBoxLayout()
        
        # Date range
        date_layout = QHBoxLayout()
        date_layout.addWidget(QLabel("From:"))
        self.from_date = QDateEdit()
        self.from_date.setDate(QDate.currentDate().addMonths(-1))
        date_layout.addWidget(self.from_date)
        
        date_layout.addWidget(QLabel("To:"))
        self.to_date = QDateEdit()
        self.to_date.setDate(QDate.currentDate())
        date_layout.addWidget(self.to_date)
        
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_report)
        date_layout.addWidget(btn_refresh)
        date_layout.addStretch()
        
        layout.addLayout(date_layout)
        
        # Report table
        self.report_table = QTableWidget()
        layout.addWidget(self.report_table)
        
        # Close button
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)
        
        self.setLayout(layout)
        self.load_report()
    
    def load_report(self):
        """Load report data"""
        if self.report_type == "Balance Sheet":
            self.load_balance_sheet()
        elif self.report_type == "Profit & Loss":
            self.load_profit_loss()
        elif self.report_type == "Stock Summary":
            self.load_stock_summary()
    
    def load_balance_sheet(self):
        """Load balance sheet"""
        self.report_table.setColumnCount(2)
        self.report_table.setHorizontalHeaderLabels(["Particulars", "Amount"])
        
        # This is a simplified version - actual implementation would be more complex
        query = """
            SELECT l.name, l.group_name, 
                   COALESCE(SUM(ve.debit_amount - ve.credit_amount), 0) as balance
            FROM ledgers l
            LEFT JOIN voucher_entries ve ON l.id = ve.ledger_id
            WHERE l.company_id = %s
            GROUP BY l.id, l.name, l.group_name
            ORDER BY l.group_name, l.name
        """
        results = self.db.execute(query, (self.company_id,))
        
        if results:
            self.report_table.setRowCount(len(results))
            for i, row in enumerate(results):
                self.report_table.setItem(i, 0, QTableWidgetItem(f"{row['group_name']} - {row['name']}"))
                self.report_table.setItem(i, 1, QTableWidgetItem(f"{float(row['balance']):.2f}"))
    
    def load_profit_loss(self):
        """Load profit & loss statement"""
        self.report_table.setColumnCount(2)
        self.report_table.setHorizontalHeaderLabels(["Particulars", "Amount"])
        
        # Simplified P&L
        self.report_table.setRowCount(1)
        self.report_table.setItem(0, 0, QTableWidgetItem("Profit & Loss calculation coming soon"))
        self.report_table.setItem(0, 1, QTableWidgetItem("0.00"))
    
    def load_stock_summary(self):
        """Load stock summary"""
        self.report_table.setColumnCount(3)
        self.report_table.setHorizontalHeaderLabels(["Item", "Quantity", "Value"])
        
        self.report_table.setRowCount(1)
        self.report_table.setItem(0, 0, QTableWidgetItem("Stock tracking coming soon"))
        self.report_table.setItem(0, 1, QTableWidgetItem("0"))
        self.report_table.setItem(0, 2, QTableWidgetItem("0.00"))


class GatewayOfTally(QMainWindow):
    """Main application window - Gateway of Tally"""
    
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.current_company = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("Gateway of Tally - TallyPrime Clone")
        self.setGeometry(100, 100, 1000, 700)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # Top menu bar simulation
        menu_bar_widget = QFrame()
        menu_bar_widget.setFrameStyle(QFrame.Shape.StyledPanel)
        menu_bar_widget.setStyleSheet("background-color: #2c3e50; color: white; padding: 5px;")
        menu_layout = QHBoxLayout()
        
        menu_items = [
            ("K: Company", self.open_company),
            ("Y: Data", lambda: self.show_message("Data menu")),
            ("Z: Exchange", lambda: self.show_message("Exchange menu")),
            ("G: Go To", lambda: self.show_message("Go To menu")),
            ("O: Import", lambda: self.show_message("Import")),
            ("E: Export", lambda: self.show_message("Export")),
            ("M: Share", lambda: self.show_message("Share")),
            ("P: Print", lambda: self.show_message("Print")),
            ("9: TallyCapital", lambda: self.show_message("TallyCapital"))
        ]
        
        for text, handler in menu_items:
            btn = QPushButton(text)
            btn.setStyleSheet("background-color: #34495e; color: white; border: none; padding: 5px 10px;")
            btn.clicked.connect(handler)
            menu_layout.addWidget(btn)
        
        menu_layout.addStretch()
        menu_bar_widget.setLayout(menu_layout)
        main_layout.addWidget(menu_bar_widget)
        
        # Company name display
        self.company_label = QLabel("No Company Selected - Press F3 to select")
        self.company_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        self.company_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.company_label.setStyleSheet("padding: 10px; background-color: #ecf0f1;")
        main_layout.addWidget(self.company_label)
        
        # Central menu options
        options_layout = QVBoxLayout()
        
        self.option_list = QListWidget()
        self.option_list.setFont(QFont("Arial", 11))
        
        options = [
            ("Create / Alter Masters", self.open_masters),
            ("Vouchers", self.open_vouchers_menu),
            ("Balance Sheet", lambda: self.open_report("Balance Sheet")),
            ("Profit & Loss", lambda: self.open_report("Profit & Loss")),
            ("Stock Summary", lambda: self.open_report("Stock Summary")),
            ("Ratio Analysis", lambda: self.show_message("Ratio Analysis")),
            ("Day Book", lambda: self.show_message("Day Book")),
            ("Cash/Bank Books", lambda: self.show_message("Cash/Bank Books")),
            ("Display More Reports", lambda: self.show_message("More Reports"))
        ]
        
        for text, handler in options:
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, handler)
            self.option_list.addItem(item)
        
        self.option_list.itemDoubleClicked.connect(self.execute_option)
        options_layout.addWidget(self.option_list)
        main_layout.addLayout(options_layout)
        
        # Status bar
        status_bar = self.statusBar()
        status_items = [
            "F1: Help", "F2: Date", "F3: Company", "F4: Contra", "F5: Payment",
            "F6: Receipt", "F7: Journal", "F8: Sales", "F9: Purchase", "Alt+F1: Detail"
        ]
        status_bar.showMessage(" | ".join(status_items))
        
        # Keyboard shortcuts
        QShortcut(QKeySequence("F3"), self).activated.connect(self.open_company)
        QShortcut(QKeySequence("F5"), self).activated.connect(lambda: self.open_voucher("Payment"))
        QShortcut(QKeySequence("F6"), self).activated.connect(lambda: self.open_voucher("Receipt"))
        QShortcut(QKeySequence("F7"), self).activated.connect(lambda: self.open_voucher("Journal"))
        QShortcut(QKeySequence("K"), self).activated.connect(self.open_company)
    
    def execute_option(self, item):
        """Execute the selected menu option"""
        handler = item.data(Qt.ItemDataRole.UserRole)
        if handler:
            handler()
    
    def open_company(self):
        """Open company selection dialog"""
        dialog = CompanyDialog(self.db, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.current_company = dialog.selected_company
            self.load_company_info()
    
    def load_company_info(self):
        """Load and display current company information"""
        if self.current_company:
            result = self.db.execute(
                "SELECT name FROM companies WHERE id = %s",
                (self.current_company,)
            )
            if result:
                self.company_label.setText(f"Company: {result[0]['name']}")
    
    def open_masters(self):
        """Open masters menu"""
        if not self.current_company:
            QMessageBox.warning(self, "Error", "Please select a company first (F3)")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Masters")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        master_list = QListWidget()
        masters = [
            ("Create Ledger", self.create_ledger),
            ("Alter Ledger", lambda: self.show_message("Alter Ledger")),
            ("Create Group", lambda: self.show_message("Create Group")),
            ("Create Stock Item", lambda: self.show_message("Create Stock Item")),
            ("Create Unit", lambda: self.show_message("Create Unit")),
            ("Create Godown", lambda: self.show_message("Create Godown"))
        ]
        
        for text, handler in masters:
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, handler)
            master_list.addItem(item)
        
        master_list.itemDoubleClicked.connect(lambda item: item.data(Qt.ItemDataRole.UserRole)())
        layout.addWidget(master_list)
        
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def create_ledger(self):
        """Open ledger creation dialog"""
        if not self.current_company:
            QMessageBox.warning(self, "Error", "Please select a company first (F3)")
            return
        
        dialog = LedgerDialog(self.db, self.current_company, self)
        dialog.exec()
    
    def open_vouchers_menu(self):
        """Open vouchers menu"""
        if not self.current_company:
            QMessageBox.warning(self, "Error", "Please select a company first (F3)")
            return
        
        dialog = QDialog(self)
        dialog.setWindowTitle("Vouchers")
        dialog.setMinimumWidth(400)
        
        layout = QVBoxLayout()
        
        voucher_list = QListWidget()
        vouchers = [
            ("F4: Contra", lambda: self.open_voucher("Contra")),
            ("F5: Payment", lambda: self.open_voucher("Payment")),
            ("F6: Receipt", lambda: self.open_voucher("Receipt")),
            ("F7: Journal", lambda: self.open_voucher("Journal")),
            ("F8: Sales", lambda: self.open_voucher("Sales")),
            ("F9: Purchase", lambda: self.open_voucher("Purchase")),
            ("Credit Note", lambda: self.open_voucher("Credit Note")),
            ("Debit Note", lambda: self.open_voucher("Debit Note"))
        ]
        
        for text, handler in vouchers:
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, handler)
            voucher_list.addItem(item)
        
        voucher_list.itemDoubleClicked.connect(lambda item: item.data(Qt.ItemDataRole.UserRole)())
        layout.addWidget(voucher_list)
        
        btn_close = QPushButton("Close")
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close)
        
        dialog.setLayout(layout)
        dialog.exec()
    
    def open_voucher(self, voucher_type: str):
        """Open voucher entry dialog"""
        if not self.current_company:
            QMessageBox.warning(self, "Error", "Please select a company first (F3)")
            return
        
        dialog = VoucherDialog(self.db, self.current_company, voucher_type, self)
        dialog.exec()
    
    def open_report(self, report_type: str):
        """Open report dialog"""
        if not self.current_company:
            QMessageBox.warning(self, "Error", "Please select a company first (F3)")
            return
        
        dialog = ReportDialog(self.db, self.current_company, report_type, self)
        dialog.exec()
    
    def show_message(self, text: str):
        """Show information message"""
        QMessageBox.information(self, "Information", f"{text} feature will be implemented")


def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle("Fusion")
    
    # Create main window
    window = GatewayOfTally()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()