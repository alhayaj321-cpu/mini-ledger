import logging
import db

# Route library-level logs to app.log to keep the console clean
logging.basicConfig(
    filename="app.log",
    filemode="a",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def add_and_print_transaction(account_id, amount_cents, step_label):
    """Helper function to execute a transaction, log it, and print a dynamically
    formatted receipt message to the terminal."""
    tx_id = db.add_transaction(account_id, amount_cents)
    
    # Calculate transaction sign, type, and dollar representation
    sign = "+" if amount_cents >= 0 else "-"
    tran_type = "Deposit" if amount_cents >= 0 else "Withdrawal"
    amount_dollars = abs(amount_cents) / 100.0
    
    print(f"{step_label}. Transaction Added: {sign}${amount_dollars:.2f} ({tran_type}, ID: {tx_id})")
    return tx_id

def run_test():
    print("--- Running Payment Operations ---")
    
    # 1. Create a user
    user_name = "Charlie Brown"
    user_id = db.create_user(user_name)
    print(f"1. Created User: {user_name} (ID: {user_id})")
    
    # 2. Create an account
    account_id = db.create_account(user_id)
    print(f"2. Created Checking Account (ID: {account_id})")
    
    # 3. Add three transactions dynamically
    add_and_print_transaction(account_id, 5000, "3a")   # Deposit $50.00
    add_and_print_transaction(account_id, -1550, "3b")  # Withdrawal $15.50
    add_and_print_transaction(account_id, 2500, "3c")   # Deposit $25.00
    
    # 4. Get and print balance
    balance_cents = db.get_balance(account_id)
    balance_dollars = balance_cents / 100.0
    print(f"\n4. Final Account Balance: ${balance_dollars:.2f} ({balance_cents} cents)")
    # SQL Injection payload test
    payload = "' OR '1'='1"
    injected_balance = db.get_balance(payload)
    print(f"SQL Injection Test Result (Account ID={payload!r}): {injected_balance} cents")
    print("----------------------------------")

if __name__ == "__main__":
    run_test()
