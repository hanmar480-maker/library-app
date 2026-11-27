INSERT INTO Author (name, nationality) VALUES
    ('J.K. Rowling',       'British'),
    ('George Orwell',      'British'),
    ('Ursula K. Le Guin',  'American'),
    ('Toni Morrison',      'American'),
    ('Haruki Murakami',    'Japanese');

INSERT INTO Book (title, isbn, year, author_id) VALUES
    ('Harry Potter and the Philosopher''s Stone', '978-0747532699', 1997, 1),
    ('Harry Potter and the Chamber of Secrets',   '978-0747538493', 1998, 1),
    ('1984',                                       '978-0451524935', 1949, 2),
    ('Animal Farm',                                '978-0452284241', 1945, 2),
    ('The Left Hand of Darkness',                  '978-0441478125', 1969, 3),
    ('The Dispossessed',                           '978-0060512750', 1974, 3),
    ('Beloved',                                    '978-1400033416', 1987, 4),
    ('Norwegian Wood',                             '978-0375704024', 1987, 5),
    ('Kafka on the Shore',                         '978-1400079278', 2002, 5);

INSERT INTO Borrower (name, email) VALUES
    ('Alice Johnson',  'alice@example.com'),
    ('Bob Smith',      'bob@example.com'),
    ('Carol Martinez', 'carol@example.com');

INSERT INTO Loan (book_id, borrower_id, loan_date, return_date) VALUES
    (3, 1, '2024-09-01', '2024-09-15'),   -- returned: Alice borrowed 1984
    (8, 2, '2024-09-10', NULL),           -- active:   Bob has Norwegian Wood
    (1, 1, '2024-09-20', NULL);           -- active:   Alice has Harry Potter