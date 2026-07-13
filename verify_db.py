import os
import sqlite3
import logging
import db

# Configure logging to write all outputs to app.log (resetting on each run)
logging.basicConfig(
    filename="app.log",
    filemode="w",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger("test_runner")

def init_db():
    """Resets and initializes the payments.db SQLite database using schema.sql."""
    if os.path.exists("payments.db"):
        try:
            os.remove("payments.db")
        except PermissionError:
            logger.warning("Could not remove payments.db, it may be open by another process.")
    
    with open("schema.sql", "r") as f:
        schema_sql = f.read()
        
    with sqlite3.connect("payments.db") as conn:
        conn.executescript(schema_sql)
    logger.info("[OK] Database initialized with schema.sql.")

def run_tests():
    logger.info("Starting integration tests...")
    
    # 1. Test user creation with explicit email
    alice_id = db.create_user("Alice Smith", "alice.smith@example.com")
    logger.info(f"[OK] Created user 'Alice Smith' with ID: {alice_id}")
    assert alice_id == 1, f"Expected user_id 1, got {alice_id}"
    
    # 2. Test user creation with automatic email generation
    bob_id = db.create_user("Bob Jones")
    logger.info(f"[OK] Created user 'Bob Jones' with ID: {bob_id}")
    assert bob_id == 2, f"Expected user_id 2, got {bob_id}"
    
    # Verify Bob's generated email in database
    with db.get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT email_address FROM users WHERE user_id = ?;", (bob_id,))
        email = cursor.fetchone()[0]
        logger.info(f"[OK] Bob's generated email: {email}")
        assert "bob_jones" in email, f"Expected 'bob_jones' in generated email, got {email}"
        assert "@app.com" in email, f"Expected domain '@app.com' in generated email, got {email}"

    # 3. Test duplicate email UNIQUE constraint failure
    try:
        db.create_user("Alice Clone", "alice.smith@example.com")
        raise AssertionError("Expected IntegrityError for duplicate email, but it succeeded.")
    except sqlite3.IntegrityError:
        logger.info("[OK] UNIQUE constraint verified (duplicate email creation failed as expected).")

    # 4. Test account creation
    alice_account_id = db.create_account(alice_id)
    logger.info(f"[OK] Created account for Alice (ID {alice_id}) with Account ID: {alice_account_id}")
    assert alice_account_id == 1, f"Expected account_id 1, got {alice_account_id}"
    
    # Verify account defaults (status='active', acc_type='checking', balance_cents=0)
    with db.get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT acc_type, status, balance_cents FROM accounts WHERE account_id = ?;", (alice_account_id,))
        acc_type, status, balance_cents = cursor.fetchone()
        assert acc_type == "checking", f"Expected 'checking', got {acc_type}"
        assert status == "active", f"Expected 'active', got {status}"
        assert balance_cents == 0, f"Expected 0 balance, got {balance_cents}"
        logger.info("[OK] Account defaults verified successfully.")

    # 5. Test Foreign Key constraint when creating account for invalid user
    try:
        db.create_account(999)
        raise AssertionError("Expected IntegrityError for invalid user_id, but it succeeded.")
    except sqlite3.IntegrityError:
        logger.info("[OK] FOREIGN KEY constraint on accounts table verified (invalid user_id failed as expected).")

    # 6. Test transaction additions and type mapping
    # Deposit 100.00 USD (10000 cents)
    dep_id = db.add_transaction(alice_account_id, 10000)
    logger.info(f"[OK] Added deposit transaction of 10000 cents. ID: {dep_id}")
    
    # Withdraw 45.50 USD (-4550 cents)
    with_id = db.add_transaction(alice_account_id, -4550)
    logger.info(f"[OK] Added withdrawal transaction of -4550 cents. ID: {with_id}")
    
    # Check transaction types and values in DB
    with db.get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT type, money_transacted_cents FROM transactions WHERE tran_id = ?;", (dep_id,))
        dep_type, dep_val = cursor.fetchone()
        assert dep_type == "deposit", f"Expected 'deposit', got {dep_type}"
        assert dep_val == 10000, f"Expected 10000, got {dep_val}"
        
        cursor.execute("SELECT type, money_transacted_cents FROM transactions WHERE tran_id = ?;", (with_id,))
        with_type, with_val = cursor.fetchone()
        assert with_type == "withdraw", f"Expected 'withdraw', got {with_type}"
        assert with_val == -4550, f"Expected -4550, got {with_val}"
        logger.info("[OK] Transaction type mapping ('deposit' vs 'withdraw') and values verified.")

    # 7. Test get_balance calculation (Summing transactions)
    expected_balance = 10000 - 4550 # 5450 cents
    calculated_balance = db.get_balance(alice_account_id)
    logger.info(f"[OK] Calculated balance (via transaction summing): {calculated_balance} cents")
    assert calculated_balance == expected_balance, f"Expected {expected_balance}, got {calculated_balance}"
    
    # 8. Test consistency of redundant balance_cents in accounts table
    with db.get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT balance_cents FROM accounts WHERE account_id = ?;", (alice_account_id,))
        stored_balance = cursor.fetchone()[0]
        logger.info(f"[OK] Stored balance (in accounts table): {stored_balance} cents")
        assert stored_balance == expected_balance, f"Expected stored balance to match calculated balance ({expected_balance}), got {stored_balance}"

    # 9. Test Foreign Key constraint on transactions for invalid account
    try:
        db.add_transaction(999, 500)
        raise AssertionError("Expected IntegrityError for invalid account_id, but it succeeded.")
    except sqlite3.IntegrityError:
        logger.info("[OK] FOREIGN KEY constraint on transactions table verified (invalid account_id failed as expected).")

    # 10. Test get_balance for account with no transactions (or non-existent account)
    empty_acc_id = db.create_account(bob_id)
    empty_balance = db.get_balance(empty_acc_id)
    logger.info(f"[OK] Balance for new/empty account: {empty_balance} cents")
    assert empty_balance == 0, f"Expected 0, got {empty_balance}"
    
    invalid_acc_balance = db.get_balance(9999)
    logger.info(f"[OK] Balance for non-existent account: {invalid_acc_balance} cents")
    assert invalid_acc_balance == 0, f"Expected 0, got {invalid_acc_balance}"

    logger.info("ALL TESTS PASSED SUCCESSFULLY! (SUCCESS)")

if __name__ == "__main__":
    init_db()
    run_tests()
    print("Tests ran successfully. Check 'app.log' for detailed log output.")
