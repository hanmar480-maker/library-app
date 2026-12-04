-- Sample data. ISBNs are placeholders, not real ISBNs.

INSERT INTO Author (author_id, name, nationality) VALUES
 (1,  'Gabriel García Márquez', 'Colombian'),
 (2,  'Jane Austen',            'British'),
 (3,  'Haruki Murakami',        'Japanese'),
 (4,  'Chinua Achebe',          'Nigerian'),
 (5,  'Toni Morrison',          'American'),
 (6,  'Margaret Atwood',        'Canadian'),
 (7,  'George Orwell',          'British'),
 (8,  'Isabel Allende',         'Chilean'),
 (9,  'Fyodor Dostoevsky',      'Russian'),
 (10, 'Alice Munro',            'Canadian'),
 (11, 'Ursula K. Le Guin',      'American');   -- no books: handy for testing author delete

INSERT INTO Book (book_id, title, isbn, year, author_id) VALUES
 (1,  'One Hundred Years of Solitude', '978-1-00001-001-1', 1967, 1),
 (2,  'Love in the Time of Cholera',   '978-1-00001-002-8', 1985, 1),
 (3,  'Pride and Prejudice',           '978-1-00001-003-5', 1813, 2),
 (4,  'Emma',                          '978-1-00001-004-2', 1815, 2),
 (5,  'Sense and Sensibility',         '978-1-00001-005-9', 1811, 2),
 (6,  'Norwegian Wood',                '978-1-00001-006-6', 1987, 3),
 (7,  'Kafka on the Shore',            '978-1-00001-007-3', 2002, 3),
 (8,  '1Q84',                          '978-1-00001-008-0', 2009, 3),
 (9,  'Things Fall Apart',             '978-1-00001-009-7', 1958, 4),
 (10, 'Arrow of God',                  '978-1-00001-010-3', 1964, 4),
 (11, 'Beloved',                       '978-1-00001-011-0', 1987, 5),
 (12, 'Song of Solomon',               '978-1-00001-012-7', 1977, 5),
 (13, 'The Handmaid''s Tale',          '978-1-00001-013-4', 1985, 6),
 (14, 'Alias Grace',                   '978-1-00001-014-1', 1996, 6),
 (15, 'The Blind Assassin',            '978-1-00001-015-8', 2000, 6),
 (16, '1984',                          '978-1-00001-016-5', 1949, 7),
 (17, 'Animal Farm',                   '978-1-00001-017-2', 1945, 7),
 (18, 'The House of the Spirits',      '978-1-00001-018-9', 1982, 8),
 (19, 'Eva Luna',                      '978-1-00001-019-6', 1987, 8),
 (20, 'Crime and Punishment',          '978-1-00001-020-2', 1866, 9),
 (21, 'The Brothers Karamazov',        '978-1-00001-021-9', 1880, 9),
 (22, 'Notes from Underground',        '978-1-00001-022-6', 1864, 9),
 (23, 'Dear Life',                     '978-1-00001-023-3', 2012, 10),
 (24, 'Runaway',                       '978-1-00001-024-0', 2004, 10);

INSERT INTO Borrower (borrower_id, name, email) VALUES
 (1, 'Ava Chen',       'ava.chen@example.com'),
 (2, 'Liam Johnson',   'liam.johnson@example.com'),
 (3, 'Sofia Martinez', 'sofia.martinez@example.com'),
 (4, 'Noah Singh',     'noah.singh@example.com'),
 (5, 'Emma Tremblay',  'emma.tremblay@example.com'),
 (6, 'Omar Hassan',    'omar.hassan@example.com'),
 (7, 'Yuki Tanaka',    'yuki.tanaka@example.com'),
 (8, 'Grace Okafor',   'grace.okafor@example.com');   -- no loans: handy for testing

-- Returned loans (history)
INSERT INTO Loan (book_id, borrower_id, loan_date, return_date) VALUES
 (1,  1, '2026-09-02', '2026-09-20'),
 (16, 2, '2026-09-05', '2026-09-25'),
 (3,  3, '2026-09-10', '2026-10-01'),
 (7,  4, '2026-09-15', '2026-10-05'),
 (1,  5, '2026-10-02', '2026-10-22'),
 (13, 6, '2026-10-06', '2026-10-27'),
 (20, 7, '2026-10-10', '2026-11-01'),
 (16, 1, '2026-10-28', '2026-11-15');

-- Active loans (return_date is NULL); each book appears at most once
INSERT INTO Loan (book_id, borrower_id, loan_date, return_date) VALUES
 (2,  1, '2026-11-10', NULL),
 (11, 2, '2026-11-12', NULL),
 (6,  3, '2026-11-18', NULL),
 (21, 4, '2026-11-20', NULL),
 (13, 5, '2026-11-25', NULL),
 (16, 7, '2026-11-28', NULL);