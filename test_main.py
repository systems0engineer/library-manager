# this test is 100% AI written

import csv
from pathlib import Path

import pytest

import main

MEMBER_HEAD = "name,email,limit,penalty\n"
LOG_HEAD = "name,email,item_title,item_id,STATUS,rent_date,return_date\n"
SHELF_HEAD = "title,id,count,type\n"


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    """Run every test on throwaway CSV files, never your real ones."""
    monkeypatch.chdir(tmp_path)
    Path(main.MEMBERS_DB).write_text(MEMBER_HEAD + "Ann Lee,ann@gmail.com,0/50,0\n")
    Path(main.SHELF).write_text(SHELF_HEAD + "Dune,B1,1,book\nHeat,D1,2,dvd\n")
    Path(main.TRANSACTION_HISTORY).write_text(LOG_HEAD)


def run(monkeypatch, func, *answers):
    replies = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(replies))
    func()


def rows(path):
    with open(path, newline="") as file:
        return list(csv.DictReader(file))


def borrow(monkeypatch, item_id="D1", date="2026,1,1"):
    run(monkeypatch, main.borrow_item, "ann@gmail.com", item_id, date)


def give_back(monkeypatch, item_id="D1", date="2026,1,8"):
    run(monkeypatch, main.return_item, "ann@gmail.com", item_id, date)


def test_menu_skips_invalid_options(monkeypatch):
    replies = iter(["x", "9", "8"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(replies))
    assert main.menu_interface() == 8


def test_register_member(monkeypatch):
    run(monkeypatch, main.register_member, "Bo Ray, bo@gmail.com")
    assert rows(main.MEMBERS_DB)[-1]["email"] == "bo@gmail.com"


def test_register_rejects_duplicate_email(monkeypatch):
    run(monkeypatch, main.register_member, "Ann, ann@gmail.com", "Bo, bo@gmail.com")
    assert [r["email"] for r in rows(main.MEMBERS_DB)] == [
        "ann@gmail.com",
        "bo@gmail.com",
    ]


def test_change_name_and_email(monkeypatch):
    run(monkeypatch, main.change_member_name, "ann@gmail.com", "Ann Ray")
    run(monkeypatch, main.change_member_email, "ann@gmail.com", "ray@gmail.com")
    member = rows(main.MEMBERS_DB)[0]
    assert (member["name"], member["email"]) == ("Ann Ray", "ray@gmail.com")


def test_add_item(monkeypatch):
    run(monkeypatch, main.add_item, "book", "emma, ulysses")
    assert [r["title"] for r in rows(main.SHELF)][-2:] == ["Emma", "Ulysses"]


def test_add_item_without_shelf_file(monkeypatch):
    Path(main.SHELF).unlink()
    with pytest.raises(SystemExit, match="Rerun the program"):
        run(monkeypatch, main.add_item)
    assert Path(main.SHELF).read_text().strip() == SHELF_HEAD.strip()


def test_add_item_without_headers(monkeypatch):
    Path(main.SHELF).write_text("")
    with pytest.raises(SystemExit, match="No headers found"):
        run(monkeypatch, main.add_item, "book", "emma")


def test_change_title(monkeypatch):
    run(monkeypatch, main.change_item_title, "B1", "Emma")
    assert rows(main.SHELF)[0]["title"] == "Emma"


def test_borrow(monkeypatch):
    borrow(monkeypatch)
    loan = rows(main.TRANSACTION_HISTORY)[0]
    assert (loan["item_id"], loan["STATUS"]) == ("D1", "unavailable")
    assert rows(main.MEMBERS_DB)[0]["limit"] == "1/50"


def test_cannot_borrow_twice(monkeypatch):
    borrow(monkeypatch)
    with pytest.raises(SystemExit, match="rented by another"):
        borrow(monkeypatch)
    assert len(rows(main.TRANSACTION_HISTORY)) == 1


def test_late_return_and_reborrow(monkeypatch):
    borrow(monkeypatch)
    give_back(monkeypatch)
    member = rows(main.MEMBERS_DB)[0]
    assert (member["limit"], float(member["penalty"])) == ("0/50", 2.0)
    borrow(monkeypatch, date="2026,1,9")
    assert len(rows(main.TRANSACTION_HISTORY)) == 1


def test_return_item_never_borrowed(monkeypatch):
    borrow(monkeypatch)
    with pytest.raises(SystemExit, match="wasn't borrowed"):
        give_back(monkeypatch, item_id="B1")


@pytest.mark.parametrize("keyword", ["dune", "DUNE", "b1"])
def test_search_ignores_case(monkeypatch, capsys, keyword):
    run(monkeypatch, main.search, keyword)
    assert "Dune" in capsys.readouterr().out
