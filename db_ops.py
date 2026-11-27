import sqlite3

DB_PATH = "library.db"


def get_connection():
    """Open a connection with foreign keys enforced."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_db(conn):
    """Create tables (if needed) and seed only if the DB is empty."""
    with open("schema.sql", "r") as f:
        conn.executescript(f.read())
    conn.commit()

    already_seeded = conn.execute("SELECT 1 FROM Author LIMIT 1").fetchone()
    if not already_seeded:
        with open("seed.sql", "r") as f:
            conn.executescript(f.read())
        conn.commit()


# ---------- AUTHORS ----------

def add_author(conn, name, nationality):
    cur = conn.execute(
        "INSERT INTO Author (name, nationality) VALUES (?, ?)",
        (name, nationality),
    )
    conn.commit()
    return cur.lastrowid


def list_authors(conn):
    return conn.execute(
        "SELECT author_id, name, nationality FROM Author ORDER BY name"
    ).fetchall()


def update_author(conn, author_id, name=None, nationality=None):
    if name is not None:
        conn.execute("UPDATE Author SET name = ? WHERE author_id = ?",
                     (name, author_id))
    if nationality is not None:
        conn.execute("UPDATE Author SET nationality = ? WHERE author_id = ?",
                     (nationality, author_id))
    conn.commit()


def delete_author(conn, author_id):
    try:
        conn.execute("DELETE FROM Author WHERE author_id = ?", (author_id,))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False  # author still has books


# ---------- BOOKS ----------

def add_book(conn, title, isbn, year, author_id):
    cur = conn.execute(
        "INSERT INTO Book (title, isbn, year, author_id) VALUES (?, ?, ?, ?)",
        (title, isbn, year, author_id),
    )
    conn.commit()
    return cur.lastrowid


def list_books(conn, author_id=None, year=None):
    sql = """SELECT b.book_id, b.title, b.isbn, b.year, a.name
             FROM Book b JOIN Author a ON b.author_id = a.author_id
             WHERE 1=1"""
    params = []
    if author_id is not None:
        sql += " AND b.author_id = ?"
        params.append(author_id)
    if year is not None:
        sql += " AND b.year = ?"
        params.append(year)
    sql += " ORDER BY b.title"
    return conn.execute(sql, params).fetchall()


def update_book(conn, book_id, title=None, isbn=None, year=None):
    if title is not None:
        conn.execute("UPDATE Book SET title = ? WHERE book_id = ?", (title, book_id))
    if isbn is not None:
        conn.execute("UPDATE Book SET isbn = ? WHERE book_id = ?", (isbn, book_id))
    if year is not None:
        conn.execute("UPDATE Book SET year = ? WHERE book_id = ?", (year, book_id))
    conn.commit()


def delete_book(conn, book_id):
    conn.execute("DELETE FROM Book WHERE book_id = ?", (book_id,))
    conn.commit()


# ---------- BORROWERS ----------

def add_borrower(conn, name, email):
    cur = conn.execute(
        "INSERT INTO Borrower (name, email) VALUES (?, ?)", (name, email)
    )
    conn.commit()
    return cur.lastrowid


def list_borrowers(conn):
    return conn.execute(
        "SELECT borrower_id, name, email FROM Borrower ORDER BY name"
    ).fetchall()


def update_borrower(conn, borrower_id, name=None, email=None):
    if name is not None:
        conn.execute("UPDATE Borrower SET name = ? WHERE borrower_id = ?",
                     (name, borrower_id))
    if email is not None:
        conn.execute("UPDATE Borrower SET email = ? WHERE borrower_id = ?",
                     (email, borrower_id))
    conn.commit()


def delete_borrower(conn, borrower_id):
    conn.execute("DELETE FROM Borrower WHERE borrower_id = ?", (borrower_id,))
    conn.commit()


# ---------- LOANS ----------

def checkout_book(conn, book_id, borrower_id):
    cur = conn.execute(
        """INSERT INTO Loan (book_id, borrower_id, loan_date)
           VALUES (?, ?, date('now'))""",
        (book_id, borrower_id),
    )
    conn.commit()
    return cur.lastrowid


def list_loans(conn, active_only=False):
    sql = """SELECT l.loan_id, b.title, br.name, l.loan_date, l.return_date
             FROM Loan l
             JOIN Book b     ON l.book_id = b.book_id
             JOIN Borrower br ON l.borrower_id = br.borrower_id"""
    if active_only:
        sql += " WHERE l.return_date IS NULL"
    sql += " ORDER BY l.loan_date DESC"
    return conn.execute(sql).fetchall()


def return_book(conn, loan_id):
    conn.execute(
        "UPDATE Loan SET return_date = date('now') WHERE loan_id = ?",
        (loan_id,),
    )
    conn.commit()


def delete_loan(conn, loan_id):
    conn.execute("DELETE FROM Loan WHERE loan_id = ?", (loan_id,))
    conn.commit()