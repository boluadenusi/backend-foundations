# pyrefly: ignore [missing-import]
from flask import Blueprint, jsonify, request
from app.database import get_connection, release_connection

books_bp = Blueprint("books", __name__)

@books_bp.route("/books", methods=["GET"])
def get_books():
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT books.title as title, books.id as book_id, books.isbn as isbn, books.description as description, books.published_date as published_date, books_authors.author_id as author_id, authors.first_name as first_name, authors.last_name as last_name FROM books JOIN books_authors ON books.id = books_authors.book_id JOIN authors ON books_authors.author_id = authors.id")
            books = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            result = [dict(zip(columns, row)) for row in books]
            if len(result) == 0:
                return jsonify({"message": "No books found"}), 200
        return jsonify(result)
     
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error fetching books: {e}")
        return jsonify({"error": "Failed to fetch books"}), 500
    finally: 
        if conn:
            release_connection(conn)


# example of the payload for creating a book
# {
#     "title": "Crime and Punishment",
#     "description": "A novel by Fyodor Dostoevsky that explores the psychological anguish and moral dilemmas of an impoverished ex-student who plans to kill a pawnbroker for her money.",
#     "published_date": "1866-01-01",
#     "isbn": "978-0140449136",
#     "author_id": 1
# }
# TODO: Add idempotency check for creating a book to avoid duplicates based on ISBN.
@books_bp.route("/books", methods=["POST"])
def create_book():
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            data = request.get_json()
            cursor.execute("INSERT INTO books (title, description, published_date, isbn) VALUES (%s, %s, %s, %s) RETURNING *", (data["title"], data["description"], data["published_date"], data["isbn"]))
            created_book = cursor.fetchone()
            book_id = created_book[0]
            cursor.execute("INSERT INTO books_authors (book_id, author_id) VALUES (%s, %s) RETURNING *", (book_id, data["author_id"]) ) 
            conn.commit()
            created_book_dict = dict(zip([desc[0] for desc in cursor.description], created_book))
        return jsonify({"message": "Book created successfully", "data": created_book_dict}), 201
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error creating book: {e}")
        return jsonify({"error": "Failed to create book"}), 500
    finally:
        if conn:
            release_connection(conn)

@books_bp.route("/books/<string:book_id>", methods=["GET"])
def get_book(book_id):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
            book = cursor.fetchone()
            if book is None:
                return jsonify({"message": "Book not found"}), 404
            columns = [desc[0] for desc in cursor.description]
            result = dict(zip(columns, book))
        return jsonify(result)
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error fetching book: {e}")
        return jsonify({"error": "Failed to fetch book"}), 500
    finally:
        if conn:
            release_connection(conn)


@books_bp.route("/books/<string:book_id>", methods=["PUT"])
def update_book(book_id):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            data = request.get_json()
            cursor.execute("UPDATE books SET title = %s, description = %s, published_date = %s, isbn = %s, author_id = %s WHERE id = %s RETURNING *", (data["title"], data["description"], data["published_date"], data["isbn"], data["author_id"], book_id))
            updated_book = cursor.fetchone()
            if updated_book is None:
                return jsonify({"message": "Book not found"}), 404
            updated_book_dict = dict(zip([desc[0] for desc in cursor.description], updated_book))
            conn.commit()
        return jsonify({"message": "Book updated successfully", "data": updated_book_dict}), 200
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating book: {e}")
        return jsonify({"error": "Failed to update book"}), 500
    finally:
        if conn:
            release_connection(conn)

@books_bp.route("/books/<string:book_id>", methods=["DELETE"])
def delete_book(book_id):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM books WHERE id = %s RETURNING *", (book_id,))
            deleted_book = cursor.fetchone()
            if deleted_book is None:
                return jsonify({"message": "Book not found"}), 404
            deleted_book_dict = dict(zip([desc[0] for desc in cursor.description], deleted_book))
            conn.commit()
        return jsonify({"message": "Book deleted successfully", "data": deleted_book_dict}), 200
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting book: {e}")
        return jsonify({"error": "Failed to delete book"}), 500
    finally:
        if conn:
            release_connection(conn)