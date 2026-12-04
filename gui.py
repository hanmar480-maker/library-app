"""Optional graphical interface. Uses the same data layer (db_ops.py) as the CLI.
Run with:  python gui.py
"""
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont

from db_ops import (
    get_connection, initialize_db,
    list_authors, search_authors, add_author, update_author, delete_author,
    list_books, search_books, add_book, update_book, delete_book,
    list_borrowers, search_borrowers, add_borrower, update_borrower, delete_borrower,
    list_loans, checkout_book, return_book, delete_loan,
)


# ---------- THEME (classic library look) ----------
# Change these colors to restyle the whole app.
PARCHMENT = "#F4ECD8"   # window background
PAPER     = "#FBF6E9"   # table / input background
PAPER_ALT = "#F1E7CD"   # alternating table rows
MAHOGANY  = "#4A2C1A"   # banner, table headers, selected tab
LEATHER   = "#6B3F24"   # buttons
LEATHER_HI = "#8A5A3A"  # button hover
BRASS     = "#B8892B"   # accent lines
GOLD      = "#E3C27A"   # banner title
CREAM     = "#FFF8E7"   # text on dark backgrounds
INK       = "#2B1B10"   # main text
TAB       = "#D9C7A0"   # inactive tabs
LIBRARY_GREEN = "#2F4F3E"  # selected rows
BURGUNDY  = "#7B2D26"   # delete buttons
BURGUNDY_HI = "#9C3A31"

FONT_FAMILY = "Georgia"
FONT_CHOICES = ["Georgia", "Palatino Linotype", "Book Antiqua", "Palatino",
                "Times New Roman", "DejaVu Serif", "Liberation Serif"]


def apply_theme(root):
    """Restyle every widget. If anything goes wrong the app just keeps the default look."""
    global FONT_FAMILY
    available = set(tkfont.families())
    FONT_FAMILY = next((f for f in FONT_CHOICES if f in available), "serif")
    f = FONT_FAMILY

    root.configure(bg=PARCHMENT)
    root.option_add("*TCombobox*Listbox.background", PAPER)
    root.option_add("*TCombobox*Listbox.foreground", INK)
    root.option_add("*TCombobox*Listbox.selectBackground", LIBRARY_GREEN)
    root.option_add("*TCombobox*Listbox.selectForeground", CREAM)
    root.option_add("*TCombobox*Listbox.font", (f, 10))

    st = ttk.Style()
    st.theme_use("clam")   # 'clam' lets colors apply on Windows, Mac and Linux

    st.configure(".", background=PARCHMENT, foreground=INK, font=(f, 10))
    st.configure("TFrame", background=PARCHMENT)
    st.configure("TLabel", background=PARCHMENT, foreground=INK, font=(f, 10))
    st.configure("Status.TLabel", background=TAB, foreground=MAHOGANY,
                 font=(f, 9, "italic"), padding=(10, 4))

    st.configure("TNotebook", background=PARCHMENT, borderwidth=0, tabmargins=(4, 6, 4, 0))
    st.configure("TNotebook.Tab", background=TAB, foreground=INK,
                 font=(f, 11), padding=(20, 8), borderwidth=0)
    st.map("TNotebook.Tab",
           background=[("selected", MAHOGANY), ("active", BRASS)],
           foreground=[("selected", GOLD), ("active", INK)])

    st.configure("TButton", background=LEATHER, foreground=CREAM, font=(f, 10, "bold"),
                 padding=(12, 6), borderwidth=0, focusthickness=0, focuscolor=LEATHER)
    st.map("TButton", background=[("pressed", MAHOGANY), ("active", LEATHER_HI)])
    st.configure("Danger.TButton", background=BURGUNDY, foreground=CREAM)
    st.map("Danger.TButton", background=[("pressed", MAHOGANY), ("active", BURGUNDY_HI)])

    st.configure("TEntry", fieldbackground="#FFFDF7", foreground=INK, padding=4,
                 bordercolor=BRASS, lightcolor=BRASS, darkcolor=BRASS)
    st.configure("TCombobox", fieldbackground="#FFFDF7", background=TAB, foreground=INK,
                 arrowcolor=MAHOGANY, bordercolor=BRASS, lightcolor=BRASS,
                 darkcolor=BRASS, padding=4)
    st.map("TCombobox", fieldbackground=[("readonly", "#FFFDF7")],
           foreground=[("readonly", INK)])
    st.configure("TCheckbutton", background=PARCHMENT, foreground=INK, font=(f, 10))

    st.configure("Treeview", background=PAPER, fieldbackground=PAPER, foreground=INK,
                 rowheight=28, font=(f, 10), bordercolor=BRASS, borderwidth=1)
    st.map("Treeview", background=[("selected", LIBRARY_GREEN)],
           foreground=[("selected", CREAM)])
    st.configure("Treeview.Heading", background=MAHOGANY, foreground=GOLD,
                 font=(f, 10, "bold"), relief="flat", padding=(6, 6))
    st.map("Treeview.Heading", background=[("active", LEATHER)])

    st.configure("Vertical.TScrollbar", background=TAB, troughcolor=PARCHMENT,
                 bordercolor=PARCHMENT, arrowcolor=MAHOGANY)


def build_banner(root):
    """Title banner with a brass rule underneath."""
    banner = tk.Frame(root, bg=MAHOGANY)
    banner.pack(side="top", fill="x")
    tk.Label(banner, text="LIBRARY  MANAGER", bg=MAHOGANY, fg=GOLD,
             font=(FONT_FAMILY, 22, "bold")).pack(pady=(12, 0))
    tk.Label(banner, text="Catalogue   \u2022   Borrowers   \u2022   Loans",
             bg=MAHOGANY, fg=CREAM, font=(FONT_FAMILY, 10, "italic")).pack(pady=(0, 12))
    tk.Frame(root, bg=BRASS, height=3).pack(side="top", fill="x")


# ---------- HELPERS ----------

def friendly(e):
    """Turn a raw sqlite3 error into a message a person can read."""
    m = str(e)
    if "Loan.book_id" in m:
        return "That book is already on loan."
    if "UNIQUE" in m:
        return "That value already exists (duplicate ISBN or email)."
    if "CHECK" in m:
        return "Invalid value (blank text, year outside 1000-2100, or bad email)."
    if "FOREIGN KEY" in m:
        return "That record doesn't exist."
    return f"Invalid data: {m}"


def sort_tree(tree, col, reverse):
    """Sort a Treeview by a column (numbers numerically, text alphabetically)."""
    data = [(tree.set(k, col), k) for k in tree.get_children("")]
    try:
        data.sort(key=lambda t: float(t[0]), reverse=reverse)
    except ValueError:
        data.sort(key=lambda t: t[0].lower(), reverse=reverse)
    for index, (_, k) in enumerate(data):
        tree.move(k, "", index)
    tree.heading(col, command=lambda: sort_tree(tree, col, not reverse))


def make_tree(parent, columns, widths):
    """A Treeview with a scrollbar and click-to-sort headings."""
    frame = ttk.Frame(parent)
    frame.pack(expand=True, fill="both", padx=10, pady=5)
    tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
    scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", expand=True, fill="both")
    scroll.pack(side="right", fill="y")
    for col, width in zip(columns, widths):
        tree.heading(col, text=col, command=lambda c=col: sort_tree(tree, c, False))
        tree.column(col, width=width, anchor="w")
    tree.tag_configure("even", background=PAPER)
    tree.tag_configure("odd", background=PAPER_ALT)
    return tree


def id_from_choice(text):
    """Dropdown entries look like '16: 1984'. Returns 16, or None if empty."""
    text = text.strip()
    if not text:
        return None
    return int(text.split(":")[0])


# ---------- APP ----------

class LibraryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Manager")
        self.root.geometry("1000x700")
        self.root.minsize(820, 520)
        try:
            apply_theme(root)
            build_banner(root)
        except tk.TclError:
            pass   # theme problem on this system: keep the default look, app still works

        self.conn = get_connection()
        initialize_db(self.conn)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        self.status = tk.StringVar(value="Ready.")
        ttk.Label(root, textvariable=self.status, anchor="w",
                  style="Status.TLabel").pack(side="bottom", fill="x")

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)
        self.tab_books = ttk.Frame(self.notebook)
        self.tab_authors = ttk.Frame(self.notebook)
        self.tab_borrowers = ttk.Frame(self.notebook)
        self.tab_loans = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_books, text="Books")
        self.notebook.add(self.tab_authors, text="Authors")
        self.notebook.add(self.tab_borrowers, text="Borrowers")
        self.notebook.add(self.tab_loans, text="Loans")

        self.build_books_tab()
        self.build_authors_tab()
        self.build_borrowers_tab()
        self.build_loans_tab()
        self.refresh_all()

    # ----- shared plumbing -----

    def on_close(self):
        self.conn.close()
        self.root.destroy()

    def say(self, msg):
        self.status.set(msg)

    def run(self, fn, *args):
        """Call a db function, showing a friendly dialog on failure.
        Returns (ok, result)."""
        try:
            return True, fn(*args)
        except sqlite3.IntegrityError as e:
            messagebox.showerror("Invalid data", friendly(e))
        except ValueError as e:
            messagebox.showerror("Not allowed", str(e))
        except sqlite3.Error as e:
            messagebox.showerror("Database error", str(e))
        return False, None

    def selected_id(self, tree, what):
        """ID (first column) of the selected row, or None with a hint."""
        sel = tree.selection()
        if not sel:
            messagebox.showinfo("Select a row", f"Click a {what} in the table first.")
            return None
        return tree.item(sel[0])["values"][0]

    def refresh_all(self):
        """Refresh every tab and dropdown (a delete can cascade into other tabs)."""
        self.refresh_books()
        self.refresh_authors()
        self.refresh_borrowers()
        self.refresh_loans()
        self.refresh_choices()

    def refresh_choices(self):
        authors = [f"{r[0]}: {r[1]}" for r in list_authors(self.conn)]
        books = [f"{r[0]}: {r[1]}" for r in list_books(self.conn)]
        borrowers = [f"{r[0]}: {r[1]}" for r in list_borrowers(self.conn)]
        self.book_author_cb["values"] = authors
        self.loan_book_cb["values"] = books
        self.loan_borrower_cb["values"] = borrowers

    def fill_tree(self, tree, rows):
        for item in tree.get_children():
            tree.delete(item)
        for i, row in enumerate(rows):
            tree.insert("", "end", values=["" if v is None else v for v in row],
                        tags=("odd" if i % 2 else "even",))

    def labeled_entry(self, form, label, row, col, width=24):
        ttk.Label(form, text=label).grid(row=row, column=col, padx=5, pady=2, sticky="e")
        var = tk.StringVar()
        ttk.Entry(form, textvariable=var, width=width).grid(
            row=row, column=col + 1, padx=5, pady=2, sticky="w")
        return var

    def search_bar(self, parent, label, var, on_search, on_clear):
        top = ttk.Frame(parent)
        top.pack(fill="x", padx=10, pady=5)
        ttk.Label(top, text=label).pack(side="left")
        entry = ttk.Entry(top, textvariable=var, width=30)
        entry.pack(side="left", padx=5)
        entry.bind("<Return>", lambda _e: on_search())
        ttk.Button(top, text="Search", command=on_search).pack(side="left")
        ttk.Button(top, text="Clear", command=on_clear).pack(side="left", padx=5)

    # ----- BOOKS -----

    def build_books_tab(self):
        self.book_search = tk.StringVar()
        self.search_bar(self.tab_books, "Search (title / author / ISBN):",
                        self.book_search, self.refresh_books, self.clear_book_search)
        self.book_tree = make_tree(self.tab_books,
                                   ("ID", "Title", "ISBN", "Year", "Author"),
                                   (50, 300, 140, 60, 180))
        self.book_tree.bind("<<TreeviewSelect>>", self.on_book_select)

        form = ttk.Frame(self.tab_books)
        form.pack(fill="x", padx=10, pady=10)
        self.book_title = self.labeled_entry(form, "Title:", 0, 0)
        self.book_isbn = self.labeled_entry(form, "ISBN (optional):", 0, 2)
        self.book_year = self.labeled_entry(form, "Year (optional):", 1, 0)
        ttk.Label(form, text="Author (new books):").grid(row=1, column=2, padx=5, sticky="e")
        self.book_author_var = tk.StringVar()
        self.book_author_cb = ttk.Combobox(form, textvariable=self.book_author_var,
                                           state="readonly", width=28)
        self.book_author_cb.grid(row=1, column=3, padx=5, sticky="w")

        btns = ttk.Frame(self.tab_books)
        btns.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(btns, text="Add Book", command=self.add_book).pack(side="left", padx=5)
        ttk.Button(btns, text="Update Selected", command=self.update_book).pack(side="left", padx=5)
        ttk.Button(btns, text="Delete Selected", style="Danger.TButton", command=self.delete_book).pack(side="left", padx=5)
        ttk.Button(btns, text="Clear Form", command=self.clear_book_form).pack(side="left", padx=5)
        ttk.Label(btns, text="(Update changes title / ISBN / year; blank = keep)").pack(
            side="left", padx=10)

    def refresh_books(self):
        term = self.book_search.get().strip()
        rows = search_books(self.conn, term) if term else list_books(self.conn)
        self.fill_tree(self.book_tree, rows)
        self.say(f"{len(rows)} book(s) shown.")

    def clear_book_search(self):
        self.book_search.set("")
        self.refresh_books()

    def clear_book_form(self):
        for var in (self.book_title, self.book_isbn, self.book_year, self.book_author_var):
            var.set("")

    def on_book_select(self, _event=None):
        sel = self.book_tree.selection()
        if not sel:
            return
        values = self.book_tree.item(sel[0])["values"]
        self.book_title.set(values[1])
        self.book_isbn.set(values[2])
        self.book_year.set(values[3])

    def parse_year(self):
        """Returns (ok, year_or_None). Shows a warning if not a number."""
        year = self.book_year.get().strip()
        if year and not year.isdigit():
            messagebox.showwarning("Input error", "Year must be a whole number.")
            return False, None
        return True, int(year) if year else None

    def add_book(self):
        title = self.book_title.get().strip()
        isbn = self.book_isbn.get().strip() or None
        author_id = id_from_choice(self.book_author_var.get())
        if not title or author_id is None:
            messagebox.showwarning("Input error", "Title and Author are required.")
            return
        ok, year = self.parse_year()
        if not ok:
            return
        ok, _ = self.run(add_book, self.conn, title, isbn, year, author_id)
        if ok:
            self.clear_book_form()
            self.refresh_all()
            self.say(f"Added book: {title}")

    def update_book(self):
        book_id = self.selected_id(self.book_tree, "book")
        if book_id is None:
            return
        ok, year = self.parse_year()
        if not ok:
            return
        title = self.book_title.get().strip() or None
        isbn = self.book_isbn.get().strip() or None
        ok, found = self.run(update_book, self.conn, book_id, title, isbn, year)
        if ok:
            self.refresh_all()
            self.say("Book updated." if found else "No book with that ID.")

    def delete_book(self):
        book_id = self.selected_id(self.book_tree, "book")
        if book_id is None:
            return
        if messagebox.askyesno("Confirm", "Delete this book and all its loan history?"):
            ok, found = self.run(delete_book, self.conn, book_id)
            if ok:
                self.clear_book_form()
                self.refresh_all()
                self.say("Book deleted." if found else "No book with that ID.")

    # ----- AUTHORS -----

    def build_authors_tab(self):
        self.author_search = tk.StringVar()
        self.search_bar(self.tab_authors, "Search (name / nationality):",
                        self.author_search, self.refresh_authors, self.clear_author_search)
        self.author_tree = make_tree(self.tab_authors, ("ID", "Name", "Nationality"),
                                     (50, 300, 200))
        self.author_tree.bind("<<TreeviewSelect>>", self.on_author_select)

        form = ttk.Frame(self.tab_authors)
        form.pack(fill="x", padx=10, pady=10)
        self.author_name = self.labeled_entry(form, "Name:", 0, 0)
        self.author_nat = self.labeled_entry(form, "Nationality:", 0, 2)

        btns = ttk.Frame(self.tab_authors)
        btns.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(btns, text="Add Author", command=self.add_author).pack(side="left", padx=5)
        ttk.Button(btns, text="Update Selected", command=self.update_author).pack(side="left", padx=5)
        ttk.Button(btns, text="Delete Selected", style="Danger.TButton", command=self.delete_author).pack(side="left", padx=5)
        ttk.Button(btns, text="Clear Form", command=self.clear_author_form).pack(side="left", padx=5)

    def refresh_authors(self):
        term = self.author_search.get().strip()
        rows = search_authors(self.conn, term) if term else list_authors(self.conn)
        self.fill_tree(self.author_tree, rows)

    def clear_author_search(self):
        self.author_search.set("")
        self.refresh_authors()

    def clear_author_form(self):
        self.author_name.set("")
        self.author_nat.set("")

    def on_author_select(self, _event=None):
        sel = self.author_tree.selection()
        if sel:
            values = self.author_tree.item(sel[0])["values"]
            self.author_name.set(values[1])
            self.author_nat.set(values[2])

    def add_author(self):
        name = self.author_name.get().strip()
        nat = self.author_nat.get().strip() or None
        if not name:
            messagebox.showwarning("Input error", "Name is required.")
            return
        ok, _ = self.run(add_author, self.conn, name, nat)
        if ok:
            self.clear_author_form()
            self.refresh_all()
            self.say(f"Added author: {name}")

    def update_author(self):
        author_id = self.selected_id(self.author_tree, "author")
        if author_id is None:
            return
        name = self.author_name.get().strip() or None
        nat = self.author_nat.get().strip() or None
        ok, found = self.run(update_author, self.conn, author_id, name, nat)
        if ok:
            self.refresh_all()
            self.say("Author updated." if found else "No author with that ID.")

    def delete_author(self):
        author_id = self.selected_id(self.author_tree, "author")
        if author_id is None:
            return
        if messagebox.askyesno("Confirm", "Delete this author?"):
            ok, found = self.run(delete_author, self.conn, author_id)  # RESTRICT -> ValueError
            if ok:
                self.clear_author_form()
                self.refresh_all()
                self.say("Author deleted." if found else "No author with that ID.")

    # ----- BORROWERS -----

    def build_borrowers_tab(self):
        self.borrower_search = tk.StringVar()
        self.search_bar(self.tab_borrowers, "Search (name / email):",
                        self.borrower_search, self.refresh_borrowers,
                        self.clear_borrower_search)
        self.borrower_tree = make_tree(self.tab_borrowers, ("ID", "Name", "Email"),
                                       (50, 250, 300))
        self.borrower_tree.bind("<<TreeviewSelect>>", self.on_borrower_select)

        form = ttk.Frame(self.tab_borrowers)
        form.pack(fill="x", padx=10, pady=10)
        self.borrower_name = self.labeled_entry(form, "Name:", 0, 0)
        self.borrower_email = self.labeled_entry(form, "Email:", 0, 2, width=30)

        btns = ttk.Frame(self.tab_borrowers)
        btns.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(btns, text="Add Borrower", command=self.add_borrower).pack(side="left", padx=5)
        ttk.Button(btns, text="Update Selected", command=self.update_borrower).pack(side="left", padx=5)
        ttk.Button(btns, text="Delete Selected", style="Danger.TButton", command=self.delete_borrower).pack(side="left", padx=5)
        ttk.Button(btns, text="Clear Form", command=self.clear_borrower_form).pack(side="left", padx=5)

    def refresh_borrowers(self):
        term = self.borrower_search.get().strip()
        rows = search_borrowers(self.conn, term) if term else list_borrowers(self.conn)
        self.fill_tree(self.borrower_tree, rows)

    def clear_borrower_search(self):
        self.borrower_search.set("")
        self.refresh_borrowers()

    def clear_borrower_form(self):
        self.borrower_name.set("")
        self.borrower_email.set("")

    def on_borrower_select(self, _event=None):
        sel = self.borrower_tree.selection()
        if sel:
            values = self.borrower_tree.item(sel[0])["values"]
            self.borrower_name.set(values[1])
            self.borrower_email.set(values[2])

    def add_borrower(self):
        name = self.borrower_name.get().strip()
        email = self.borrower_email.get().strip()
        if not name or not email:
            messagebox.showwarning("Input error", "Name and Email are required.")
            return
        ok, _ = self.run(add_borrower, self.conn, name, email)
        if ok:
            self.clear_borrower_form()
            self.refresh_all()
            self.say(f"Added borrower: {name}")

    def update_borrower(self):
        borrower_id = self.selected_id(self.borrower_tree, "borrower")
        if borrower_id is None:
            return
        name = self.borrower_name.get().strip() or None
        email = self.borrower_email.get().strip() or None
        ok, found = self.run(update_borrower, self.conn, borrower_id, name, email)
        if ok:
            self.refresh_all()
            self.say("Borrower updated." if found else "No borrower with that ID.")

    def delete_borrower(self):
        borrower_id = self.selected_id(self.borrower_tree, "borrower")
        if borrower_id is None:
            return
        if messagebox.askyesno("Confirm", "Delete this borrower and their loan history?"):
            ok, found = self.run(delete_borrower, self.conn, borrower_id)
            if ok:
                self.clear_borrower_form()
                self.refresh_all()
                self.say("Borrower deleted." if found else "No borrower with that ID.")

    # ----- LOANS -----

    def build_loans_tab(self):
        top = ttk.Frame(self.tab_loans)
        top.pack(fill="x", padx=10, pady=5)
        self.active_only = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="Show active loans only", variable=self.active_only,
                        command=self.refresh_loans).pack(side="left")

        self.loan_tree = make_tree(self.tab_loans,
                                   ("Loan ID", "Book", "Borrower", "Loaned", "Returned"),
                                   (60, 280, 160, 100, 100))

        form = ttk.Frame(self.tab_loans)
        form.pack(fill="x", padx=10, pady=10)
        ttk.Label(form, text="Book:").grid(row=0, column=0, padx=5, sticky="e")
        self.loan_book_var = tk.StringVar()
        self.loan_book_cb = ttk.Combobox(form, textvariable=self.loan_book_var,
                                         state="readonly", width=34)
        self.loan_book_cb.grid(row=0, column=1, padx=5)
        ttk.Label(form, text="Borrower:").grid(row=0, column=2, padx=5, sticky="e")
        self.loan_borrower_var = tk.StringVar()
        self.loan_borrower_cb = ttk.Combobox(form, textvariable=self.loan_borrower_var,
                                             state="readonly", width=24)
        self.loan_borrower_cb.grid(row=0, column=3, padx=5)

        btns = ttk.Frame(self.tab_loans)
        btns.pack(fill="x", padx=10, pady=(0, 10))
        ttk.Button(btns, text="Checkout Book", command=self.checkout_book).pack(side="left", padx=5)
        ttk.Button(btns, text="Return Selected Loan", command=self.return_book).pack(side="left", padx=5)
        ttk.Button(btns, text="Delete Selected Loan", style="Danger.TButton", command=self.delete_loan).pack(side="left", padx=5)

    def refresh_loans(self):
        rows = list_loans(self.conn, active_only=self.active_only.get())
        self.fill_tree(self.loan_tree, rows)

    def checkout_book(self):
        book_id = id_from_choice(self.loan_book_var.get())
        borrower_id = id_from_choice(self.loan_borrower_var.get())
        if book_id is None or borrower_id is None:
            messagebox.showwarning("Input error", "Choose a book and a borrower.")
            return
        ok, _ = self.run(checkout_book, self.conn, book_id, borrower_id)  # ValueError if on loan
        if ok:
            self.loan_book_var.set("")
            self.loan_borrower_var.set("")
            self.refresh_loans()
            self.say("Book checked out.")

    def return_book(self):
        loan_id = self.selected_id(self.loan_tree, "loan")
        if loan_id is None:
            return
        ok, found = self.run(return_book, self.conn, loan_id)
        if ok:
            if found:
                self.refresh_loans()
                self.say("Book returned.")
            else:
                messagebox.showinfo("Info", "This loan was already returned.")

    def delete_loan(self):
        loan_id = self.selected_id(self.loan_tree, "loan")
        if loan_id is None:
            return
        if messagebox.askyesno("Confirm", "Delete this loan record?"):
            ok, found = self.run(delete_loan, self.conn, loan_id)
            if ok:
                self.refresh_loans()
                self.say("Loan deleted." if found else "No loan with that ID.")


if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryApp(root)
    root.mainloop()
