CREATE TABLE IF NOT EXISTS Author (
    author_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL CHECK (length(trim(name)) > 0),
    nationality TEXT
);

CREATE TABLE IF NOT EXISTS Book (
    book_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    title     TEXT NOT NULL CHECK (length(trim(title)) > 0),
    isbn      TEXT UNIQUE,
    year      INTEGER CHECK (year IS NULL OR year BETWEEN 1000 AND 2100),
    author_id INTEGER NOT NULL,
    FOREIGN KEY (author_id) REFERENCES Author(author_id)
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Borrower (
    borrower_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL CHECK (length(trim(name)) > 0),
    email       TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (email LIKE '%_@_%._%')
);

CREATE TABLE IF NOT EXISTS Loan (
    loan_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id     INTEGER NOT NULL,
    borrower_id INTEGER NOT NULL,
    loan_date   TEXT NOT NULL,
    return_date TEXT,
    CHECK (return_date IS NULL OR return_date >= loan_date),
    FOREIGN KEY (book_id)     REFERENCES Book(book_id)         ON DELETE CASCADE,
    FOREIGN KEY (borrower_id) REFERENCES Borrower(borrower_id) ON DELETE CASCADE
);

-- At most one active (not yet returned) loan per book
CREATE UNIQUE INDEX IF NOT EXISTS idx_one_active_loan
    ON Loan(book_id) WHERE return_date IS NULL;