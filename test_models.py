import pytest
import models
import datetime as dt


def test_id_generator():
    year = str(dt.date.today().year)
    year_str = [*year]
    year_element = year_str[2:]
    string = ""
    for i in year_element:
        string += i

    assert (
        models.generate_id()
        == f"R{string}{dt.date.today().month}{dt.date.today().day}-"
    )


@pytest.fixture
def book_obj():
    return models.Book("The jungle: A little story")


@pytest.fixture
def dvd_obj():
    return models.Dvd("Django Unchained")


class TestBook:
    def test_attributes(self, book_obj):
        assert book_obj.title == "The jungle: A little story"
        assert (
            book_obj.id
            == f"R{str(dt.date.today().year)[2:]}{dt.date.today().month}{dt.date.today().day}-{book_obj.count:04}"
        )
        assert book_obj.rent_date == None
        assert book_obj.return_date == None
        assert book_obj.status == "available"

        book_obj.count = 15
        book_obj.change_title("apple pie")
        assert book_obj.title == "apple pie"
        assert book_obj.count == 15

        with pytest.raises(AttributeError):
            book_obj.id = "fu"
        with pytest.raises(AttributeError):
            book_obj.title = "New life"
        with pytest.raises(AttributeError):
            book_obj.loan_period = 5
        with pytest.raises(AttributeError):
            book_obj.late_fee = 10


class TestDvd:
    def test_attributes(self, dvd_obj):
        assert dvd_obj.title == "Django Unchained"
        assert (
            dvd_obj.id
            == f"R{str(dt.date.today().year)[2:]}{dt.date.today().month}{dt.date.today().day}-{dvd_obj.count:04}"
        )
        assert dvd_obj.rent_date == None
        assert dvd_obj.return_date == None
        assert dvd_obj.status == "available"

        dvd_obj.count = 15
        dvd_obj.change_title("apple pie")
        assert dvd_obj.title == "apple pie"
        assert dvd_obj.count == 15

        with pytest.raises(AttributeError):
            dvd_obj.id = "fu"
        with pytest.raises(AttributeError):
            dvd_obj.title = "New life"
        with pytest.raises(AttributeError):
            dvd_obj.loan_period = 5
        with pytest.raises(AttributeError):
            dvd_obj.late_fee = 10


@pytest.fixture
def member_object():
    return models.Member("Prince Terry", "princyprince@gmail.com")


class TestMember:
    """
    name, email, accumulated_penalty read-only attribute raises error
    empty name, and data type other than str raises custom error
    invalid email match raises custom error
    attribute change when update_name, update_email is called=
    """

    def test_attributes(self, member_object):
        assert member_object.name == "Prince Terry"
        assert member_object.email == "princyprince@gmail.com"
        assert member_object.accumulated_penalty == 0

    def test_readonly_attr(self, member_object):
        with pytest.raises(AttributeError):
            member_object.name = "Jack the popper"
        with pytest.raises(AttributeError):
            member_object.email = "johndoe@gmail.com"
        with pytest.raises(AttributeError):
            member_object.accumulated_penalty = 50

    def test_validation(self, member_object):
        with pytest.raises(models.MemberNameError):
            member_object.update_name("")
        with pytest.raises(models.InvalidEmailError):
            member_object.update_email("jackiechan@hollywood@gmail.com")
        with pytest.raises(models.MemberNameError):
            member_object.update_name(True)


borrow_date = dt.date(2026, 12, 18)
return_date1 = dt.date(2027, 9, 18)
return_date2 = dt.date(2026, 12, 24)
return_date3 = dt.date(2026, 12, 20)

"""
dvd late fee: 1, expected return date: 23 december 2026
book late fee: 0.25, expected return date: 15 january 2027

"""


@pytest.mark.parametrize(
    "borrow_date, return_date, late_fee",
    [
        (borrow_date, return_date1, 61.5),
        (borrow_date, return_date2, 0),
        (borrow_date, return_date3, 0),
    ],
)
def test_book_late_fee(borrow_date, return_date, late_fee, book_obj):
    assert (
        book_obj.calculate_latefee(rent_date=borrow_date, return_date=return_date)
        == late_fee
    )
    with pytest.raises(TypeError):
        book_obj.calculate_latefee("today", "next_year")
    with pytest.raises(TypeError, match=f"{"today"} is not of type 'date'"):
        book_obj.calculate_latefee(rent_date="today", return_date="next_year")


@pytest.mark.parametrize(
    "borrow_date, return_date, late_fee",
    [
        (borrow_date, return_date1, 269),
        (borrow_date, return_date2, 1),
        (borrow_date, return_date3, 0),
    ],
)
def test_dvd_late_fee(borrow_date, return_date, late_fee, dvd_obj):
    assert (
        dvd_obj.calculate_latefee(rent_date=borrow_date, return_date=return_date)
        == late_fee
    )
    with pytest.raises(TypeError):
        dvd_obj.calculate_latefee("today", "next_year")
    with pytest.raises(TypeError, match=f"{"today"} is not of type 'date'"):
        dvd_obj.calculate_latefee(rent_date="today", return_date="next_year")


@pytest.fixture
def libray_constructor():
    return models.Library()


class TestLibrary:
    def test_borrow(self, libray_constructor, member_object, book_obj, dvd_obj):
        libray_constructor.borrow(
            member=member_object, item=book_obj, rent_date=borrow_date
        )
        libray_constructor.borrow(
            member=member_object, item=dvd_obj, rent_date=borrow_date
        )

        assert book_obj.rent_date == borrow_date
        assert book_obj.return_date == None
        assert dvd_obj.rent_date == borrow_date
        assert dvd_obj.return_date == None
        assert member_object.limit_used == 2

    def test_error_raised_by_borrow_operation(
        self, libray_constructor, member_object, book_obj, dvd_obj
    ):
        with pytest.raises(models.UnknownMemberError):
            libray_constructor.borrow(
                member="anthony da prince", item=book_obj, rent_date=borrow_date
            )
        with pytest.raises(models.ItemUnavailableError):
            libray_constructor.borrow(
                member=member_object, item=dvd_obj, rent_date=borrow_date
            )
            libray_constructor.borrow(
                member=member_object, item=dvd_obj, rent_date=borrow_date
            )
        with pytest.raises(models.LoanLimitError):
            member_object.limit_used = 50
            libray_constructor.borrow(
                member=member_object, item=book_obj, rent_date=borrow_date
            )
        with pytest.raises(models.LoanLimitError):
            member_object.update_accumulated_penalty(151)
            libray_constructor.borrow(
                member=member_object, item=book_obj, rent_date=borrow_date
            )
        with pytest.raises(models.LoanLimitError):
            member_object.update_accumulated_penalty = 150
            libray_constructor.borrow(
                member=member_object, item=book_obj, rent_date=borrow_date
            )

    def test_return(self, libray_constructor, member_object, dvd_obj, book_obj):
        """
        changes status to available, returns none if the status is already available
        raises error for invalid member_object, dvd and book item
        calculates the late fee
        """
        libray_constructor.borrow(
            member=member_object, item=dvd_obj, rent_date=borrow_date
        )
        return_operation = libray_constructor.return_item(
            member=member_object, item=dvd_obj, return_date=return_date1
        )

        assert return_operation == None
        assert dvd_obj.status == "available"
        assert member_object.limit_used == 0
        assert member_object.accumulated_penalty == 269

    def test_error_raised_by_return_operation(
        self, libray_constructor, member_object, book_obj, dvd_obj
    ):
        with pytest.raises(models.UnknownMemberError):
            libray_constructor.return_item(
                member="anthony da prince", item=book_obj, return_date=return_date1
            )
        with pytest.raises(TypeError):
            libray_constructor.return_item(
                member=member_object, item="valley of death", return_date=return_date1
            )
