# Retro Rental Store

A command-line program for running a small book and DVD rental store. It is a capstone project in object-oriented Python, and it saves its records in CSV files.

## Features

- Register members and change their name or email
- Add books and DVDs, and correct item titles
- Borrow and return items
- Charge late fees
- Search items by title or ID, ignoring letter case

## Requirements

- Python 3.12 or later
- No third-party packages to run the program
- `pytest` to run the tests

## Getting started

```bash
python main.py
```

Pick a number from the menu. The program does one operation, then exits.

On first use:

1. Choose **1** to register a member. If `members_db.csv` is missing, it is created and you enter the details again.
2. Choose **4** to add items. If `shelf.csv` is missing, it is created. Run the program again.
3. Choose **5** to borrow. If `transaction_log.csv` is missing, it is created. Run the program again.

### Input formats

| Prompt         | Example                       |
| -------------- | ----------------------------- |
| Name and email | `John Fox, jonfoxy@gmail.com` |
| Several titles | `Dune, Emma`                  |
| Date           | `2026,12,31`                  |

Only `@gmail.com` addresses are accepted. Item IDs are saved in `shelf.csv`.

## Rental rules

| Item | Loan period | Late fee per day |
|---|---|---|
| Book | 28 days | 0.25 |
| DVD | 5 days | 1.00 |

- A member can hold up to 50 items.
- A member with a penalty of 150 or more cannot borrow.
- An item already on loan cannot be borrowed again.

## How the code is organised

### `models.py`: the rules

| Part          | Role                                                                    |
| ------------- | ----------------------------------------------------------------------- |
| `LibraryItem` | Abstract base class with the title, ID, status and late fee calculation |
| `Book`, `Dvd` | Set their own loan period and late fee                                  |
| `Member`      | Validates the name and email, and tracks loans and penalty              |
| `Loan`        | Creates a receipt for a loan                                            |
| `Library`     | Adds items, registers members, borrows, returns items and searches      |
| `Status`      | Marks an item as available or unavailable                               |
| Custom errors | Report invalid details, unavailable items and loan limits               |

Item IDs combine the date and a running count, for example `R261231-0001`. The count continues across days, so each new item gets a new number.

### `main.py`: the interface

`main.py` shows the menu, checks user input, calls the classes in `models.py` and updates the CSV files. Each menu option has its own function.

| File                  | Stores                                  |
| --------------------- | --------------------------------------- |
| `members_db.csv`      | Members, total items held and penalties |
| `shelf.csv`           | Store Items, IDs and types              |
| `transaction_log.csv` | Loans and returns                       |

## Testing

```bash
pip install pytest
python -m pytest
```

- `test_models.py` tests the classes, ID format, validation and late fees.
- `test_main.py` tests the menu operations using temporary CSV files. **This file is entirely AI-written.**

## How it was built

The project was built iteratively, one part at a time: first an algorithm in plain English, then the code.

## Current limitations

- There is no option to pay off a penalty.
- Returns match the borrower by name, so members with the same name are not told apart.

## License

This project is available under the [MIT License](LICENSE).
