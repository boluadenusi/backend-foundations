from app.database import get_connection, release_connection
from flask import Blueprint, jsonify, request

authors_bp = Blueprint("authors", __name__)

@authors_bp.route("/authors", methods=["GET"])
def get_authors():
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM authors")
            authors = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            result = [dict(zip(columns, row)) for row in authors]
            if len(result) == 0:
                return jsonify({"message": "No authors found"}), 200
        return jsonify(result)
     
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error fetching authors: {e}")
        return jsonify({"error": "Failed to fetch authors"}), 500
    finally: 
        if conn:
            release_connection(conn)


# example of the payload for creating an author
# {
#     "first_name": "Fyodor",
#     "last_name": "Dostoevsky",
#     "bio": "Fyodor Dostoevsky was a Russian novelist, short story writer, essayist, and journalist. He is best known for his novels Crime and Punishment, The Brothers Karamazov, and The Idiot.",
#     "email": "fyodor.dostoevsky@example.com"
# }
# TODO: Add idempotency check for creating an author to avoid duplicates based on email.
@authors_bp.route("/authors", methods=["POST"])
def create_author():
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            data = request.get_json()
            cursor.execute("INSERT INTO authors (first_name, last_name, bio, email) VALUES (%s, %s, %s, %s) RETURNING *", (data["first_name"], data["last_name"], data["bio"], data["email"]))
            conn.commit()
            created_author = cursor.fetchone()
            created_author_dict = dict(zip([desc[0] for desc in cursor.description], created_author))
        return jsonify({"message": "Author created successfully", "data": created_author_dict}), 201
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error creating author: {e}")
        return jsonify({"error": "Failed to create author"}), 500
    finally:
        if conn:
            release_connection(conn)

@authors_bp.route("/authors/<string:author_id>", methods=["GET"])
def get_author(author_id):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM authors WHERE id = %s", (author_id,))
            author = cursor.fetchone()
            if author is None:
                return jsonify({"message": "Author not found"}), 404
            columns = [desc[0] for desc in cursor.description]
            result = dict(zip(columns, author))
        return jsonify(result)
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error fetching author: {e}")
        return jsonify({"error": "Failed to fetch author"}), 500
    finally:
        if conn:
            release_connection(conn)

@authors_bp.route("/authors/<string:author_id>", methods=["PUT"])
def update_author(author_id):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            data = request.get_json()
            cursor.execute("UPDATE authors SET first_name = %s, last_name = %s, bio = %s, email = %s WHERE id = %s RETURNING *", (data["first_name"], data["last_name"], data["bio"], data["email"], author_id))
            updated_author = cursor.fetchone()
            if updated_author is None:
                return jsonify({"message": "Author not found"}), 404
            updated_author_dict = dict(zip([desc[0] for desc in cursor.description], updated_author))
            conn.commit()
        return jsonify({"message": "Author updated successfully", "data": updated_author_dict}), 200
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error updating author: {e}")
        return jsonify({"error": "Failed to update author"}), 500
    finally:
        if conn:
            release_connection(conn)

@authors_bp.route("/authors/<string:author_id>", methods=["DELETE"])
def delete_author(author_id):
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("DELETE FROM authors WHERE id = %s RETURNING *", (author_id,))
            deleted_author = cursor.fetchone()
            if deleted_author is None:
                return jsonify({"message": "Author not found"}), 404
            deleted_author_dict = dict(zip([desc[0] for desc in cursor.description], deleted_author))
            conn.commit()
        return jsonify({"message": "Author deleted successfully", "data": deleted_author_dict}), 200
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"Error deleting author: {e}")
        return jsonify({"error": "Failed to delete author"}), 500
    finally:
        if conn:
            release_connection(conn)