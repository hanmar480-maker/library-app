"""Data layer: all SQL lives here. It knows nothing about the user interface."""
import sqlite3

DB_PATH = "library.db"


def get_connection():
    """Open a connection with foreign keys enforced."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_db(conn):
    """Create tables (if needed) and seed only if the DB is empty."""
    with open("schema.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())
    conn.commit()

    already_seeded = conn.execute("SELECT 1 FROM Author LIMIT 1").fetchone()
    if not already_seeded:
        with open("seed.sql", "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.commit()


def _update(conn, table, id_col, id_val, fields):
    """Update only the non-None fields. Returns True if a row matched.
    (table/column names are hard-coded by the callers below, never user input.)"""
    fields = {k: v for k, v in fields.items() if v is not None}
    if not fields:
        row = conn.execute(f"SELECT 1 FROM {table} WHERE {id_col} = ?",
                           (id_val,)).fetchone()
        return row is not None
    assignments = ", ".join(f"{col} = ?" for col in fields)
    cur = conn.execute(
        f"UPDATE {table} SET {assignments} WHERE {id_col} = ?",
        (*fields.values(), id_val),
    )
    conn.commit()
    return cur.rowcount > 0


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


def search_authors(conn, term):
    like = f"%{term}%"
    return conn.execute(
        """SELECT author_id, name, nationality FROM Author
           WHERE name LIKE ? OR nationality LIKE ? ORDER BY name""",
        (like, like),
    ).fetchall()


def update_author(conn, author_id, name=None, nationality=None):
    return _update(conn, "Author", "author_id", author_id,
                   {"name": name, "nationality": nationality})


def delete_author(conn, author_id):
    """Returns True if deleted, False if no such author.
    Raises ValueError if the author still has books (ON DELETE RESTRICT)."""
    try:
        cur = conn.execute("DELETE FROM Author WHERE author_id = ?", (author_id,))
        conn.commit()
        return cur.rowcount > 0
    except sqlite3.IntegrityError:
        raise ValueError("Cannot delete: this author still has books.")


# ---------- BOOKS ----------

def add_book(conn, title, isbn, year, author_id):
    cur = conn.execute(
        "INSERT INTO Book (title, isbn, year, author_id) VALUES (?, ?, ?, ?)",
        (title, isbn, year, author_id),
    )
    conn.commit()
    return cur.lastrowid


_BOOK_SELECT = """SELECT b.book_id, b.title, b.isbn, b.year, a.name AS author
                  FROM Book b JOIN Author a ON b.author_id = a.author_id"""


def list_books(conn, author_id=None, year=None):
    sql = _BOOK_SELECT + " WHERE 1=1"
    params = []
    if author_id is not None:
        sql += " AND b.author_id = ?"
        params.append(author_id)
    if year is not None:
        sql += " AND b.year = ?"
        params.append(year)
    sql += " ORDER BY b.title"
    return conn.execute(sql, params).fetchall()


def search_books(conn, term):
    """Case-insensitive partial match on title, author name, or ISBN."""
    like = f"%{term}%"
    return conn.execute(
        _BOOK_SELECT + """ WHERE b.title LIKE ? OR a.name LIKE ? OR b.isbn LIKE ?
                           ORDER BY b.title""",
        (like, like, like),
    ).fetchall()


def update_book(conn, book_id, title=None, isbn=None, year=None):
    return _update(conn, "Book", "book_id", book_id,
                   {"title": title, "isbn": isbn, "year": year})


def delete_book(conn, book_id):
    cur = conn.execute("DELETE FROM Book WHERE book_id = ?", (book_id,))
    conn.commit()
    return cur.rowcount > 0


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


def search_borrowers(conn, term):
    like = f"%{term}%"
    return conn.execute(
        """SELECT borrower_id, name, email FROM Borrower
           WHERE name LIKE ? OR email LIKE ? ORDER BY name""",
        (like, like),
    ).fetchall()


def update_borrower(conn, borrower_id, name=None, email=None):
    return _update(conn, "Borrower", "borrower_id", borrower_id,
                   {"name": name, "email": email})


def delete_borrower(conn, borrower_id):
    cur = conn.execute("DELETE FROM Borrower WHERE borrower_id = ?", (borrower_id,))
    conn.commit()
    return cur.rowcount > 0


# ---------- LOANS ----------

def checkout_book(conn, book_id, borrower_id):
    """Raises ValueError with a friendly message if the checkout isn't allowed."""
    if not conn.execute("SELECT 1 FROM Book WHERE book_id = ?", (book_id,)).fetchone():
        raise ValueError("No book with that ID.")
    if not conn.execute("SELECT 1 FROM Borrower WHERE borrower_id = ?",
                        (borrower_id,)).fetchone():
        raise ValueError("No borrower with that ID.")
    if conn.execute("SELECT 1 FROM Loan WHERE book_id = ? AND return_date IS NULL",
                    (book_id,)).fetchone():
        raise ValueError("That book is already on loan.")
    cur = conn.execute(
        """INSERT INTO Loan (book_id, borrower_id, loan_date)
           VALUES (?, ?, date('now'))""",
        (book_id, borrower_id),
    )
    conn.commit()
    return cur.lastrowid


def list_loans(conn, active_only=False):
    sql = """SELECT l.loan_id, b.title, br.name AS borrower,
                    l.loan_date, COALESCE(l.return_date, '-') AS returned
             FROM Loan l
             JOIN Book b      ON l.book_id = b.book_id
             JOIN Borrower br ON l.borrower_id = br.borrower_id"""
    if active_only:
        sql += " WHERE l.return_date IS NULL"
    sql += " ORDER BY l.loan_date DESC, l.loan_id DESC"
    return conn.execute(sql).fetchall()


def return_book(conn, loan_id):
    """Returns True if the loan was open and is now closed; False if the loan
    doesn't exist or was already returned."""
    cur = conn.execute(
        """UPDATE Loan SET return_date = date('now')
           WHERE loan_id = ? AND return_date IS NULL""",
        (loan_id,),
    )
    conn.commit()
    return cur.rowcount > 0


def delete_loan(conn, loan_id):
    cur = conn.execute("DELETE FROM Loan WHERE loan_id = ?", (loan_id,))
    conn.commit()
    return cur.rowcount > 0


# ---------- REPORTS ----------

def report_books_per_author(conn):
    return conn.execute(
        """SELECT a.name, COUNT(b.book_id) AS books
           FROM Author a LEFT JOIN Book b ON a.author_id = b.author_id
           GROUP BY a.author_id ORDER BY books DESC, a.name"""
    ).fetchall()


def report_borrower_activity(conn):
    return conn.execute(
        """SELECT br.name,
                  COUNT(l.loan_id) AS total_loans,
                  COALESCE(SUM(l.return_date IS NULL), 0) AS currently_borrowed
           FROM Borrower br LEFT JOIN Loan l ON br.borrower_id = l.borrower_id
           GROUP BY br.borrower_id ORDER BY total_loans DESC, br.name"""
    ).fetchall()