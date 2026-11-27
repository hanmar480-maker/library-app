from db_ops import (
    get_connection, initialize_db,
    add_author, list_authors, update_author, delete_author,
    add_book, list_books, update_book, delete_book,
    add_borrower, list_borrowers, update_borrower, delete_borrower,
    checkout_book, list_loans, return_book, delete_loan,
)


def ask_int(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("  ! Please enter a number.")


def pause():
    input("\nPress Enter to continue...")


# ---------- MENUS ----------

def authors_menu(conn):
    while True:
        print("\n--- Authors ---")
        print("1) Add   2) List   3) Update   4) Delete   5) Back")
        c = input("Choice: ").strip()
        if c == "1":
            name = input("Name: ").strip()
            nat = input("Nationality: ").strip()
            add_author(conn, name, nat)
            print("  ✓ Added.")
        elif c == "2":
            for row in list_authors(conn):
                print(" ", row)
        elif c == "3":
            aid = ask_int("Author ID: ")
            name = input("New name (blank = keep): ").strip() or None
            nat = input("New nationality (blank = keep): ").strip() or None
            update_author(conn, aid, name, nat)
            print("  ✓ Updated.")
        elif c == "4":
            aid = ask_int("Author ID: ")
            if delete_author(conn, aid):
                print("  ✓ Deleted.")
            else:
                print("  ! Cannot delete: author still has books.")
        elif c == "5":
            return
        pause()


def books_menu(conn):
    while True:
        print("\n--- Books ---")
        print("1) Add   2) List   3) Filter   4) Update   5) Delete   6) Back")
        c = input("Choice: ").strip()
        if c == "1":
            title = input("Title: ").strip()
            isbn = input("ISBN: ").strip()
            year = ask_int("Year: ")
            aid = ask_int("Author ID: ")
            add_book(conn, title, isbn, year, aid)
            print("  ✓ Added.")
        elif c == "2":
            for row in list_books(conn):
                print(" ", row)
        elif c == "3":
            aid = input("Filter by author ID (blank = skip): ").strip()
            yr = input("Filter by year (blank = skip): ").strip()
            rows = list_books(
                conn,
                int(aid) if aid else None,
                int(yr) if yr else None,
            )
            for row in rows:
                print(" ", row)
        elif c == "4":
            bid = ask_int("Book ID: ")
            title = input("New title (blank = keep): ").strip() or None
            isbn = input("New ISBN (blank = keep): ").strip() or None
            yr = input("New year (blank = keep): ").strip()
            update_book(conn, bid, title, isbn, int(yr) if yr else None)
            print("  ✓ Updated.")
        elif c == "5":
            bid = ask_int("Book ID: ")
            delete_book(conn, bid)
            print("  ✓ Deleted (and any related loans).")
        elif c == "6":
            return
        pause()


def borrowers_menu(conn):
    while True:
        print("\n--- Borrowers ---")
        print("1) Add   2) List   3) Update   4) Delete   5) Back")
        c = input("Choice: ").strip()
        if c == "1":
            name = input("Name: ").strip()
            email = input("Email: ").strip()
            add_borrower(conn, name, email)
            print("  ✓ Added.")
        elif c == "2":
            for row in list_borrowers(conn):
                print(" ", row)
        elif c == "3":
            bid = ask_int("Borrower ID: ")
            name = input("New name (blank = keep): ").strip() or None
            email = input("New email (blank = keep): ").strip() or None
            update_borrower(conn, bid, name, email)
            print("  ✓ Updated.")
        elif c == "4":
            bid = ask_int("Borrower ID: ")
            delete_borrower(conn, bid)
            print("  ✓ Deleted (and their loans).")
        elif c == "5":
            return
        pause()


def loans_menu(conn):
    while True:
        print("\n--- Loans ---")
        print("1) Checkout   2) List all   3) List active   4) Return   5) Delete   6) Back")
        c = input("Choice: ").strip()
        if c == "1":
            bid = ask_int("Book ID: ")
            brid = ask_int("Borrower ID: ")
            checkout_book(conn, bid, brid)
            print("  ✓ Checked out.")
        elif c == "2":
            for row in list_loans(conn):
                print(" ", row)
        elif c == "3":
            for row in list_loans(conn, active_only=True):
                print(" ", row)
        elif c == "4":
            lid = ask_int("Loan ID: ")
            return_book(conn, lid)
            print("  ✓ Returned.")
        elif c == "5":
            lid = ask_int("Loan ID: ")
            delete_loan(conn, lid)
            print("  ✓ Deleted.")
        elif c == "6":
            return
        pause()


def main():
    conn = get_connection()
    initialize_db(conn)
    while True:
        print("\n=== Library Manager ===")
        print("1) Authors   2) Books   3) Borrowers   4) Loans   5) Exit")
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
            print("Goodbye.")
            break
    conn.close()


if __name__ == "__main__":
    main()