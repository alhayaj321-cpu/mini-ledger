##  1. Users Table
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email_address TEXT UNIQUE NOT NULL,
    phone_number TEXT
);

## 2. Accounts Table
CREATE TABLE accounts (
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    acc_type TEXT NOT NULL,         -- e.g.'checking', 'wallet'
    status TEXT NOT NULL,           -- e.g., 'active','suspended'
    balance_cents INTEGER NOT NULL DEFAULT 0, -- Store as integer cents!
    FOREIGN KEY (user_id) REFERENCES users (user_id)
);

## 3. Transactions Table
CREATE TABLE transactions (
    tran_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    type TEXT NOT NULL,              -- 'withdraw', 'deposit', 'transfer'
    money_transacted_cents INTEGER NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, -- Automatically sets current time
    FOREIGN KEY (account_id) REFERENCES accounts (account_id)
);