from enum import Enum
from pydantic import BaseModel
from datetime import date
from typing import List, Optional, Dict
from fastapi import FastAPI, HTTPException, status
from fastapi.encoders import jsonable_encoder

app = FastAPI(title="Book Library API")


class BookCategory(str, Enum):
    # """Enum for book categories"""

    FICTION = "fiction"
    NONFICTION = "nonfiction"
    SCIENCE = "science"
    HISTORY = "history"
    BIOGRAPHY = "biography"
    TECHNOLOGY = "technology"
    OTHER = "other"


class BookCreate(BaseModel):
    title: str
    author: str
    category: BookCategory
    published_date: date
   
class Book(BookCreate):
    id: int

class AuthorSummary(BaseModel):
    author: str
    book_count: int


class CategorySummary(BaseModel):
    category: str
    book_count: int    

class Database:
    # """In-memory database template for books"""

    def __init__(self):
        self._books: List[Book] = []

        self._current_id = 1

    def generate_id(self) -> int:
        # """Generate next book ID"""
        id=self._current_id
        self._current_id+=1
        return id

    def add_book(self, book: BookCreate) -> Book:
        # """Add a new book to the database"""
        self._books.append(book)
        return book

    def get_all_books(self) -> List[Book]:
        # """Return all books"""
        return self._books
    
    def get_book_by_id(self, book_id: int) -> Optional[Book]:
        """Find a book by ID"""
        # TODO: Implement lookup by ID
        for book in self._books:
            if book.id==book_id:
                return book
        return None
    
    def update_book(self, book_id: int, updates: dict) -> Optional[Book]:
        """Update book details by ID"""
        # TODO: Implement update
        for book in self._books:
            if book.id == book_id:
                for key, value in updates.items():
                    setattr(book, key, value)
                return book
        return None
    

    def delete_book(self, book_id: int) -> bool:
        """Delete a book by ID"""
        # TODO: Implement delete
        for book in self._books:
            if book.id == book_id:
                self._books.remove(book)
                return book
            
        return None    
        

    def get_books_by_category(self, category: BookCategory) -> List[Book]:
        """Retrieve all books in a given category"""
        # TODO: Implement category filter
        book_category=[book for book in self._books if book.category==category]
        return book_category

    def get_author_summary(self) -> List[AuthorSummary]:
        """Return count of books per author"""
        # TODO: Implement author summary
        authors = []
        author_counts = {}


        for book in self._books:
            if book.author in author_counts:
                author_counts[book.author] += 1
            else:
                author_counts[book.author] = 1

        for author, count in author_counts.items():
            each_author=AuthorSummary(
                author=author,
                book_count=count
            )
            authors.append(each_author)
        return authors    


    def get_category_summary(self) -> List[CategorySummary]:
        """Return count of books per category"""
        # TODO: Implement category summary
        categories = []
        category_counts = {}


        for book in self._books:
            if book.category in category_counts:
                category_counts[book.category] += 1
            else:
                category_counts[book.category] = 1

        for category, count in category_counts.items():
            each_category=CategorySummary(
                category=category,
                book_count=count
            )
            categories.append(each_category)
        return categories

db = Database() 

#Endpoints

@app.get("/")
def home():
    return {"message": "Welcome to Book Library API"}

@app.post("/books", status_code=status.HTTP_201_CREATED)
def create_book(book: BookCreate):
    # """Add a new book"""
    if not book.title or not book.author or not book.category or not book.published_date:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="All fields required"
        )
    new_book = Book(
        id=db.generate_id(),
        title=book.title,
        author=book.author,
        category=book.category,
        published_date=book.published_date
    )
    
    db.add_book(new_book)
    return {
        "success": True,
        "data": jsonable_encoder(new_book),
        "message": "Book added successfully"
    }
    

@app.get("/books")
def list_books(category: Optional[BookCategory] = None) -> List[Book]:
    """List all books or filter by category"""
    # TODO: Return db.get_all_books or db.get_books_by_category
    if category == None:
        return db.get_all_books()
    else:
        filtered=db.get_books_by_category(category)
        if not filtered:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No books found in category: {category.value}"
            )
        else:
            return filtered



@app.get("/books/{book_id}")
def get_book(book_id: int):
    """Retrieve a book by ID"""
    # TODO: Return db.get_book_by_id or raise 404
    book=db.get_book_by_id(book_id)
    if book:
        return book
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No book with such id"
        )

@app.put("/books/{book_id}")
def update_book(book_id: int, updates: BookCreate):
    """Update a book by ID"""
    # TODO: Call db.update_book and return updated book

    book = db.get_book_by_id(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No book with such id"
        )
    
    update_data = updates.model_dump()
    updated_book = db.update_book(book_id, update_data)

    return {
        "success": True,
        "data": jsonable_encoder(updated_book),
        "message": "Book updated successfully"
    }


@app.delete("/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_book(book_id: int):
    """Delete a book by ID"""
    # TODO: Call db.delete_book or raise 404
    removed_book=db.delete_book(book_id)
    if not removed_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No book with such id"

        )
    

@app.get("/summary/authors")
def author_summary():
    """Return summary of books per author"""
    # TODO: Call db.get_author_summary
    return db.get_author_summary()

@app.get("/summary/categories")
def category_summary():
    """Return summary of books per category"""
    # TODO: Call db.get_category_summary
    return db.get_category_summary()
