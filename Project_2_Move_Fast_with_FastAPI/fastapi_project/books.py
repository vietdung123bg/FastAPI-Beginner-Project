from typing import Optional

from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field, ConfigDict
# Using status of starlette for HTTP Explicit Status Code Responses
from starlette import status

app = FastAPI()

# Create a new class Book
class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    publish_date: int

    def __init__(self, id: int, title: str, author: str, description: str, rating: int, publish_date: int) -> None:
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.publish_date = publish_date


# - We're going to want to create a new object, which is going to be our book request object, which we
# can use to validate all of our information coming in. So we can validate the book request.
# And if the book request matches our validation, well, then we can transform it into a book and then
# save that book to our list.
# - Therefore, we're using the object of book, which is our source of truth, and separating it from the
# request which we need to validate to be truthful.
class BookRequest(BaseModel):
    # - Add specific validation to each field within this Pedantics object.
    # -> To do this we need to import Field, which will allow us to be able to add validation
    # to each field of that request object.

    # - If we want this ID to be optional in the request, because a user that's
    # submitting a new book doesn't know the ID, because this book does not yet exist, we can wrap it in
    # something called an optional, and an optional is of part typing in Python.
    # - Which means it can either be an integer or it can be of type none, which is also null, and we now don't have to pass in zero.
    id: Optional[int] = Field(description="ID is not need on create", default=None)
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    # gt means greater than, lt means less than
    rating: int = Field(gt=-1, lt=6)
    publish_date: int = Field(gt=1990, lt=2031)

    # - Pydantic Configurations
    model_config = ConfigDict(json_schema_extra= {
            "example": {
                "title": "A new book",
                "author": "An author",
                "description": "A very nice book!",
                "rating": 5,
                "publish_date": 2029
            }
    })
BOOKS = []

BOOKS = [
    Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book!', 5, 2000),
    Book(2, 'Be Fast with FastAPI', 'codingwithroby', 'A great book!', 5, 2001),
    Book(3, 'Master Endpoints', 'codingwithroby', 'A awesome book!', 5, 2002),
    Book(4, 'HP1', 'Author 1', 'Book Description', 2, 2003),
    Book(5, 'HP2', 'Author 2', 'Book Description', 3, 2004),
    Book(6, 'HP3', 'Author 3', 'Book Description', 1, 2005)
]

# - status_code=status.HTTP_200_OK  explicitly saying after our read all books is successful, we want to return the status code of 200.
@app.get("/books", status_code=status.HTTP_200_OK)
async def get_books():
    return BOOKS

@app.get("/books/publish_book", status_code=status.HTTP_200_OK)
async def read_book_by_publish_date(published_date: int = Query(gt=1999, ls=3000)):
    books_to_return = []
    for book in BOOKS:
        if book.publish_date == published_date:
            books_to_return.append(book)

    return books_to_return

#=========================== Data Validation Path Parameters =========================================
# - From import FastAPI, we can also import path.
# - Path is a way for us to be able to validate path parameters.
# Fetch or get a Book by id
@app.get("/books/{book_id}")
async def get_book_by_id(book_id: int = Path(gt=0)):
    for book in BOOKS:
        if book.id == book_id:
            return book

    raise HTTPException(status_code=404, detail=f"Book id {book_id} not found")

@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int = Path(gt=0)):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == book_id:
            BOOKS.pop(i)
            break
    if not book_changed:
        raise HTTPException(status_code=404, detail=f"Book id {book_id} not found to delete")

#====================================== Data Validation Query Parameters ======================================
# - From FastAPI, we can import Query like Path
# - Let's add some query validation in this post method -> book_rating: int = Query(gt=0, lt=6)
# Fetch or get Books by Rating
@app.get("/books/ratings")
async def get_book_by_rating(book_rating: int = Query(gt=0, lt=6)):
    books_to_return = []
    for book in BOOKS:
        if book.rating == book_rating:
            books_to_return.append(book)

    return books_to_return

# Update Book with Put Request
@app.put("/books/update_book", status_code=status.HTTP_204_NO_CONTENT)
async def update_book(update_book: BookRequest):
    book_changed = False
    for i in range(len(BOOKS)):
        if BOOKS[i].id == update_book.id:
            BOOKS[i] = update_book
            book_changed = True
    if not book_changed:
        raise HTTPException(status_code=404, detail=f"Book id {update_book.id} not found to change")


#=========================== Create Pydantic BookRequest (Data Validation) ===========================
# - 201 which stands for Created. That's because we created a new object in our application.
@app.post("/create-book", status_code=status.HTTP_201_CREATED)
async def create_book(book_request: BookRequest):
    # ** operator will pass the key/value from BookRequest() into the Book() constructor
    new_book = Book(**book_request.model_dump())
    # Using create_id_of_book to create new id for new book
    BOOKS.append(create_id_of_book(new_book))

def create_id_of_book(book: Book):

    if len(BOOKS) > 0:
        book.id = BOOKS[-1].id + 1
    else:
        book.id = 1

    return book