import sqlite3
import time
import logging
from contextlib import contextmanager

DB_FILE = "payments.db"
logger = logging.getLogger(__name__)

@contextmanager
def get_db_connection():
    """Context manager that handles database connection creation, enforces foreign key
    constraints, and guarantees connection closure."""
    conn = sqlite3.connect(DB_FILE)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
    finally:
        conn.close()

def create_user(name, email_address=None):
    """Creates a new user in the database.
    If no email_address is provided, automatically generates a unique slugified one
    using a timestamp to satisfy the UNIQUE NOT NULL constraint.
    
    Returns the user_id of the newly created user.
    """
    if email_address is None:
        # Create a unique email using slugified name + epoch timestamp
        name_slug = "".join(c for c in name.lower() if c.isalnum() or c == ' ').replace(' ', '_')
        email_address = f"{name_slug}_{int(time.time())}@app.com"
        
    logger.info("Creating user (name: %s, email: %s)", name, email_address)
    with get_db_connection() as conn:
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (name, email_address) VALUES (?, ?);",
                (name, email_address)
            )
            user_id = cursor.lastrowid
            logger.info("Successfully created user (ID: %s)", user_id)
            return user_id

def create_account(user_id):
    """Creates a new checking account in active status for the specified user_id.
    
    Returns the account_id of the newly created account.
    """
    logger.info("Creating checking account for user_id: %s", user_id)
    with get_db_connection() as conn:
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO accounts (user_id, acc_type, status, balance_cents) VALUES (?, ?, ?, ?);",
                (user_id, 'checking', 'active', 0)
            )
            account_id = cursor.lastrowid
            logger.info("Successfully created account (ID: %s) for user_id: %s", account_id, user_id)
            return account_id

def add_transaction(account_id, amount_cents):
    """Adds a transaction for the specified account_id.
    Maps amount_cents to money_transacted_cents.
    Sets type to 'deposit' if amount_cents >= 0, otherwise 'withdraw'.
    
    Additionally, proactively updates the balance_cents on the accounts table
    for database consistency.
    
    Returns the tran_id of the newly created transaction.
    """
    tran_type = 'deposit' if amount_cents >= 0 else 'withdraw'
    logger.info("Adding transaction of %s cents (type: %s) to account_id: %s", amount_cents, tran_type, account_id)
    
    with get_db_connection() as conn:
        with conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO transactions (account_id, type, money_transacted_cents) VALUES (?, ?, ?);",
                (account_id, tran_type, amount_cents)
            )
            tran_id = cursor.lastrowid
            
            # Maintain balance_cents consistency in the accounts table
            cursor.execute(
                "UPDATE accounts SET balance_cents = balance_cents + ? WHERE account_id = ?;",
                (amount_cents, account_id)
            )
            logger.info("Successfully added transaction (ID: %s) and updated account balance", tran_id)
            return tran_id

def get_balance(account_id):
    """Calculates and returns the account's balance by SUMMING the account's transactions
    from the transactions table.
    
    Returns 0 if the account has no transactions.
    """
    logger.info("Retrieving balance for account_id: %s", account_id)
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COALESCE(SUM(money_transacted_cents), 0) FROM transactions WHERE account_id = ?;",
            (account_id,)
        )
        row = cursor.fetchone()
        balance = row[0] if row else 0
        logger.info("Retrieved balance for account_id: %s (balance: %s cents)", account_id, balance)
        return balance
