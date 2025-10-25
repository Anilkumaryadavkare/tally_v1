"""
Configuration settings for TallyPrime Clone
"""

from typing import Dict, Any
from dataclasses import dataclass
import os


@dataclass
class DatabaseConfig:
    """Database configuration"""
    # PostgreSQL settings
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_database: str = "tallydb"
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    
    # SQLite settings (fallback)
    sqlite_path: str = "tally.db"
    
    # Use PostgreSQL by default, fallback to SQLite if connection fails
    use_postgres: bool = True


@dataclass
class AppConfig:
    """Application configuration"""
    app_name: str = "TallyPrime Clone"
    app_version: str = "1.0.0"
    
    # Window settings
    window_width: int = 1000
    window_height: int = 700
    
    # Theme settings
    primary_color: str = "#2c3e50"
    secondary_color: str = "#34495e"
    background_color: str = "#ecf0f1"
    text_color: str = "#2c3e50"
    
    # Default values
    default_currency: str = "INR"
    default_country: str = "India"
    
    # Date format
    date_format: str = "dd-MM-yyyy"
    datetime_format: str = "dd-MM-yyyy HH:mm:ss"
    
    # Decimal places
    amount_decimal_places: int = 2
    quantity_decimal_places: int = 3
    rate_decimal_places: int = 2
    
    # GST rates (India)
    gst_rates: list = None
    
    def __post_init__(self):
        if self.gst_rates is None:
            self.gst_rates = [0, 5, 12, 18, 28]


@dataclass
class VoucherConfig:
    """Voucher configuration"""
    # Voucher types
    voucher_types: list = None
    
    # Numbering method
    auto_numbering: bool = True
    
    # Voucher prefixes
    prefixes: Dict[str, str] = None
    
    def __post_init__(self):
        if self.voucher_types is None:
            self.voucher_types = [
                "Payment",
                "Receipt",
                "Contra",
                "Journal",
                "Sales",
                "Purchase",
                "Credit Note",
                "Debit Note"
            ]
        
        if self.prefixes is None:
            self.prefixes = {
                "Payment": "PMT",
                "Receipt": "RCT",
                "Contra": "CNT",
                "Journal": "JNL",
                "Sales": "SLS",
                "Purchase": "PUR",
                "Credit Note": "CRN",
                "Debit Note": "DBN"
            }


@dataclass
class AccountGroupsConfig:
    """Default account groups configuration"""
    primary_groups: list = None
    
    def __post_init__(self):
        if self.primary_groups is None:
            self.primary_groups = [
                # Assets
                {"name": "Current Assets", "nature": "Assets"},
                {"name": "Fixed Assets", "nature": "Assets"},
                {"name": "Sundry Debtors", "nature": "Assets"},
                {"name": "Cash-in-Hand", "nature": "Assets"},
                {"name": "Bank Accounts", "nature": "Assets"},
                
                # Liabilities
                {"name": "Capital Account", "nature": "Liabilities"},
                {"name": "Current Liabilities", "nature": "Liabilities"},
                {"name": "Loans (Liability)", "nature": "Liabilities"},
                {"name": "Sundry Creditors", "nature": "Liabilities"},
                {"name": "Duties & Taxes", "nature": "Liabilities"},
                
                # Income
                {"name": "Sales Accounts", "nature": "Income"},
                {"name": "Direct Incomes", "nature": "Income"},
                {"name": "Indirect Incomes", "nature": "Income"},
                
                # Expenses
                {"name": "Purchase Accounts", "nature": "Expenses"},
                {"name": "Direct Expenses", "nature": "Expenses"},
                {"name": "Indirect Expenses", "nature": "Expenses"}
            ]


@dataclass
class IndianStatesConfig:
    """Indian states and union territories"""
    states: list = None
    
    def __post_init__(self):
        if self.states is None:
            self.states = [
                "Andaman and Nicobar Islands",
                "Andhra Pradesh",
                "Arunachal Pradesh",
                "Assam",
                "Bihar",
                "Chandigarh",
                "Chhattisgarh",
                "Dadra and Nagar Haveli",
                "Daman and Diu",
                "Delhi",
                "Goa",
                "Gujarat",
                "Haryana",
                "Himachal Pradesh",
                "Jammu and Kashmir",
                "Jharkhand",
                "Karnataka",
                "Kerala",
                "Ladakh",
                "Lakshadweep",
                "Madhya Pradesh",
                "Maharashtra",
                "Manipur",
                "Meghalaya",
                "Mizoram",
                "Nagaland",
                "Odisha",
                "Puducherry",
                "Punjab",
                "Rajasthan",
                "Sikkim",
                "Tamil Nadu",
                "Telangana",
                "Tripura",
                "Uttar Pradesh",
                "Uttarakhand",
                "West Bengal"
            ]


class Settings:
    """Main settings class"""
    
    def __init__(self):
        self.database = DatabaseConfig()
        self.app = AppConfig()
        self.vouchers = VoucherConfig()
        self.account_groups = AccountGroupsConfig()
        self.indian_states = IndianStatesConfig()
    
    def get_connection_string(self) -> str:
        """Get database connection string"""
        if self.database.use_postgres:
            return (
                f"postgresql://{self.database.postgres_user}:"
                f"{self.database.postgres_password}@"
                f"{self.database.postgres_host}:"
                f"{self.database.postgres_port}/"
                f"{self.database.postgres_database}"
            )
        else:
            return f"sqlite:///{self.database.sqlite_path}"
    
    def load_from_env(self):
        """Load settings from environment variables"""
        # Database settings
        self.database.postgres_host = os.getenv("DB_HOST", self.database.postgres_host)
        self.database.postgres_port = int(os.getenv("DB_PORT", self.database.postgres_port))
        self.database.postgres_database = os.getenv("DB_NAME", self.database.postgres_database)
        self.database.postgres_user = os.getenv("DB_USER", self.database.postgres_user)
        self.database.postgres_password = os.getenv("DB_PASSWORD", self.database.postgres_password)
        
        # App settings
        self.app.app_name = os.getenv("APP_NAME", self.app.app_name)


# Global settings instance
settings = Settings()
settings.load_from_env()