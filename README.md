# Library Management System (CRUD App)

A multi-table SQLite database application built in Python with a command-line interface (CLI). This project manages Authors, Books, Borrowers, and Loans, demonstrating one-to-many and many-to-many relationships, data integrity constraints, and full CRUD (Create, Read, Update, Delete) operations.

## Database Design & Relationships

![ER Diagram](er_diagram.png)

The database consists of four tables. Here is how they relate to one another:

*   **One-to-Many (Author → Book):** One author can write many books, but each book is written by exactly one author. The `Book` table uses `author_id` as a Foreign Key. 
    *   *Constraint:* `ON DELETE RESTRICT` — An author cannot be deleted if they still have books in the database.
*   **Many-to-Many (Book ↔ Borrower):** A book can be borrowed by many people over time, and a borrower can take out many books. This is resolved using the **`Loan`** table.
*   **Weak Entity / Junction Table (Loan):** The `Loan` table acts as the bridge between Books and Borrowers. It contains Foreign Keys `book_id` and `borrower_id`.
    *   *Constraint:* `ON DELETE CASCADE` — If a book or borrower is deleted, their loan history is automatically removed to prevent orphaned records.
    *   *Data logic:* An active loan has a `NULL` `return_date`. Returning a book updates this field with the current date.

### Tables and Attributes
*   **Author:** `author_id` (PK), `name` (NOT NULL), `nationality`
*   **Book:** `book_id` (PK), `title` (NOT NULL), `isbn` (UNIQUE), `year`, `author_id` (FK)
*   **Borrower:** `borrower_id` (PK), `name` (NOT NULL), `email` (UNIQUE, NOT NULL)
*   **Loan:** `loan_id` (PK), `book_id` (FK), `borrower_id` (FK), `loan_date` (NOT NULL), `return_date`

## Project Structure

The code is separated into three distinct layers for clean design and easy future extension (e.g., to a GUI):
*   `schema.sql`: Defines the table structures, primary keys, foreign keys, and constraints.
*   `seed.sql`: Contains sample data to populate the database on the first run.
*   `db_ops.py`: The data layer. Contains all SQL queries and transaction logic. It knows nothing about the user interface.
*   `main.py`: The presentation layer. The CLI menus and user input handling. It calls functions from `db_ops.py`.

## How to Run

No external dependencies are required. The app uses Python's built-in `sqlite3` library.

1. Open a terminal in the project folder.
2. Run the application:
   ```bash
   python main.py