# `models.py` Documentation

`models.py` holds the rules of the Retro Rental Store. `main.py` handles input and CSV files. Keeping them apart means the rules can be tested without the menu.

In each **Weakness** note, "Say" is an honest way to explain it.

## Errors

| Class                  | Raised when                                  |
| ---------------------- | -------------------------------------------- |
| `ModelError`           | Base class for all the errors below          |
| `MemberNameError`      | A name is empty or not a string              |
| `InvalidEmailError`    | An email does not match the pattern          |
| `UnknownMemberError`   | Something other than a `Member` is passed in |
| `ItemUnavailableError` | An item is already on loan                   |
| `LoanLimitError`       | The loan or penalty limit is reached         |

- `ModelError.__init_subclass__(cls)` sets each subclass's module to `builtins`, giving shorter tracebacks.
- `MemberNameError.__init__(message)` supplies a default message.

**Weakness:** changing the module hides where an error was defined.
**Say:** "It was for cleaner output. I would remove it in a larger project."

## ID functions

| Function | Returns |
|---|---|
| `extract_date()` | Today's year, month and day as strings |
| `get_yr_id_element(date_item)` | The year without its first two digits |
| `generate_id()` | A prefix such as `R261231-` |

**Weakness:** month and day are not padded, so 11 January and 1 November both give `111`.
**Say:** "The running count still separates items. Two-digit dates would fix the prefix."

## `Status`

A `StrEnum` with `AVAILABLE` and `UNAVAILABLE`. It prevents spelling mistakes and writes to CSV as plain text.

## `LibraryItem` (abstract)

The shared base for books and DVDs. You cannot create one directly.

| Attribute | Meaning |
|---|---|
| `count` (class) | Items numbered so far |
| `count` (instance) | This item's number |
| `_title`, `title` | Title; `title` is read-only |
| `_id`, `id` | ID; `id` is read-only |
| `status` | Availability |
| `rent_date` | Date borrowed |
| `return_date` | Starts as `None` |
| `loan_period` (abstract) | Days allowed |
| `late_fee` (abstract) | Fee per late day |

| Method | What it does |
|---|---|
| `__init__(title)` | Validates the title, then sets the number, ID and status |
| `from_list(container)` | Class method: creates one item per title in a list |
| `_increase_count()` | Static method: raises the shared counter |
| `calculate_latefee(rent_date=, return_date=)` | Days late × `late_fee`, never below 0 |
| `change_title(new_title)` | Replaces the title |
| `change_id(new_id)` | Replaces the ID, used when reloading from CSV |
| `__str__`, `__len__`, `__contains__` | Readable text, title length, text within the title |

**Weaknesses**

- The counter resets when the program restarts. **Say:** "`main.py` restores it from `shelf.csv`."
- `change_id` and `change_title` are public and unchecked. **Say:** "Only the interface should call them; Python does not enforce that here."
- `return_date` is never updated. **Say:** "Return dates are stored in the transaction log. The attribute can be removed."

## `Book` and `Dvd`

Both inherit everything above. This is **polymorphism**: the same fee method uses different values.

| Class | `loan_period` | `late_fee` | `__repr__` |
|---|---|---|---|
| `Book` | 28 | 0.25 | `Book('title')` |
| `Dvd` | 5 | 1.00 | `Dvd('title')` |

## `Member`

| Attribute | Meaning |
|---|---|
| `_name`, `name` | Name; read-only through `name` |
| `_email`, `email` | Email; read-only through `email` |
| `rental_limit` | Maximum loans, 50 |
| `limit_used` | Items currently held |
| `_accumulated_penalty`, `accumulated_penalty` | Total late fees; read-only through the property |

| Method | What it does |
|---|---|
| `__init__(name, email)` | Validates the details and sets starting values |
| `_validate_name(name)` | Rejects empty or non-string names, strips spaces |
| `_validate_email(email)` | Strips spaces and checks for a Gmail address |
| `update_name(new_name)` | Validates, then changes the name |
| `update_email(new_email)` | Validates, then changes the email |
| `update_accumulated_penalty(fee)` | Sets a new total; accepts numbers only |
| `__str__`, `__repr__`, `__len__` | Readable text, developer text, name length |

**Weaknesses**

- A name of only spaces passes, then becomes empty. **Say:** "I should strip before checking."
- The unescaped `.` in the pattern accepts `a@gmailXcom`. **Say:** "It needs `\.` to mean a real dot."
- The penalty can be negative. **Say:** "A range check is needed."
- `limit_used` is public. **Say:** "It made CSV reloading simple, but a controlled method would be safer."

## `Loan`

| Member | What it does |
|---|---|
| `generate_receipt(member_object, item_object, rent_date)` | Checks types and returns the loan as a dictionary |
| `__repr__()` | Returns `Loan()` |

The method also stores `name`, `email`, `penalty`, `limit`, `item_name`, `item_id` and `rent_date` on the `Loan` object.

**Weakness:** those stored values are overwritten on every call and are not needed.
**Say:** "Local variables would be enough, since only the dictionary is used."

## `Library`

The librarian. It has no stored data of its own.

| Method | What it does |
|---|---|
| `add_item(title, type="book")` | Returns a new `Book` or `Dvd` |
| `register_member(name, email)` | Returns a new `Member` |
| `borrow(member, item, rent_date)` | Checks availability and limits, then marks the item as on loan |
| `return_item(member, item, return_date)` | Adds any late fee and frees the item |
| `search(keyword, container)` | Static method: prints matches by title or ID, ignoring case |
| `__repr__()` | Returns `Library()` |

**Weaknesses**

- `return_item` does not check who borrowed the item. **Say:** "`main.py` checks the transaction log first."
- `search` prints and returns nothing. **Say:** "Returning a list would be easier to test and reuse."
- `type` hides a Python built-in name. **Say:** "`item_type` would be clearer."
