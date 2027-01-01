import re
import datetime as dt
from abc import ABC, abstractmethod
from enum import StrEnum

"""Custom Errors"""


class ModelError(Exception):
    __module__ = "builtins"

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        cls.__module__ = "builtins"


class MemberNameError(ModelError):
    """raised when an empty string or a none str data type is passed as member name"""

    def __init__(self, message="attribute: 'name': str cannot be empty"):
        super().__init__(message)


class InvalidEmailError(ModelError):
    """raised when user email does not match the defined pattern"""


class UnknownMemberError(ModelError):
    """raised when user input is of type Member"""


class ItemUnavailableError(ModelError):
    """raised when trying to borrow a library item which is not available"""


class LoanLimitError(ModelError):
    """raised when the lending limit or accumulated penalty of a customer is exceeded"""


"""ID generator module"""


def generate_id() -> str:
    id_elements = extract_date()
    year_id_element = get_yr_id_element(id_elements)
    month_id_element = id_elements["month"]
    day_id_element = id_elements["day"]

    output = f"R{year_id_element}{month_id_element}{day_id_element}-"
    return output


def extract_date() -> dict:
    today = dt.date.today()
    year = str(today.year)
    month = str(today.month)
    day = str(today.day)

    return {"year": year, "month": month, "day": day}


def get_yr_id_element(date_item: dict) -> str:
    year = date_item["year"]
    unpacked_year = [*year]
    x = 0
    while x < 2:
        unpacked_year.pop(0)
        x += 1
    year_id_element = ""

    for item in unpacked_year:
        year_id_element += item
    return year_id_element


"""Library item status module"""


class Status(StrEnum):
    UNAVAILABLE = "unavailable"
    AVAILABLE = "available"


"""Library item interface"""


class LibraryItem(ABC):
    count = 0

    @classmethod
    def from_list(cls, container):
        if not isinstance(container, list):
            raise TypeError("arg1 is not a list data type")
        new_items = []
        for title in container:
            new_item = cls(title)
            new_items.append(new_item)
        return new_items

    @staticmethod
    def _increase_count():
        LibraryItem.count = LibraryItem.count + 1
        return LibraryItem.count

    def __init__(self, title):
        if not title or not isinstance(title, str):
            raise TypeError(f"empty input or {title} is not of type 'str'")
        self._title = title
        self.count = self._increase_count()
        self._id = f"{generate_id()}{self.count:04}"

        self.status = Status.AVAILABLE
        self.rent_date = None
        self.return_date = None

    def calculate_latefee(self, *, rent_date, return_date):
        """
        :days_late: number of extra days over the loan period of an item
        :returns float: days_late * late_fee
        """
        if not isinstance(rent_date, dt.date):
            raise TypeError(f"{rent_date} is not of type 'date'")
        if not isinstance(return_date, dt.date):
            raise TypeError(f"{return_date} is not of type 'date'")
        loan_period = dt.timedelta(days=self.loan_period)
        expected_return_date = rent_date + loan_period
        return_date = return_date
        days_late = (return_date - expected_return_date).days
        if days_late < 0:
            return 0
        return self.late_fee * days_late

    def change_title(self, new_title):
        """Optimal use case is letting only library call the function
        :params new_title: replacement for the wrong title
        :rtype: None
        """
        self._title = new_title

    def change_id(self, new_id):
        self._id = new_id

    @property
    def id(self):
        return self._id

    @property
    def title(self):
        """This is a read-only tile property of a book or dvd item"""
        return self._title

    @property
    @abstractmethod
    def loan_period(self):
        """read-only property
        The time range to use a rented item. A day longer than this triggers the late_fee penalty
        """

    @property
    @abstractmethod
    def late_fee(self):
        """:rtype: float"""

    def __str__(self):
        return f"Title: {self.title}, ID: {self.id}"

    def __len__(self):
        return len(self.title)

    def __contains__(self, item):
        return item in self.title


"""libraryitem subclasses"""


class Book(LibraryItem):
    @property
    def loan_period(self):
        return 28

    @property
    def late_fee(self):
        return 0.25

    def __repr__(self):
        return f"Book('{self.title}')"


class Dvd(LibraryItem):
    @property
    def loan_period(self):
        return 5

    @property
    def late_fee(self):
        return 1.00

    def __repr__(self):
        return f"Dvd('{self.title}')"


"""real world customer model: Member"""


class Member:
    def __init__(self, name, email):
        self._name: str = self._validate_name(name)
        self._email: str = self._validate_email(email)
        self.rental_limit: int = 50
        self.limit_used: int = 0
        self._accumulated_penalty: int = 0

    @property
    def accumulated_penalty(self):
        return self._accumulated_penalty

    @property
    def name(self):
        return self._name

    @property
    def email(self):
        return self._email

    @staticmethod
    def _validate_name(name) -> str:
        if not name or not isinstance(name, str):
            raise MemberNameError()
        return name.strip()

    @staticmethod
    def _validate_email(email) -> str:
        email = email.strip()

        pattern = r"^[^@]+@gmail.com$"
        match = re.search(pattern, email)
        if not match:
            raise InvalidEmailError(
                f"{email} does not match format: something@gmail.com"
            )
        return email

    def update_name(self, new_name):
        name = self._validate_name(new_name)
        self._name = name

    def update_email(self, new_email):
        email = self._validate_email(new_email)
        self._email = email

    def update_accumulated_penalty(self, fee):
        if not isinstance(fee, int) and not isinstance(fee, float):
            raise TypeError(f"{fee} is not an integer or float")
        self._accumulated_penalty = fee

    def __str__(self):
        return f"name: {self.name}, email: {self.email}"

    def __repr__(self):
        return f"Member('{self.name}', '{self.email}')"

    def __len__(self):
        return len(self.name)


"""model for checkout receipt: Loan"""


class Loan:
    def generate_receipt(self, member_object, item_object, rent_date):
        if not isinstance(member_object, Member):
            raise UnknownMemberError(f"'{member_object}' is not an instance of Member")
        if not isinstance(item_object, LibraryItem):
            raise TypeError(f"{item_object} is not an instance of LibraryItem")
        if not isinstance(rent_date, dt.date):
            raise TypeError(f"arg3 '{rent_date}' is not date object")
        self.name = member_object.name
        self.email = member_object.email
        self.penalty = member_object.accumulated_penalty
        self.limit = f"{member_object.limit_used}/{member_object.rental_limit}"
        self.item_name = item_object.title
        self.item_id = item_object.id
        self.rent_date = rent_date
        recipt = {
            "name": self.name,
            "email": self.email,
            "item_title": self.item_name,
            "item_id": self.item_id,
            "STATUS": item_object.status,
            "penalty": self.penalty,
            "limit": self.limit,
            "rent_date": self.rent_date,
            "return_date": None,
        }
        return recipt

    def __repr__(self):
        return "Loan()"


"""model for a librarian functions: Library"""
"""
functions: add_item, borrow, return_item, register_member, search, pay_penalty
"""


class Library:
    def add_item(self, title, type="book"):
        if type.strip().lower() == "dvd":
            new_item = Dvd(title)
        elif type.strip().lower() == "book":
            new_item = Book(title)
        else:
            raise ValueError(f"Invalid LibaryItem type: {type}")
        return new_item

    def register_member(self, name, email):
        return Member(name, email)

    def borrow(self, member, item, rent_date):
        if not isinstance(member, Member):
            raise UnknownMemberError(
                f"Unknown member '{member}': pass in a member object"
            )
        elif not isinstance(item, LibraryItem):
            raise TypeError(f"{item} is not an instance of LibraryItem")
        elif not isinstance(rent_date, dt.date):
            raise TypeError(f"{rent_date} is not of type 'date'")

        if item.status == Status.UNAVAILABLE:
            raise ItemUnavailableError(
                f"'{item.title}' id:{item.id} is rented by another"
            )
        elif member.accumulated_penalty >= 150:
            raise LoanLimitError(f"{member.name} owes {member.accumulated_penalty}")
        elif member.limit_used >= member.rental_limit:
            raise LoanLimitError(
                f"'{member.name}' has reached the rent cap({member.rental_limit})"
            )
        member.limit_used += 1
        item.rent_date = rent_date
        item.status = Status.UNAVAILABLE

    def return_item(self, member, item, return_date):
        if not isinstance(item, LibraryItem):
            raise TypeError(f"{item} is not a LibraryItem object")
        elif not isinstance(member, Member):
            raise UnknownMemberError(
                f"Unknown member '{member}': pass in a member object"
            )
        elif not isinstance(return_date, dt.date):
            raise TypeError(f"{return_date} is not of type 'date'")

        if item.status is Status.AVAILABLE:
            print(f"'{item.title}' id:{item.id} was not borrowed")
            return

        late_fee = item.calculate_latefee(
            rent_date=item.rent_date, return_date=return_date
        )
        member.update_accumulated_penalty(late_fee + member.accumulated_penalty)
        member.limit_used -= 1
        item.status = Status.AVAILABLE

    @staticmethod
    def search(keyword, container):
        """takes a keyword and return all match found in the container"""
        match = []
        if not type(container) == list:
            raise ValueError()
        if isinstance(keyword, str):
            for item in container:
                if (
                    keyword.strip().casefold() in item.title.casefold()
                    or keyword.strip().casefold() in item.id.casefold()
                ):
                    match.append(item)
        else:
            raise ValueError(f"{keyword} is not of type 'str'")
        if len(match) == 0:
            print("No match found")
            return
        for index, item in enumerate(sorted(match, key=lambda item: item.id), start=1):
            print(f"{index}.{item.title}. ID: {item.id}")

    def __repr__(self):
        return "Library()"
