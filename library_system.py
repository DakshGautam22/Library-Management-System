import json
import os
import sys
from dataclasses import dataclass, asdict
from typing import List, Optional

DATA_FILE = "library_data.json"

@dataclass
class Book:
    id: int
    title: str
    author: str
    year: int
    genre: str
    available: bool = True
    borrower: Optional[str] = None


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def load_books() -> List[Book]:
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            raw_data = json.load(file)
            return [Book(**book) for book in raw_data]
    except (json.JSONDecodeError, TypeError):
        print("Error: Could not read the library data file. Starting with an empty library.")
        return []


def save_books(books: List[Book]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump([asdict(book) for book in books], file, indent=2)


def next_book_id(books: List[Book]) -> int:
    return max((book.id for book in books), default=0) + 1


def prompt_input(prompt: str, cast_type=str, allow_empty: bool = False):
    while True:
        value = input(prompt).strip()
        if not value and allow_empty:
            return None
        if not value:
            print("Please enter a value.")
            continue
        try:
            return cast_type(value)
        except ValueError:
            print(f"Invalid input type. Please enter a valid {cast_type.__name__}.")


def find_book(books: List[Book], book_id: int) -> Optional[Book]:
    for book in books:
        if book.id == book_id:
            return book
    return None


def show_books(books: List[Book]) -> None:
    if not books:
        print("No books are currently in the library.")
        return

    print("\nLibrary Books:")
    print("ID  Title                          Author              Year  Genre           Status")
    print("--- ------------------------------ ------------------- ----- --------------- --------")
    for book in books:
        status = "Available" if book.available else f"Lent to {book.borrower}"
        print(f"{book.id:<3} {book.title[:30]:<30} {book.author[:19]:<19} {book.year:<5} {book.genre[:15]:<15} {status}")
    print()


def add_book(books: List[Book]) -> None:
    print("\nAdd a New Book")
    title = prompt_input("Title: ")
    author = prompt_input("Author: ")
    year = prompt_input("Year: ", int)
    genre = prompt_input("Genre: ")
    book_id = next_book_id(books)
    books.append(Book(id=book_id, title=title, author=author, year=year, genre=genre))
    save_books(books)
    print(f"Book '{title}' added with ID {book_id}.\n")


def remove_book(books: List[Book]) -> None:
    if not books:
        print("No books are available to remove.\n")
        return
    show_books(books)
    book_id = prompt_input("Enter the ID of the book to remove: ", int)
    book = find_book(books, book_id)
    if not book:
        print("Book not found.\n")
        return
    books.remove(book)
    save_books(books)
    print(f"Book '{book.title}' has been removed.\n")


def lend_book(books: List[Book]) -> None:
    if not books:
        print("No books are available to lend.\n")
        return
    show_books(books)
    book_id = prompt_input("Enter the ID of the book to lend: ", int)
    book = find_book(books, book_id)
    if not book:
        print("Book not found.\n")
        return
    if not book.available:
        print(f"Book is already lent to {book.borrower}.\n")
        return
    borrower = prompt_input("Enter borrower name: ")
    book.available = False
    book.borrower = borrower
    save_books(books)
    print(f"Book '{book.title}' is now lent to {borrower}.\n")


def return_book(books: List[Book]) -> None:
    if not books:
        print("No books are currently in the library.\n")
        return
    lent_books = [book for book in books if not book.available]
    if not lent_books:
        print("No books are currently lent out.\n")
        return
    print("\nLent Out Books:")
    for book in lent_books:
        print(f"{book.id}: {book.title} (borrower: {book.borrower})")
    book_id = prompt_input("Enter the ID of the returned book: ", int)
    book = find_book(books, book_id)
    if not book or book.available:
        print("Book is not currently lent out or does not exist.\n")
        return
    book.available = True
    book.borrower = None
    save_books(books)
    print(f"Book '{book.title}' has been returned.\n")


def search_books(books: List[Book]) -> None:
    query = prompt_input("Search by title, author, or genre: ")
    query_lower = query.lower()
    found = [book for book in books if query_lower in book.title.lower() or query_lower in book.author.lower() or query_lower in book.genre.lower()]
    if not found:
        print(f"No books match '{query}'.\n")
        return
    print(f"\nSearch results for '{query}':")
    for book in found:
        status = "Available" if book.available else f"Lent to {book.borrower}"
        print(f"{book.id}: {book.title} by {book.author} ({book.year}) - {book.genre} - {status}")
    print()


def show_menu() -> None:
    print("Library Management System")
    print("=========================")
    print("1. Show all books")
    print("2. Add book")
    print("3. Remove book")
    print("4. Lend book")
    print("5. Return book")
    print("6. Search books")
    print("7. Exit")


def main() -> None:
    books = load_books()
    while True:
        clear_screen()
        show_menu()
        choice = input("Choose an option (1-7): ").strip()
        if choice == "1":
            clear_screen()
            show_books(books)
        elif choice == "2":
            clear_screen()
            add_book(books)
        elif choice == "3":
            clear_screen()
            remove_book(books)
        elif choice == "4":
            clear_screen()
            lend_book(books)
        elif choice == "5":
            clear_screen()
            return_book(books)
        elif choice == "6":
            clear_screen()
            search_books(books)
        elif choice == "7":
            print("Goodbye!\n")
            sys.exit(0)
        else:
            print("Invalid selection. Please choose a valid option.\n")
        input("Press Enter to continue...")


if __name__ == "__main__":
    main()
