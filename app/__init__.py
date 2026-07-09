# pyrefly: ignore [missing-import]
from flask import Flask

def create_app():
    app = Flask(__name__)

    from .routes.books import books_bp
    from .routes.authors import authors_bp
    
    app.register_blueprint(books_bp)
    app.register_blueprint(authors_bp)
    
    return app