import sqlite3
from datetime import datetime

DB_PATH = 'library.db'


class Database:
    def _conn(self):
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    # ─────────────────────────────────────
    #  INIT
    # ─────────────────────────────────────

    def init_db(self):
        with self._conn() as conn:
            conn.executescript('''
                CREATE TABLE IF NOT EXISTS books (
                    id       INTEGER PRIMARY KEY AUTOINCREMENT,
                    title    TEXT NOT NULL,
                    author   TEXT NOT NULL,
                    genre    TEXT NOT NULL,
                    isbn     TEXT UNIQUE NOT NULL,
                    year     INTEGER NOT NULL,
                    language TEXT NOT NULL DEFAULT "English",
                    copies   INTEGER NOT NULL DEFAULT 1,
                    added_on TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS members (
                    id       INTEGER PRIMARY KEY AUTOINCREMENT,
                    name     TEXT NOT NULL,
                    email    TEXT UNIQUE NOT NULL,
                    phone    TEXT NOT NULL,
                    joined   TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS issues (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    book_id     INTEGER NOT NULL REFERENCES books(id),
                    member_id   INTEGER NOT NULL REFERENCES members(id),
                    issue_date  TEXT NOT NULL,
                    due_date    TEXT NOT NULL,
                    return_date TEXT
                );
            ''')
            # Seed sample data if empty
            count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
            if count == 0:
                self._seed(conn)

    def _seed(self, conn):
        today = datetime.now().strftime('%Y-%m-%d')
        sample_books = [
            ("The Alchemist",          "Paulo Coelho",      "Fiction",   "978-0062315007", 1993, "English", 3),
            ("Atomic Habits",          "James Clear",       "Self-Help", "978-0735211292", 2018, "English", 2),
            ("1984",                   "George Orwell",     "Dystopian", "978-0451524935", 1949, "English", 2),
            ("Sapiens",                "Yuval Noah Harari", "History",   "978-0062316097", 2011, "English", 2),
            ("Godan",                  "Munshi Premchand",  "Fiction",   "978-8170285052", 1936, "Hindi",   2),
            ("The Lean Startup",       "Eric Ries",         "Business",  "978-0307887894", 2011, "English", 1),
            ("Deep Work",              "Cal Newport",       "Self-Help", "978-1455586691", 2016, "English", 2),
            ("Harry Potter & Sorcerer","J.K. Rowling",      "Fantasy",   "978-0439708180", 1997, "English", 3),
        ]
        conn.executemany(
            "INSERT INTO books (title,author,genre,isbn,year,language,copies,added_on) VALUES (?,?,?,?,?,?,?,?)",
            [(*b, today) for b in sample_books]
        )

    # ─────────────────────────────────────
    #  STATS
    # ─────────────────────────────────────

    def get_stats(self):
        with self._conn() as conn:
            total    = conn.execute("SELECT SUM(copies) FROM books").fetchone()[0] or 0
            issued   = conn.execute("SELECT COUNT(*) FROM issues WHERE return_date IS NULL").fetchone()[0]
            members  = conn.execute("SELECT COUNT(*) FROM members").fetchone()[0]
            available = total - issued
            return {
                'total_books':    total,
                'available_books': available,
                'issued_books':   issued,
                'total_members':  members
            }

    # ─────────────────────────────────────
    #  BOOKS
    # ─────────────────────────────────────

    def get_all_books(self):
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT *, (copies - (SELECT COUNT(*) FROM issues WHERE book_id=books.id AND return_date IS NULL)) AS available_copies FROM books ORDER BY added_on DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    def search_books(self, query):
        q = f'%{query}%'
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT *, (copies - (SELECT COUNT(*) FROM issues WHERE book_id=books.id AND return_date IS NULL)) AS available_copies FROM books WHERE title LIKE ? OR author LIKE ? OR genre LIKE ? OR language LIKE ?",
                (q, q, q, q)
            ).fetchall()
            return [dict(r) for r in rows]

    def add_book(self, title, author, genre, isbn, year, language, copies=1):
        today = datetime.now().strftime('%Y-%m-%d')
        with self._conn() as conn:
            cur = conn.execute(
                "INSERT INTO books (title,author,genre,isbn,year,language,copies,added_on) VALUES (?,?,?,?,?,?,?,?)",
                (title, author, genre, isbn, year, language, copies, today)
            )
            return cur.lastrowid

    def delete_book(self, book_id):
        with self._conn() as conn:
            active = conn.execute(
                "SELECT COUNT(*) FROM issues WHERE book_id=? AND return_date IS NULL", (book_id,)
            ).fetchone()[0]
            if active:
                return False
            conn.execute("DELETE FROM books WHERE id=?", (book_id,))
            return True

    def get_new_releases(self):
        current_year = datetime.now().year
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT *, (copies - (SELECT COUNT(*) FROM issues WHERE book_id=books.id AND return_date IS NULL)) AS available_copies FROM books WHERE year >= ? ORDER BY year DESC",
                (current_year - 5,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_languages(self):
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT language, COUNT(*) as count FROM books GROUP BY language ORDER BY count DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    # ─────────────────────────────────────
    #  MEMBERS
    # ─────────────────────────────────────

    def get_all_members(self):
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT m.*, COUNT(i.id) as active_issues FROM members m LEFT JOIN issues i ON m.id=i.member_id AND i.return_date IS NULL GROUP BY m.id ORDER BY m.joined DESC"
            ).fetchall()
            return [dict(r) for r in rows]

    def add_member(self, name, email, phone):
        today = datetime.now().strftime('%Y-%m-%d')
        try:
            with self._conn() as conn:
                cur = conn.execute(
                    "INSERT INTO members (name,email,phone,joined) VALUES (?,?,?,?)",
                    (name, email, phone, today)
                )
                return cur.lastrowid
        except sqlite3.IntegrityError:
            return -1

    def delete_member(self, member_id):
        with self._conn() as conn:
            active = conn.execute(
                "SELECT COUNT(*) FROM issues WHERE member_id=? AND return_date IS NULL", (member_id,)
            ).fetchone()[0]
            if active:
                return False
            conn.execute("DELETE FROM members WHERE id=?", (member_id,))
            return True

    # ─────────────────────────────────────
    #  ISSUE / RETURN
    # ─────────────────────────────────────

    def issue_book(self, book_id, member_id, due_date):
        today = datetime.now().strftime('%Y-%m-%d')
        with self._conn() as conn:
            book = conn.execute("SELECT * FROM books WHERE id=?", (book_id,)).fetchone()
            if not book:
                return 'not_found'
            issued_count = conn.execute(
                "SELECT COUNT(*) FROM issues WHERE book_id=? AND return_date IS NULL", (book_id,)
            ).fetchone()[0]
            if issued_count >= book['copies']:
                return 'no_copies'
            already = conn.execute(
                "SELECT id FROM issues WHERE book_id=? AND member_id=? AND return_date IS NULL",
                (book_id, member_id)
            ).fetchone()
            if already:
                return 'already_issued'
            conn.execute(
                "INSERT INTO issues (book_id,member_id,issue_date,due_date) VALUES (?,?,?,?)",
                (book_id, member_id, today, due_date)
            )
            return 'ok'

    def return_book(self, issue_id):
        today = datetime.now().strftime('%Y-%m-%d')
        with self._conn() as conn:
            row = conn.execute("SELECT id FROM issues WHERE id=? AND return_date IS NULL", (issue_id,)).fetchone()
            if not row:
                return False
            conn.execute("UPDATE issues SET return_date=? WHERE id=?", (today, issue_id))
            return True

    def get_active_issues(self):
        with self._conn() as conn:
            rows = conn.execute('''
                SELECT i.id, i.issue_date, i.due_date,
                       b.title as book_title, b.author as book_author,
                       m.name as member_name, m.email as member_email
                FROM issues i
                JOIN books b ON i.book_id = b.id
                JOIN members m ON i.member_id = m.id
                WHERE i.return_date IS NULL
                ORDER BY i.due_date ASC
            ''').fetchall()
            today = datetime.now().strftime('%Y-%m-%d')
            result = []
            for r in rows:
                d = dict(r)
                d['overdue'] = d['due_date'] < today
                result.append(d)
            return result
