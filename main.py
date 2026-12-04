"""Presentation layer: CLI menus and input handling. Calls db_ops for all data work."""
import sqlite3

from db_ops import (
    get_connection, initialize_db,
    add_author, list_authors, search_authors, update_author, delete_author,
    add_book, list_books, search_books, update_book, delete_book,
    add_borrower, list_borrowers, search_borrowers, update_borrower, delete_borrower,
    checkout_book, list_loans, return_book, delete_loan,
    report_books_per_author, report_borrower_activity,
)


# ---------- INPUT HELPERS ----------

def ask_text(prompt):
    """Required text: keeps asking until the user types something."""
    while True:
        s = input(prompt).strip()
        if s:
            return s
        print("  ! This field can't be empty.")


def ask_optional_text(prompt):
    """Optional text: blank returns None (meaning 'keep' / 'skip')."""
    return input(prompt).strip() or None


def ask_int(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("  ! Please enter a whole number.")


def ask_optional_int(prompt):
    while True:
        raw = input(prompt).strip()
        if not raw:
            return None
        try:
            return int(raw)
        except ValueError:
            print("  ! Please enter a whole number (or leave blank).")


def pause():
    input("\nPress Enter to continue...")


# ---------- OUTPUT HELPERS ----------

def show(rows, headers):
    """Print rows as an aligned table."""
    if not rows:
        print("  (no results)")
        return
    table = [[str(v) if v is not None else "" for v in row] for row in rows]
    widths = [max(len(h), *(len(r[i]) for r in table)) for i, h in enumerate(headers)]
    line = "  " + "  ".join(h.ljust(w) for h, w in zip(headers, widths))
    print(line)
    print("  " + "  ".join("-" * w for w in widths))
    for r in table:
        print("  " + "  ".join(v.ljust(w) for v, w in zip(r, widths)))
    print(f"  ({len(rows)} row{'s' if len(rows) != 1 else ''})")


def safe(fn, *args):
    """Call a db function; turn database errors into friendly messages.
    Returns (ok, result)."""
    try:
        return True, fn(*args)
    except sqlite3.IntegrityError as e:
        m = str(e)
        if "Loan.book_id" in m:
            print("  ! That book is already on loan.")
        elif "UNIQUE" in m:
            print("  ! That value already exists (duplicate ISBN or email).")
        elif "CHECK" in m:
            print("  ! Invalid value (blank text, year outside 1000-2100, or bad email).")
        elif "FOREIGN KEY" in m:
            print("  ! That ID doesn't exist.")
        else:
            print(f"  ! Invalid data: {m}")
    except ValueError as e:
        print(f"  ! {e}")
    except sqlite3.Error as e:
        print(f"  ! Database error: {e}")
    return False, None


def report_result(ok, found, success_msg, missing_msg):
    """For update/delete/return: print success only if a row was really affected."""
    if not ok:
        return
    print(f"  ✓ {success_msg}" if found else f"  ! {missing_msg}")


# ---------- MENUS ----------

def authors_menu(conn):
    while True:
        print("\n--- Authors ---")
        print("1) Add   2) List   3) Search   4) Update   5) Delete   6) Back")
        c = input("Choice: ").strip()
        if c == "1":
            name = ask_text("Name: ")
            nat = ask_optional_text("Nationality (optional): ")
            ok, _ = safe(add_author, conn, name, nat)
            if ok:
                print("  ✓ Added.")
        elif c == "2":
            show(list_authors(conn), ["ID", "Name", "Nationality"])
        elif c == "3":
            term = ask_text("Search term (name or nationality): ")
            show(search_authors(conn, term), ["ID", "Name", "Nationality"])
        elif c == "4":
            aid = ask_int("Author ID: ")
            name = ask_optional_text("New name (blank = keep): ")
            nat = ask_optional_text("New nationality (blank = keep): ")
            ok, found = safe(update_author, conn, aid, name, nat)
            report_result(ok, found, "Updated.", "No author with that ID.")
        elif c == "5":
            aid = ask_int("Author ID: ")
            ok, found = safe(delete_author, conn, aid)
            report_result(ok, found, "Deleted.", "No author with that ID.")
        elif c == "6":
            return
        else:
            print("  ! Invalid choice. Enter a number from the menu.")
        pause()


def books_menu(conn):
    headers = ["ID", "Title", "ISBN", "Year", "Author"]
    while True:
        print("\n--- Books ---")
        print("1) Add   2) List   3) Filter   4) Search   5) Update   6) Delete   7) Back")
        c = input("Choice: ").strip()
        if c == "1":
            title = ask_text("Title: ")
            isbn = ask_optional_text("ISBN (optional): ")
            year = ask_optional_int("Year (optional): ")
            aid = ask_int("Author ID: ")
            ok, _ = safe(add_book, conn, title, isbn, year, aid)
            if ok:
                print("  ✓ Added.")
        elif c == "2":
            show(list_books(conn), headers)
        elif c == "3":
            aid = ask_optional_int("Filter by author ID (blank = skip): ")
            yr = ask_optional_int("Filter by year (blank = skip): ")
            show(list_books(conn, aid, yr), headers)
        elif c == "4":
            term = ask_text("Search term (title, author, or ISBN): ")
            show(search_books(conn, term), headers)
        elif c == "5":
            bid = ask_int("Book ID: ")
            title = ask_optional_text("New title (blank = keep): ")
            isbn = ask_optional_text("New ISBN (blank = keep): ")
            yr = ask_optional_int("New year (blank = keep): ")
            ok, found = safe(update_book, conn, bid, title, isbn, yr)
            report_result(ok, found, "Updated.", "No book with that ID.")
        elif c == "6":
            bid = ask_int("Book ID: ")
            ok, found = safe(delete_book, conn, bid)
            report_result(ok, found, "Deleted (and any related loans).",
                          "No book with that ID.")
        elif c == "7":
            return
        else:
            print("  ! Invalid choice. Enter a number from the menu.")
        pause()


def borrowers_menu(conn):
    headers = ["ID", "Name", "Email"]
    while True:
        print("\n--- Borrowers ---")
        print("1) Add   2) List   3) Search   4) Update   5) Delete   6) Back")
        c = input("Choice: ").strip()
        if c == "1":
            name = ask_text("Name: ")
            email = ask_text("Email: ")
            ok, _ = safe(add_borrower, conn, name, email)
            if ok:
                print("  ✓ Added.")
        elif c == "2":
            show(list_borrowers(conn), headers)
        elif c == "3":
            term = ask_text("Search term (name or email): ")
            show(search_borrowers(conn, term), headers)
        elif c == "4":
            bid = ask_int("Borrower ID: ")
            name = ask_optional_text("New name (blank = keep): ")
            email = ask_optional_text("New email (blank = keep): ")
            ok, found = safe(update_borrower, conn, bid, name, email)
            report_result(ok, found, "Updated.", "No borrower with that ID.")
        elif c == "5":
            bid = ask_int("Borrower ID: ")
            ok, found = safe(delete_borrower, conn, bid)
            report_result(ok, found, "Deleted (and their loans).",
                          "No borrower with that ID.")
        elif c == "6":
            return
        else:
            print("  ! Invalid choice. Enter a number from the menu.")
        pause()


def loans_menu(conn):
    headers = ["Loan", "Book", "Borrower", "Loaned", "Returned"]
    while True:
        print("\n--- Loans ---")
        print("1) Checkout   2) List all   3) List active   4) Return   5) Delete   6) Back")
        c = input("Choice: ").strip()
        if c == "1":
            bid = ask_int("Book ID: ")
            brid = ask_int("Borrower ID: ")
            ok, _ = safe(checkout_book, conn, bid, brid)
            if ok:
                print("  ✓ Checked out.")
        elif c == "2":
            show(list_loans(conn), headers)
        elif c == "3":
            show(list_loans(conn, active_only=True), headers)
        elif c == "4":
            lid = ask_int("Loan ID: ")
            ok, found = safe(return_book, conn, lid)
            report_result(ok, found, "Returned.",
                          "No open loan with that ID (missing or already returned).")
        elif c == "5":
            lid = ask_int("Loan ID: ")
            ok, found = safe(delete_loan, conn, lid)
            report_result(ok, found, "Deleted.", "No loan with that ID.")
        elif c == "6":
            return
        else:
            print("  ! Invalid choice. Enter a number from the menu.")
        pause()


def reports_menu(conn):
    while True:
        print("\n--- Reports ---")
        print("1) Books per author   2) Borrower activity   3) Back")
        c = input("Choice: ").strip()
        if c == "1":
            show(report_books_per_author(conn), ["Author", "Books"])
        elif c == "2":
            show(report_borrower_activity(conn),
                 ["Borrower", "Total loans", "Currently borrowed"])
        elif c == "3":
            return
        else:
            print("  ! Invalid choice. Enter a number from the menu.")
        pause()


def main():
    conn = get_connection()
    try:
        initialize_db(conn)
        while True:
            print("\n=== Library Manager ===")
            print("1) Authors   2) Books   3) Borrowers   4) Loans   5) Reports   6) Exit")
            c = input("Choice: ").strip()
            if c == "1":
                authors_menu(conn)
            elif c == "2":
                books_menu(conn)
            elif c == "3":
                borrowers_menu(conn)
            elif c == "4":
                loans_menu(conn)
            elif c == "5":
                reports_menu(conn)
            elif c == "6":
                print("Goodbye.")
                break
            else:
                print("  ! Invalid choice. Enter a number from the menu.")
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()