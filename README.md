# 📚 E-Library Hub — Library Management System

A simple, full-featured Library Management System built with **Python (Flask)** + **SQLite** + **Vanilla JS**.

## Features

| Feature | Description |
|---|---|
| 🏠 Home | Live stats — total books, available, issued, members |
| 🔍 Search | Instant search by title, author, genre, language |
| 🆕 New Releases | Books published in the last 5 years |
| 🌐 Languages | Browse books filtered by language |
| 👥 Members | Add / remove library members |
| 📖 Issue/Return | Issue books to members, track due dates, return books |
| ➕ Add Book | Add new books with copies, year, language |

## Tech Stack

- **Backend:** Python 3, Flask
- **Database:** SQLite (auto-created on first run)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (no frameworks)

## Project Structure

```
library-management/
├── app.py           # Flask routes / API
├── database.py      # SQLite database layer
├── requirements.txt
├── templates/
│   └── index.html   # Single-page frontend
└── static/
    └── style.css    # Styles
```

## Setup & Run

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/library-management.git
cd library-management

# 2. Create a virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the app
python app.py
```

Open your browser at **http://127.0.0.1:5000**

> The SQLite database (`library.db`) is created automatically on first run with sample books pre-loaded.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/stats` | Dashboard statistics |
| GET | `/api/books?q=query` | List / search books |
| POST | `/api/books` | Add a book |
| DELETE | `/api/books/<id>` | Delete a book |
| GET | `/api/members` | List members |
| POST | `/api/members` | Add a member |
| DELETE | `/api/members/<id>` | Remove a member |
| POST | `/api/issue` | Issue a book |
| POST | `/api/return` | Return a book |
| GET | `/api/issues` | Active issues |
| GET | `/api/new-releases` | Books from last 5 years |
| GET | `/api/languages` | Language breakdown |

## License

MIT
