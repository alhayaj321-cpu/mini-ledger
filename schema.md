# Database Schema

This document defines the database schema for the application. It consists of three relational tables: `users`, `accounts`, and `transactions`.

---

## 1. Users Table

Stores user information.

```sql
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email_address TEXT UNIQUE NOT NULL,
    phone_number TEXT
);
```

---

## 2. Accounts Table

Stores account information associated with each user.

```sql
CREATE TABLE accounts (
    account_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    acc_type TEXT NOT NULL,         -- e.g., 'checking', 'wallet'
    status TEXT NOT NULL,           -- e.g., 'active', 'suspended'
    balance_cents INTEGER NOT NULL DEFAULT 0, -- Store as integer cents
    FOREIGN KEY (user_id) REFERENCES users (user_id)
);
```

---

## 3. Transactions Table

Stores all financial transactions performed on an account.

```sql
CREATE TABLE transactions (
    tran_id INTEGER PRIMARY KEY AUTOINCREMENT,
    account_id INTEGER NOT NULL,
    type TEXT NOT NULL,              -- 'withdraw', 'deposit', 'transfer'
    money_transacted_cents INTEGER NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (account_id) REFERENCES accounts (account_id)
);
```

---

## Entity Relationships

- A **user** can have one or more **accounts**.
- An **account** belongs to exactly one **user**.
- An **account** can have many **transactions**.
- A **transaction** belongs to exactly one **account**.
