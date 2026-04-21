from flask import Flask, render_template, request, jsonify
from database import Database
from datetime import datetime, timedelta

app = Flask(__name__)
db = Database()

# ─────────────────────────────────────────
#  PAGES
# ─────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


# ─────────────────────────────────────────
#  STATS
# ─────────────────────────────────────────

@app.route('/api/stats')
def get_stats():
    stats = db.get_stats()
    return jsonify(stats)


# ─────────────────────────────────────────
#  BOOKS
# ─────────────────────────────────────────

@app.route('/api/books', methods=['GET'])
def get_books():
    query = request.args.get('q', '')
    books = db.search_books(query) if query else db.get_all_books()
    return jsonify(books)


@app.route('/api/books', methods=['POST'])
def add_book():
    data = request.get_json()
    required = ['title', 'author', 'genre', 'isbn', 'year', 'language']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'Missing field: {field}'}), 400

    book_id = db.add_book(
        title=data['title'],
        author=data['author'],
        genre=data['genre'],
        isbn=data['isbn'],
        year=data['year'],
        language=data['language'],
        copies=int(data.get('copies', 1))
    )
    return jsonify({'success': True, 'id': book_id}), 201


@app.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    result = db.delete_book(book_id)
    if result:
        return jsonify({'success': True})
    return jsonify({'error': 'Book not found or currently issued'}), 404


# ─────────────────────────────────────────
#  MEMBERS
# ─────────────────────────────────────────

@app.route('/api/members', methods=['GET'])
def get_members():
    members = db.get_all_members()
    return jsonify(members)


@app.route('/api/members', methods=['POST'])
def add_member():
    data = request.get_json()
    required = ['name', 'email', 'phone']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'Missing field: {field}'}), 400

    member_id = db.add_member(
        name=data['name'],
        email=data['email'],
        phone=data['phone']
    )
    if member_id == -1:
        return jsonify({'error': 'Email already registered'}), 409
    return jsonify({'success': True, 'id': member_id}), 201


@app.route('/api/members/<int:member_id>', methods=['DELETE'])
def delete_member(member_id):
    result = db.delete_member(member_id)
    if result:
        return jsonify({'success': True})
    return jsonify({'error': 'Member not found or has active issues'}), 404


# ─────────────────────────────────────────
#  ISSUE / RETURN
# ─────────────────────────────────────────

@app.route('/api/issue', methods=['POST'])
def issue_book():
    data = request.get_json()
    if not data.get('book_id') or not data.get('member_id'):
        return jsonify({'error': 'book_id and member_id are required'}), 400

    due_date = (datetime.now() + timedelta(days=14)).strftime('%Y-%m-%d')
    result = db.issue_book(int(data['book_id']), int(data['member_id']), due_date)

    if result == 'ok':
        return jsonify({'success': True, 'due_date': due_date})
    elif result == 'no_copies':
        return jsonify({'error': 'No copies available'}), 409
    elif result == 'already_issued':
        return jsonify({'error': 'Member already has this book'}), 409
    else:
        return jsonify({'error': 'Invalid book or member'}), 404


@app.route('/api/return', methods=['POST'])
def return_book():
    data = request.get_json()
    if not data.get('issue_id'):
        return jsonify({'error': 'issue_id is required'}), 400

    result = db.return_book(int(data['issue_id']))
    if result:
        return jsonify({'success': True})
    return jsonify({'error': 'Issue record not found'}), 404


@app.route('/api/issues', methods=['GET'])
def get_issues():
    issues = db.get_active_issues()
    return jsonify(issues)


# ─────────────────────────────────────────
#  NEW RELEASES  &  LANGUAGES
# ─────────────────────────────────────────

@app.route('/api/new-releases', methods=['GET'])
def new_releases():
    books = db.get_new_releases()
    return jsonify(books)


@app.route('/api/languages', methods=['GET'])
def get_languages():
    langs = db.get_languages()
    return jsonify(langs)


# ─────────────────────────────────────────
#  RUN
# ─────────────────────────────────────────

if __name__ == '__main__':
    db.init_db()
    app.run(debug=True)
