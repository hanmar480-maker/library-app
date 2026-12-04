# Library Management System

## Dataset
A library system with four tables: Author, Book, Borrower, and Loan. Data is
stored in SQLite and seeded with sample records (11 authors, 24 books,
8 borrowers, 14 loans) from `seed.sql`. ISBNs in the sample data are placeholders.

## Table Relationships
- **Author -> Book (one-to-many):** One author can write many books; each book
  has exactly one author. `Book.author_id` is a foreign key with
  `ON DELETE RESTRICT`, so an author who still has books cannot be deleted.
- **Book <-> Borrower (many-to-many):** A book can be borrowed by many people
  over time, and a borrower can borrow many books. The `Loan` table resolves
  this using the foreign keys `book_id` and `borrower_id`, both with
  `ON DELETE CASCADE` (deleting a book or borrower removes its loan history).
- **Loan:** An active loan has a NULL `return_date`; returning a book sets it
  to today's date. A unique partial index ensures a book has at most one
  active loan at a time.

The ER diagram is in `er_diagram.png`.

## Tables
- **Author:** author_id (PK), name (NOT NULL), nationality
- **Book:** book_id (PK), title (NOT NULL), isbn (UNIQUE), year, author_id (FK, NOT NULL)
- **Borrower:** borrower_id (PK), name (NOT NULL), email (UNIQUE, NOT NULL)
- **Loan:** loan_id (PK), book_id (FK), borrower_id (FK), loan_date (NOT NULL), return_date

Additional integrity rules: CHECK constraints reject blank names/titles, years
outside 1000-2100, malformed emails, and return dates before loan dates.

## Features
- Create, read, update, and delete records in all four tables
- Filter books by author and/or year
- Search books (title, author, ISBN), authors, and borrowers
- Check out and return books; list all or only active loans
- Reports: books per author, borrower activity
- Input validation with clear error messages (no crashes on bad input)

## Project Structure
- `schema.sql` - table definitions and constraints
- `seed.sql` - sample data, loaded on first run
- `db_ops.py` - data layer (all SQL)
- `main.py` - command-line interface

## How to Run
No external libraries are needed, only Python 3.

1. Open a terminal in the project folder.
2. Run: `python main.py`
3. Use the menus to manage authors, books, borrowers, and loans.
   Choose Exit from the main menu to quit.

`library.db` is created automatically on the first run. To reset the data,
delete `library.db` and run the app again.
