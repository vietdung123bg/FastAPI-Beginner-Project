from fastapi import Body, FastAPI
from typing import Any
import logging
import sys

# Explicitly add a handler to the stream (terminal)
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s:  %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

app = FastAPI()

BOOKS = [
    {'title': 'Title One', 'author': 'Author One', 'category': 'science'},
    {'title': 'Title Two', 'author': 'Author Two', 'category': 'science'},
    {'title': 'Title Three', 'author': 'Author Three', 'category': 'history'},
    {'title': 'Title Four', 'author': 'Author Four', 'category': 'math'},
    {'title': 'Title Five', 'author': 'Author Five', 'category': 'math'},
    {'title': 'Title Six', 'author': 'Author Two', 'category': 'math'}
]

@app.get("/api-endpoint")
async def first_api():
    return BOOKS

@app.get("/books/by_title/{book_title}")
# book_title will be path parameter like /books/Title%20One => book_title = Title One
async def read_book(book_title: str):
    for book in BOOKS:
        if book['title'].casefold() == book_title.casefold():
            return book
    return None

@app.get("/books/")
# category will be query parameter like: /books/?category=science
async def read_category_by_query(category: str):
    books_to_return = []
    for book in BOOKS:
        if book['category'].casefold() == category.casefold():
            books_to_return.append(book)
    return books_to_return

# Combine path parameter with query parameter
@app.get("/books/by_author/{book_author}")
async def read_author_category_by_query(book_author: str, category: str):
    books_to_return = []

    for book in BOOKS:
        if book.get("author").casefold() == book_author.casefold() \
                and book.get('category').casefold() == category.casefold():
            books_to_return.append(book)

    return books_to_return

# POST HTTP method
@app.post("/books/create_book")
# - Body is {"title": "Title Seven", "author": "Author Two", "category": "math"}, do not use single ' like {'title': 'Title Six', 'author': 'Author Two', 'category': 'math'}
# - Body() with effectively “any JSON” (no strong validation)
async def create_book(new_book=Body()):
    BOOKS.append(new_book)

# PUT HTTP method
@app.put("/books/update_book")
async def update_book(updated_book: Any = Body()):
    for i in range(len(BOOKS)):
        if BOOKS[i].get('title').casefold() == updated_book.get('title').casefold():
            BOOKS[i] = updated_book

    return BOOKS

# DELETE HTTP method
@app.delete("/books/delete_book/{book_title}")
async def delete_book(book_title: str):
    for i in range(len(BOOKS)):
        if BOOKS[i].get('title').casefold() == book_title.casefold():
            BOOKS.pop(i)
            break

    return BOOKS

# Get all books from a specific author using path or query parameters
@app.get("/books/by_author_book/{book_author}")
async def read_book_by_author_path(book_author: str):
    books_to_return = []
    for book in BOOKS:
        if book.get('author').casefold() == book_author.casefold():
            books_to_return.append(book)

    return books_to_return

@app.get("/books/by_author/")
async def read_book_by_author_query(book_author: str):
    books_to_return = []
    for book in BOOKS:
        if book.get('author').casefold() == book_author.casefold():
            books_to_return.append(book)

    return books_to_return