CREATE EXTENSION IF NOT EXISTS "uuid-ossp";


-- Drop tables if they already exist so we can run this script multiple times safely.
-- We drop 'books' first because it depends on 'authors'.
DROP TABLE IF EXISTS books_authors;
DROP TABLE IF EXISTS books;
DROP TABLE IF EXISTS authors;

-- Create the authors table
CREATE TABLE authors (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(), -- Unique ID using UUID
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    bio TEXT,
    email VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create the books table
CREATE TABLE books (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(), -- Unique ID using UUID
    title VARCHAR(255) NOT NULL,
    description TEXT,
    published_date DATE,
    isbn VARCHAR(20) UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create junction table for books and authors
CREATE TABLE books_authors(

    book_id UUID NOT NULL, 
    FOREIGN KEY (book_id) REFERENCES books (id),

    author_id UUID NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors (id) ON DELETE RESTRICT,

    PRIMARY KEY(book_id, author_id)
)
