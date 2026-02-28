from flask import Flask, render_template, request, redirect
import json
import os

app = Flask(__name__)

DATA_FILE = "library_data.json"

# ----------------------
# Book Class
# ----------------------
class Book:
    def __init__(self, book_id, title, author, issued=False):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.issued = issued

    def to_dict(self):
        return {
            "book_id": self.book_id,
            "title": self.title,
            "author": self.author,
            "issued": self.issued
        }

# ----------------------
# Library Class
# ----------------------
class Library:
    def __init__(self):
        self.books = {}  # HashMap-like dictionary
        self.load_data()

    def add_book(self, book):
        self.books[book.book_id] = book
        self.save_data()

    def search(self, keyword):
        results = []
        for book in self.books.values():
            if keyword.lower() in book.title.lower() or keyword.lower() in book.author.lower():
                results.append(book)
        return results

    def issue_book(self, book_id):
        if book_id in self.books and not self.books[book_id].issued:
            self.books[book_id].issued = True
            self.save_data()

    def return_book(self, book_id):
        if book_id in self.books and self.books[book_id].issued:
            self.books[book_id].issued = False
            self.save_data()

    def total_books(self):
        return len(self.books)

    def issued_count(self):
        return sum(1 for book in self.books.values() if book.issued)

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump([book.to_dict() for book in self.books.values()], f)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                try:
                    data = json.load(f)
                    for item in data:
                        book = Book(item["book_id"], item["title"], item["author"], item["issued"])
                        self.books[book.book_id] = book
                except json.JSONDecodeError:
                    self.books = {}

library = Library()

# ----------------------
# Routes
# ----------------------

@app.route("/")
def index():
    return render_template("index.html",
                           total=library.total_books(),
                           issued=library.issued_count())

@app.route("/add", methods=["GET", "POST"])
def add_book():
    if request.method == "POST":
        book_id = request.form["book_id"]
        title = request.form["title"]
        author = request.form["author"]
        library.add_book(Book(book_id, title, author))
        return redirect("/")
    return render_template("add_book.html")

@app.route("/search", methods=["GET", "POST"])
def search():
    results = []
    if request.method == "POST":
        keyword = request.form["keyword"]
        results = library.search(keyword)
    return render_template("search.html", results=results)

@app.route("/issue/<book_id>")
def issue(book_id):
    library.issue_book(book_id)
    return redirect("/search")

@app.route("/return/<book_id>")
def return_book(book_id):
    library.return_book(book_id)
    return redirect("/search")

# ----------------------
# New Dashboard Routes
# ----------------------

@app.route("/list_all_books")
def list_all_books():
    books = list(library.books.values())
    return render_template("search.html", results=books)

@app.route("/list_issued_books")
def list_issued_books():
    books = [book for book in library.books.values() if book.issued]
    return render_template("search.html", results=books)

if __name__ == "__main__":
    app.run(debug=True)