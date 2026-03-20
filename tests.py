"""
Тесты для T-Библиотеки
"""

import os
import unittest

# Use a separate test data file
import library as lib_module
lib_module.DATA_FILE = "test_library_data.json"

from library import Library, Book


class TestLibrary(unittest.TestCase):

    def setUp(self):
        # Clean up before each test
        if os.path.exists(lib_module.DATA_FILE):
            os.remove(lib_module.DATA_FILE)
        self.lib = Library()

    def tearDown(self):
        if os.path.exists(lib_module.DATA_FILE):
            os.remove(lib_module.DATA_FILE)

    # ── Add ──────────────────────────────────────────────────────────────────

    def test_add_book(self):
        book = self.lib.add_book("Властелин колец", "Толкин", "Фэнтези", 1954, "Эпос")
        self.assertEqual(len(self.lib.books), 1)
        self.assertEqual(book.title, "Властелин колец")
        self.assertEqual(book.id, 1)

    def test_add_multiple_books_increments_id(self):
        b1 = self.lib.add_book("Книга 1", "Автор 1", "Жанр", 2000, "")
        b2 = self.lib.add_book("Книга 2", "Автор 2", "Жанр", 2001, "")
        self.assertEqual(b1.id, 1)
        self.assertEqual(b2.id, 2)

    # ── Delete ───────────────────────────────────────────────────────────────

    def test_delete_existing_book(self):
        book = self.lib.add_book("Удалить меня", "Автор", "Жанр", 2020, "")
        result = self.lib.delete_book(book.id)
        self.assertTrue(result)
        self.assertEqual(len(self.lib.books), 0)

    def test_delete_nonexistent_book(self):
        result = self.lib.delete_book(999)
        self.assertFalse(result)

    # ── Read status ──────────────────────────────────────────────────────────

    def test_set_read_status(self):
        book = self.lib.add_book("Книга", "Автор", "Жанр", 2022, "")
        self.assertFalse(book.is_read)
        self.lib.set_read_status(book.id, True)
        self.assertTrue(book.is_read)
        self.lib.set_read_status(book.id, False)
        self.assertFalse(book.is_read)

    # ── Favorites ────────────────────────────────────────────────────────────

    def test_toggle_favorite(self):
        book = self.lib.add_book("Книга", "Автор", "Жанр", 2022, "")
        self.assertFalse(book.is_favorite)
        result = self.lib.toggle_favorite(book.id)
        self.assertTrue(result)
        self.assertTrue(book.is_favorite)
        result = self.lib.toggle_favorite(book.id)
        self.assertFalse(result)

    def test_favorites_list(self):
        b1 = self.lib.add_book("Книга 1", "Автор", "Жанр", 2020, "")
        b2 = self.lib.add_book("Книга 2", "Автор", "Жанр", 2021, "")
        self.lib.toggle_favorite(b1.id)
        favs = self.lib.favorites()
        self.assertEqual(len(favs), 1)
        self.assertEqual(favs[0].id, b1.id)

    # ── Search ────────────────────────────────────────────────────────────────

    def test_search_by_title(self):
        self.lib.add_book("Python для всех", "Автор", "IT", 2020, "")
        self.lib.add_book("Java в деталях", "Автор", "IT", 2021, "")
        results = self.lib.search("python")
        self.assertEqual(len(results), 1)

    def test_search_by_author(self):
        self.lib.add_book("Книга", "Иванов", "Жанр", 2020, "")
        self.lib.add_book("Другая", "Петров", "Жанр", 2021, "")
        results = self.lib.search("иванов")
        self.assertEqual(len(results), 1)

    def test_search_by_description(self):
        self.lib.add_book("Книга", "Автор", "Жанр", 2020, "Увлекательная история про приключения")
        results = self.lib.search("приключения")
        self.assertEqual(len(results), 1)

    def test_search_no_results(self):
        self.lib.add_book("Книга", "Автор", "Жанр", 2020, "")
        results = self.lib.search("xyznotfound")
        self.assertEqual(len(results), 0)

    # ── Filter ────────────────────────────────────────────────────────────────

    def test_filter_by_genre(self):
        self.lib.add_book("Книга 1", "Автор", "Фэнтези", 2020, "")
        self.lib.add_book("Книга 2", "Автор", "Детектив", 2021, "")
        results = self.lib.filter_books(genre="Фэнтези")
        self.assertEqual(len(results), 1)

    def test_filter_read(self):
        b1 = self.lib.add_book("Книга 1", "Автор", "Жанр", 2020, "")
        b2 = self.lib.add_book("Книга 2", "Автор", "Жанр", 2021, "")
        self.lib.set_read_status(b1.id, True)
        self.assertEqual(len(self.lib.filter_books(read_status="read")), 1)
        self.assertEqual(len(self.lib.filter_books(read_status="unread")), 1)

    # ── Sort ─────────────────────────────────────────────────────────────────

    def test_sort_by_title(self):
        self.lib.add_book("Б Книга", "Автор", "Жанр", 2020, "")
        self.lib.add_book("А Книга", "Автор", "Жанр", 2021, "")
        sorted_books = self.lib.sorted_books("title")
        self.assertEqual(sorted_books[0].title, "А Книга")

    def test_sort_by_year(self):
        self.lib.add_book("Книга", "Автор", "Жанр", 2010, "")
        self.lib.add_book("Другая", "Автор", "Жанр", 2005, "")
        sorted_books = self.lib.sorted_books("year")
        self.assertEqual(sorted_books[0].year, 2005)

    # ── Persistence ──────────────────────────────────────────────────────────

    def test_save_and_load(self):
        self.lib.add_book("Сохранённая книга", "Автор", "Жанр", 2023, "Описание")
        # Reload from file
        lib2 = Library()
        self.assertEqual(len(lib2.books), 1)
        self.assertEqual(lib2.books[0].title, "Сохранённая книга")

    def test_persistence_preserves_fields(self):
        book = self.lib.add_book("Книга", "Автор", "Жанр", 2023, "Описание")
        self.lib.set_read_status(book.id, True)
        self.lib.toggle_favorite(book.id)
        lib2 = Library()
        loaded = lib2.get_book(book.id)
        self.assertTrue(loaded.is_read)
        self.assertTrue(loaded.is_favorite)

    def test_id_counter_persists(self):
        self.lib.add_book("Книга 1", "Автор", "Жанр", 2020, "")
        lib2 = Library()
        b2 = lib2.add_book("Книга 2", "Автор", "Жанр", 2021, "")
        self.assertEqual(b2.id, 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
