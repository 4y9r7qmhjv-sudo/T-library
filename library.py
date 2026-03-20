"""
T-Библиотека — Менеджер личной библиотеки
"""

import json
import os
from datetime import datetime


DATA_FILE = "library_data.json"


class Book:
    def __init__(self, book_id, title, author, genre, year, description,
                 is_read=False, is_favorite=False):
        self.id = book_id
        self.title = title
        self.author = author
        self.genre = genre
        self.year = year
        self.description = description
        self.is_read = is_read
        self.is_favorite = is_favorite
        self.added_at = datetime.now().isoformat()

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "author": self.author,
            "genre": self.genre,
            "year": self.year,
            "description": self.description,
            "is_read": self.is_read,
            "is_favorite": self.is_favorite,
            "added_at": self.added_at,
        }

    @classmethod
    def from_dict(cls, data):
        book = cls(
            book_id=data["id"],
            title=data["title"],
            author=data["author"],
            genre=data["genre"],
            year=data["year"],
            description=data["description"],
            is_read=data.get("is_read", False),
            is_favorite=data.get("is_favorite", False),
        )
        book.added_at = data.get("added_at", datetime.now().isoformat())
        return book

    def short_str(self):
        status = "✓" if self.is_read else "○"
        fav = "★" if self.is_favorite else " "
        return f"[{status}][{fav}] [{self.id}] «{self.title}» — {self.author} ({self.year}) | {self.genre}"

    def full_str(self):
        status = "Прочитана" if self.is_read else "Не прочитана"
        fav = "Да" if self.is_favorite else "Нет"
        return (
            f"\n{'─'*50}\n"
            f"  ID:          {self.id}\n"
            f"  Название:    {self.title}\n"
            f"  Автор:       {self.author}\n"
            f"  Жанр:        {self.genre}\n"
            f"  Год:         {self.year}\n"
            f"  Статус:      {status}\n"
            f"  Избранное:   {fav}\n"
            f"  Описание:    {self.description}\n"
            f"{'─'*50}"
        )


class Library:
    def __init__(self):
        self.books: list[Book] = []
        self._next_id = 1
        self.load()

    # ── Persistence ──────────────────────────────────────────────────────────

    def save(self):
        data = {
            "next_id": self._next_id,
            "books": [b.to_dict() for b in self.books],
        }
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self):
        if not os.path.exists(DATA_FILE):
            return
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self._next_id = data.get("next_id", 1)
            self.books = [Book.from_dict(b) for b in data.get("books", [])]
            print(f"  ✔ Загружено книг: {len(self.books)}")
        except (json.JSONDecodeError, KeyError) as e:
            print(f"  ⚠ Ошибка чтения файла данных: {e}")

    # ── CRUD ─────────────────────────────────────────────────────────────────

    def add_book(self, title, author, genre, year, description) -> Book:
        book = Book(self._next_id, title, author, genre, year, description)
        self._next_id += 1
        self.books.append(book)
        self.save()
        return book

    def get_book(self, book_id: int) -> Book | None:
        return next((b for b in self.books if b.id == book_id), None)

    def delete_book(self, book_id: int) -> bool:
        book = self.get_book(book_id)
        if book:
            self.books.remove(book)
            self.save()
            return True
        return False

    def set_read_status(self, book_id: int, is_read: bool) -> bool:
        book = self.get_book(book_id)
        if book:
            book.is_read = is_read
            self.save()
            return True
        return False

    def toggle_favorite(self, book_id: int) -> bool | None:
        book = self.get_book(book_id)
        if book:
            book.is_favorite = not book.is_favorite
            self.save()
            return book.is_favorite
        return None

    # ── Queries ───────────────────────────────────────────────────────────────

    def search(self, query: str) -> list[Book]:
        q = query.lower()
        return [
            b for b in self.books
            if q in b.title.lower()
            or q in b.author.lower()
            or q in b.description.lower()
        ]

    def filter_books(self, genre: str = None, read_status: str = None) -> list[Book]:
        result = self.books[:]
        if genre:
            result = [b for b in result if b.genre.lower() == genre.lower()]
        if read_status == "read":
            result = [b for b in result if b.is_read]
        elif read_status == "unread":
            result = [b for b in result if not b.is_read]
        return result

    def sorted_books(self, key: str = "title") -> list[Book]:
        if key == "author":
            return sorted(self.books, key=lambda b: b.author.lower())
        if key == "year":
            return sorted(self.books, key=lambda b: b.year)
        return sorted(self.books, key=lambda b: b.title.lower())

    def favorites(self) -> list[Book]:
        return [b for b in self.books if b.is_favorite]

    def genres(self) -> list[str]:
        return sorted({b.genre for b in self.books})
