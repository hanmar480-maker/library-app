import tkinter as tk
from tkinter import ttk, messagebox
from db_ops import (
    get_connection, initialize_db,
    list_books, add_book, delete_book, search_books,
    list_authors, add_author,
    list_loans, checkout_book, return_book
)

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Manager (GUI)")
        self.root.geometry("900x600")
        
        self.conn = get_connection()
        initialize_db(self.conn)

        # Notebook (Tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

        self.tab_books = ttk.Frame(self.notebook)
        self.tab_authors = ttk.Frame(self.notebook)
        self.tab_loans = ttk.Frame(self.notebook)

        self.notebook.add(self.tab_books, text='Books')
        self.notebook.add(self.tab_authors, text='Authors')
        self.notebook.add(self.tab_loans, text='Loans')

        self.build_books_tab()
        self.build_authors_tab()
        self.build_loans_tab()

    def build_books_tab(self):
        # Search Bar
        top_frame = ttk.Frame(self.tab_books)
        top_frame.pack(fill='x', padx=10, pady=5)
        ttk.Label(top_frame, text="Search (Title/Author/ISBN):").pack(side='left')
        self.search_var = tk.StringVar()
        ttk.Entry(top_frame, textvariable=self.search_var).pack(side='left', padx=5)
        ttk.Button(top_frame, text="Search", command=self.refresh_books).pack(side='left')

        # Treeview
        columns = ("ID", "Title", "ISBN", "Year", "Author")
        self.book_tree = ttk.Treeview(self.tab_books, columns=columns, show='headings')
        for col in columns:
            self.book_tree.heading(col, text=col)
            self.book_tree.column(col, width=120)
        self.book_tree.pack(expand=True, fill='both', padx=10, pady=5)

        # Form
        form_frame = ttk.Frame(self.tab_books)
        form_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(form_frame, text="Title:").grid(row=0, column=0, padx=5)
        self.entry_title = ttk.Entry(form_frame)
        self.entry_title.grid(row=0, column=1, padx=5)

        ttk.Label(form_frame, text="ISBN (opt):").grid(row=0, column=2, padx=5)
        self.entry_isbn = ttk.Entry(form_frame)
        self.entry_isbn.grid(row=0, column=3, padx=5)

        ttk.Label(form_frame, text="Year (opt):").grid(row=1, column=0, padx=5)
        self.entry_year = ttk.Entry(form_frame)
        self.entry_year.grid(row=1, column=1, padx=5)

        ttk.Label(form_frame, text="Author ID:").grid(row=1, column=2, padx=5)
        self.entry_author = ttk.Entry(form_frame)
        self.entry_author.grid(row=1, column=3, padx=5)

        ttk.Button(form_frame, text="Add Book", command=self.add_book).grid(row=0, column=4, rowspan=2, padx=10, pady=5)
        ttk.Button(form_frame, text="Delete Selected", command=self.delete_book).grid(row=0, column=5, rowspan=2, padx=10, pady=5)

        self.refresh_books()

    def build_authors_tab(self):
        columns = ("ID", "Name", "Nationality")
        self.author_tree = ttk.Treeview(self.tab_authors, columns=columns, show='headings')
        for col in columns:
            self.author_tree.heading(col, text=col)
            self.author_tree.column(col, width=150)
        self.author_tree.pack(expand=True, fill='both', padx=10, pady=5)

        form_frame = ttk.Frame(self.tab_authors)
        form_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, padx=5)
        self.entry_author_name = ttk.Entry(form_frame)
        self.entry_author_name.grid(row=0, column=1, padx=5)

        ttk.Label(form_frame, text="Nationality:").grid(row=0, column=2, padx=5)
        self.entry_author_nat = ttk.Entry(form_frame)
        self.entry_author_nat.grid(row=0, column=3, padx=5)

        ttk.Button(form_frame, text="Add Author", command=self.add_author).grid(row=0, column=4, padx=10)

        self.refresh_authors()

    def build_loans_tab(self):
        columns = ("Loan ID", "Book", "Borrower", "Loaned", "Returned")
        self.loan_tree = ttk.Treeview(self.tab_loans, columns=columns, show='headings')
        for col in columns:
            self.loan_tree.heading(col, text=col)
            self.loan_tree.column(col, width=120)
        self.loan_tree.pack(expand=True, fill='both', padx=10, pady=5)

        form_frame = ttk.Frame(self.tab_loans)
        form_frame.pack(fill='x', padx=10, pady=10)

        ttk.Label(form_frame, text="Book ID:").grid(row=0, column=0, padx=5)
        self.entry_loan_book = ttk.Entry(form_frame, width=10)
        self.entry_loan_book.grid(row=0, column=1, padx=5)

        ttk.Label(form_frame, text="Borrower ID:").grid(row=0, column=2, padx=5)
        self.entry_loan_borrower = ttk.Entry(form_frame, width=10)
        self.entry_loan_borrower.grid(row=0, column=3, padx=5)

        ttk.Button(form_frame, text="Checkout Book", command=self.checkout_book).grid(row=0, column=4, padx=10)
        ttk.Button(form_frame, text="Return Selected Loan", command=self.return_book).grid(row=0, column=5, padx=10)

        self.refresh_loans()

    # --- Book Actions ---
    def refresh_books(self):
        for item in self.book_tree.get_children():
            self.book_tree.delete(item)
        term = self.search_var.get().strip()
        rows = search_books(self.conn, term) if term else list_books(self.conn)
        for row in rows:
            self.book_tree.insert('', 'end', values=(row[0], row[1], row[2] or "", row[3] or "", row[4]))

    def add_book(self):
        title = self.entry_title.get().strip()
        isbn = self.entry_isbn.get().strip() or None
        year = self.entry_year.get().strip()
        author_id = self.entry_author.get().strip()
        
        if not title or not author_id.isdigit() or (year and not year.isdigit()):
            messagebox.showwarning("Input Error", "Title and Author ID (number) are required. Year must be a number.")
            return
        
        try:
            add_book(self.conn, title, isbn, int(year) if year else None, int(author_id))
            self.refresh_books()
            self.entry_title.delete(0, 'end')
            self.entry_isbn.delete(0, 'end')
            self.entry_year.delete(0, 'end')
            self.entry_author.delete(0, 'end')
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def delete_book(self):
        selected = self.book_tree.selection()
        if not selected: return
        book_id = self.book_tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Confirm", "Delete this book and all its loan history?"):
            delete_book(self.conn, book_id)
            self.refresh_books()
            self.refresh_loans()

    # --- Author Actions ---
    def refresh_authors(self):
        for item in self.author_tree.get_children():
            self.author_tree.delete(item)
        for row in list_authors(self.conn):
            self.author_tree.insert('', 'end', values=(row[0], row[1], row[2] or ""))

    def add_author(self):
        name = self.entry_author_name.get().strip()
        nat = self.entry_author_nat.get().strip() or None
        if name:
            try:
                add_author(self.conn, name, nat)
                self.refresh_authors()
                self.entry_author_name.delete(0, 'end')
                self.entry_author_nat.delete(0, 'end')
            except Exception as e:
                messagebox.showerror("Database Error", str(e))
        else:
            messagebox.showwarning("Input Error", "Name is required.")

    # --- Loan Actions ---
    def refresh_loans(self):
        for item in self.loan_tree.get_children():
            self.loan_tree.delete(item)
        for row in list_loans(self.conn):
            self.loan_tree.insert('', 'end', values=(row[0], row[1], row[2], row[3], row[4]))

    def checkout_book(self):
        b_id = self.entry_loan_book.get().strip()
        br_id = self.entry_loan_borrower.get().strip()
        if not b_id.isdigit() or not br_id.isdigit():
            messagebox.showwarning("Input Error", "Book ID and Borrower ID must be numbers.")
            return
        try:
            checkout_book(self.conn, int(b_id), int(br_id))
            self.refresh_loans()
            self.entry_loan_book.delete(0, 'end')
            self.entry_loan_borrower.delete(0, 'end')
        except ValueError as e:
            messagebox.showerror("Cannot Checkout", str(e)) # Catches your custom validations!
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def return_book(self):
        selected = self.loan_tree.selection()
        if not selected: return
        loan_id = self.loan_tree.item(selected[0])['values'][0]
        try:
            success = return_book(self.conn, loan_id)
            if success:
                self.refresh_loans()
            else:
                messagebox.showinfo("Info", "This loan is already returned or doesn't exist.")
        except Exception as e:
            messagebox.showerror("Error", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()