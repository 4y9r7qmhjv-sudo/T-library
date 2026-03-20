"""
T-Библиотека — Консольный интерфейс
"""

from library import Library


# ── Helpers ──────────────────────────────────────────────────────────────────

BANNER = r"""
  ╔══════════════════════════════════════════════════════╗
  ║            📚  T - Б И Б Л И О Т Е К А  📚          ║
  ║          Ваш персональный менеджер книг              ║
  ╚══════════════════════════════════════════════════════╝
"""

MAIN_MENU = """
  ╔══════════════════════════╗
  ║       ГЛАВНОЕ МЕНЮ       ║
  ╠══════════════════════════╣
  ║  1. Добавить книгу       ║
  ║  2. Просмотр библиотеки  ║
  ║  3. Поиск книги          ║
  ║  4. Избранное            ║
  ║  5. Управление книгой    ║
  ║  6. Удалить книгу        ║
  ║  0. Выход                ║
  ╚══════════════════════════╝
"""


def hr():
    print("  " + "─" * 48)


def prompt(text: str) -> str:
    return input(f"  ➤ {text}: ").strip()


def pause():
    input("\n  [Нажмите Enter для продолжения...]")


def print_books(books):
    if not books:
        print("\n  ℹ Книги не найдены.")
        return
    print()
    for b in books:
        print("  " + b.short_str())


# ── Sections ─────────────────────────────────────────────────────────────────

def add_book(lib: Library):
    print("\n  ── Добавление новой книги ──")
    title = prompt("Название")
    if not title:
        print("  ✗ Название не может быть пустым.")
        return
    author = prompt("Автор")
    if not author:
        print("  ✗ Автор не может быть пустым.")
        return
    genre = prompt("Жанр")
    year_str = prompt("Год издания")
    try:
        year = int(year_str)
    except ValueError:
        print("  ✗ Некорректный год.")
        return
    description = prompt("Краткое описание")

    book = lib.add_book(title, author, genre, year, description)
    print(f"\n  ✔ Книга добавлена! (ID: {book.id})")
    print(book.full_str())


def view_books(lib: Library):
    while True:
        print("\n  ── Просмотр библиотеки ──")
        print(f"  Всего книг: {len(lib.books)}")
        print("""
  Сортировка:   a) по названию   b) по автору   c) по году
  Фильтр:       d) по жанру      e) прочитанные f) непрочитанные
  Показать все: Enter
  Назад:        0
        """)
        choice = prompt("Выбор").lower()

        if choice == "0":
            break
        elif choice == "a" or choice == "":
            books = lib.sorted_books("title")
        elif choice == "b":
            books = lib.sorted_books("author")
        elif choice == "c":
            books = lib.sorted_books("year")
        elif choice == "d":
            genres = lib.genres()
            if not genres:
                print("  ℹ Жанров пока нет.")
                continue
            print("  Доступные жанры: " + ", ".join(genres))
            g = prompt("Введите жанр")
            books = lib.filter_books(genre=g)
        elif choice == "e":
            books = lib.filter_books(read_status="read")
        elif choice == "f":
            books = lib.filter_books(read_status="unread")
        else:
            print("  ✗ Неизвестная команда.")
            continue

        print_books(books)
        pause()


def search_books(lib: Library):
    print("\n  ── Поиск книги ──")
    query = prompt("Ключевое слово (название / автор / описание)")
    if not query:
        return
    results = lib.search(query)
    print(f"\n  Найдено: {len(results)}")
    print_books(results)
    pause()


def favorites_menu(lib: Library):
    print("\n  ── Избранные книги ──")
    favs = lib.favorites()
    print(f"  Книг в избранном: {len(favs)}")
    print_books(favs)
    pause()


def manage_book(lib: Library):
    print("\n  ── Управление книгой ──")
    id_str = prompt("Введите ID книги (0 — отмена)")
    if id_str == "0":
        return
    try:
        book_id = int(id_str)
    except ValueError:
        print("  ✗ Некорректный ID.")
        return

    book = lib.get_book(book_id)
    if not book:
        print("  ✗ Книга с таким ID не найдена.")
        return

    print(book.full_str())
    print("""
  Действия:
    1. Отметить как прочитанную
    2. Отметить как непрочитанную
    3. Добавить / убрать из избранного
    0. Назад
    """)
    action = prompt("Действие")

    if action == "1":
        lib.set_read_status(book_id, True)
        print("  ✔ Статус: прочитана.")
    elif action == "2":
        lib.set_read_status(book_id, False)
        print("  ✔ Статус: не прочитана.")
    elif action == "3":
        result = lib.toggle_favorite(book_id)
        if result:
            print("  ★ Добавлена в избранное.")
        else:
            print("  ☆ Убрана из избранного.")
    elif action == "0":
        pass
    else:
        print("  ✗ Неизвестное действие.")


def delete_book(lib: Library):
    print("\n  ── Удаление книги ──")
    id_str = prompt("Введите ID книги (0 — отмена)")
    if id_str == "0":
        return
    try:
        book_id = int(id_str)
    except ValueError:
        print("  ✗ Некорректный ID.")
        return

    book = lib.get_book(book_id)
    if not book:
        print("  ✗ Книга с таким ID не найдена.")
        return

    print(book.full_str())
    confirm = prompt("Удалить? (да / нет)").lower()
    if confirm in ("да", "д", "yes", "y"):
        lib.delete_book(book_id)
        print("  ✔ Книга удалена.")
    else:
        print("  Отменено.")


# ── Main loop ────────────────────────────────────────────────────────────────

def main():
    print(BANNER)
    lib = Library()
    print()

    while True:
        print(MAIN_MENU)
        choice = prompt("Выберите пункт меню")

        if choice == "1":
            add_book(lib)
        elif choice == "2":
            view_books(lib)
        elif choice == "3":
            search_books(lib)
        elif choice == "4":
            favorites_menu(lib)
        elif choice == "5":
            manage_book(lib)
        elif choice == "6":
            delete_book(lib)
        elif choice == "0":
            print("\n  До свидания! 📚\n")
            break
        else:
            print("  ✗ Неизвестный пункт. Попробуйте ещё раз.")


if __name__ == "__main__":
    main()
