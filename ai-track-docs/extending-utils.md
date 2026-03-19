# Extending `utils.py`

`samples/book-app-project/utils.py` contains all display helpers for the Book Collection CLI. It has no side effects on book data — changes here only affect what the user sees, not what gets stored.

## Module contract

| Function                   | Inputs           | Outputs                | Side effects |
| -------------------------- | ---------------- | ---------------------- | ------------ |
| `print_menu()`             | —                | stdout                 | none         |
| `get_user_choice()`        | stdin            | `str`                  | none         |
| `get_book_details()`       | stdin            | `tuple[str, str, int]` | none         |
| `_book_status_label(book)` | `Book`           | `str`                  | none         |
| `print_books(books)`       | `Iterable[Book]` | stdout                 | none         |

`_book_status_label` is a private helper (leading underscore). It is tested directly but should not be imported by application code outside this module.

---

## How to add a new display helper

1. **Write the function** in `utils.py`. Keep it pure — print/return only, no writes to `data.json` or mutations of book objects.

2. **Add a docstring** following the existing pattern:

   ```python
   def my_helper(books) -> None:
       """One-line summary.

       Args:
           books: Iterable of Book objects.
       """
   ```

3. **Add a test** in `tests/test_books.py` under the `utils.*` section. Use `capsys` to capture stdout:

   ```python
   def test_my_helper(capsys):
       """One-line description of what this test asserts."""
       my_helper([Book("Title", "Author", 2000)])
       captured = capsys.readouterr()
       assert "Title" in captured.out
   ```

4. **Run the suite** to confirm no regressions:
   ```bash
   cd samples/book-app-project
   pytest tests/test_books.py -v
   ```

---

## How to change the status labels

The displayed strings (`✅ Read` / `📖 Unread`) are defined in one place:

```python
# utils.py
def _book_status_label(book) -> str:
    return "✅ Read" if book.read else "📖 Unread"
```

Edit only the string literals here. Then update the two assertions in `test_book_status_label()` to match:

```python
# tests/test_books.py
def test_book_status_label():
    assert _book_status_label(Book("X", "Y", 2000, read=True))  == "✅ Read"   # ← update
    assert _book_status_label(Book("X", "Y", 2000, read=False)) == "📖 Unread" # ← update
```

The three `capsys` tests (`test_print_books_read`, `test_print_books_unread`) will also need their string assertions updated to match.

---

## What not to do

- **Do not add business logic here.** Methods that add, remove, or search books belong in `books.py → BookCollection`.
- **Do not read or write `data.json` from utils.** File I/O lives in `BookCollection.load_books()` / `save_books()`.
- **Do not import `utils` from `books.py`.** The dependency only goes one way: `book_app.py` → `utils.py` + `books.py`.
