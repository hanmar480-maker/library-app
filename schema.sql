PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Author (
    author_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    nationality TEXT
);

CREATE TABLE IF NOT EXISTS Book (
    book_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    title     TEXT NOT NULL,
    isbn      TEXT UNIQUE,
    year      INTEGER,
    author_id INTEGER NOT NULL,
    FOREIGN KEY (author_id) REFERENCES Author(author_id)
        ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS Borrower (
    borrower_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    email       TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS Loan (
    loan_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id     INTEGER NOT NULL,
    borrower_id INTEGER NOT NULL,
    loan_date   TEXT NOT NULL,
    return_date TEXT,
    FOREIGN KEY (book_id)     REFERENCES Book(book_id)         ON DELETE CASCADE,
    FOREIGN KEY (borrower_id) REFERENCES Borrower(borrower_id) ON DELETE CASCADE
);