import models
import csv, sys
import datetime as dt

"""designing the ui"""
"""
files: 
members_db.csv: field_names = ["name", "email", "limit", "penalty"]

"""
MEMBERS_DB = "members_db.csv"
SHELF = "shelf.csv"
TRANSACTION_HISTORY = "transaction_log.csv"
librarian = models.Library()
loan = models.Loan()


def main():
    user_interaction = menu_interface()
    if user_interaction == 1:
        register_member()
    elif user_interaction == 2:
        change_member_name()
    elif user_interaction == 3:
        change_member_email()
    elif user_interaction == 4:
        add_item()
    elif user_interaction == 5:
        borrow_item()
    elif user_interaction == 6:
        return_item()
    elif user_interaction == 7:
        change_item_title()
    elif user_interaction == 8:
        search()


def menu_interface():
    print("---------- Operation Menu  ----------")
    print("1. Register new member")
    print("2. Change member name")
    print("3. Change member email")
    print("4. Add new book or dvd item")
    print("5. Borrow a book or dvd item")
    print("6. Return a book or dvd item")
    print("7. Change the title of a book or dvd item")
    print("8. Search")
    print("---------- --- ---  ----------")
    while True:
        try:
            user_input = int(input("Option: "))
            if user_input < 1 or user_input > 8:
                continue
        except ValueError:
            print("select a number to perform the related operation")
            continue
        return user_input


def register_member():
    while True:
        try:
            user_input = input("name, email: ").strip()
            user_name, user_email = user_input.split(",")
            user_email = user_email.strip()

            member = librarian.register_member(name=user_name, email=user_email)
            field_names = ["name", "email", "limit", "penalty"]

            with open(MEMBERS_DB, newline="") as file:
                stored_emails = []
                for row in csv.DictReader(file):
                    stored_emails.append(row["email"])

            with open(MEMBERS_DB, "a") as file:
                writer = csv.DictWriter(file, fieldnames=field_names)
                if member.email not in stored_emails:
                    writer.writerow(
                        {
                            "name": member.name,
                            "email": member.email,
                            "limit": f"{member.limit_used}/{member.rental_limit}",
                            "penalty": member.accumulated_penalty,
                        }
                    )
                    print("operation complete with no errors")
                    break
                else:
                    print(f"'{user_email}' is owned by another person. Try a new email")
                    continue
        except FileNotFoundError:
            with open(MEMBERS_DB, "a") as file:
                writer = csv.DictWriter(file, fieldnames=field_names)
                writer.writeheader()
                print("'members_db.csv' was created now. RETRY the input")
                continue
        except ValueError:
            print(
                "sepearate name and email input with a comma(,). Seperate full name with a space"
            )
            continue
        except models.InvalidEmailError:
            print(f"'{user_email}' does not match format: 'someone@gmail.com'")
            continue
        except models.MemberNameError:
            print(f"a name must be a non empty string of letters")
            continue
        break


""" the code for the change_member_name function needs an upgrade"""


def change_member_name():
    while True:
        try:
            user_email = input("email: ").strip()

            """scanning the csv file for email match"""
            with open(MEMBERS_DB, newline="") as file:
                reader = csv.DictReader(file)
                field_names = reader.fieldnames
                content_list = list(reader)
                email_db_check_result = None

                for dict_item in content_list:
                    if dict_item["email"] == user_email:
                        email_db_check_result = True

                if email_db_check_result is None:
                    print(f"-- email: '{user_email}' not found! --")
                    continue

                if email_db_check_result is True:
                    while True:
                        try:
                            new_name = input("new name: ").strip()
                            if not new_name or new_name.isnumeric():
                                raise models.MemberNameError()
                            for dict_item in content_list:
                                if dict_item["email"] == user_email:
                                    dict_item["name"] = new_name

                            """writing the name change to the csv file"""
                            with open(MEMBERS_DB, "w") as file:
                                writer = csv.DictWriter(file, fieldnames=field_names)
                                writer.writeheader()
                                writer.writerows(content_list)
                                print("operation completed with no errors")

                        except models.MemberNameError:
                            print(
                                "input for 'new name' must be a non empty string of letters"
                            )
                            continue
                        break

        except models.InvalidEmailError:
            print(f"'{user_email}' does not match format: 'someone@gmail.com'")
            continue
        except FileNotFoundError:
            print(
                "'members_db.csv' does not exist. create the file to perform a name change operation"
            )
        break


def change_member_email():
    while True:
        try:
            old_email = input("enter old email: ")
            """scanning the csv file for email match"""
            with open(MEMBERS_DB, newline="") as file:
                reader = csv.DictReader(file)
                field_names = reader.fieldnames
                content_list = list(reader)

                old_email_db_check_result = None
                for dict_item in content_list:
                    if dict_item["email"] == old_email:
                        old_email_db_check_result = dict_item

                if old_email_db_check_result is None:
                    print(f"-- email: '{old_email}' not found --")
                    continue
                while True:
                    try:
                        new_email = input("enter new email: ")
                        if new_email == old_email:
                            retry = (
                                input(
                                    "The new email provided is already registered. Do you want to change the email with a new one? (yes/no): "
                                )
                                .lower()
                                .strip()
                            )
                            if retry == "yes" or retry == "y":
                                continue

                        member = models.Member(
                            name=old_email_db_check_result["name"],
                            email=old_email_db_check_result["email"],
                        )
                        member.update_email(new_email=new_email)
                        old_email_db_check_result["email"] = member.email
                    except models.InvalidEmailError:
                        print(f"'{new_email}' is not of format something@gmail.com")
                        continue
                    break
            """updating the email in the csv file"""
            with open(MEMBERS_DB, "w") as file:
                writer = csv.DictWriter(file, fieldnames=field_names)
                writer.writeheader()
                writer.writerows(content_list)
                print("operation completed with no errors")

        except FileNotFoundError:
            print(
                "'member_db.csv' does not exist. create the file to perform a name change operation"
            )
        break


def add_item():
    """creates a new object and adds the title, id, count and type attribute to a csv file
    process: read csv file, ask for item type, ask for titles, write to the csv file.
    """

    # process 1: reading the csv file
    while True:
        try:
            with open(SHELF, newline="") as file:
                reader = csv.DictReader(file)
                field_names = reader.fieldnames
                file_content = list(reader)
                total_rows = len(file_content)

                if total_rows == 0:
                    models.LibraryItem.count = 0
                    break

                last_row_index = total_rows - 1
                last_row_content = file_content[last_row_index]
                last_count = last_row_content["count"]

                if not last_count:
                    raise ValueError()
                last_count = int(last_count)
                models.LibraryItem.count = last_count

        except FileNotFoundError:
            with open(SHELF, "w") as file:
                writer = csv.DictWriter(
                    file, fieldnames=["title", "id", "count", "type"]
                )
                writer.writeheader()
                sys.exit(f"new file: {SHELF} created. Rerun the program")
        except ValueError as e:
            print(e)
            print(
                f"The 'count' column for the last row is missing. organize {SHELF} and rerun the program"
            )
            break
        break

    # process 2: asking for item type:
    while True:
        try:
            item_type = input("Are you adding a BOOK or DVD item: ").lower().strip()
            if not item_type == "dvd" and not item_type == "book":
                raise TypeError()

        except TypeError:
            print(f"invalid type '{item_type}'. Only BOOK and DVD items are valid)")
            continue
        break
    # process 3: asking for item title:
    while True:
        try:
            print(
                "seprate multiple titles with a comma. Anything after a comma is a new title!"
            )
            titles = input("Title(s): ")

            if "," in titles:
                seperated_titles_list = titles.split(",")
                titles_list = [item.strip().title() for item in seperated_titles_list]
            else:
                titles_list = [titles.strip().title()]

            for title in titles_list:
                if not title:
                    titles_list.remove(title)

            if item_type == "dvd":
                new_items_list = models.Dvd.from_list(titles_list)
            else:
                new_items_list = models.Book.from_list(titles_list)

        except ValueError as e:
            # occurs at invalid split operation
            print(f"Multiple titles must be seperated with a comma (,)")
            continue
        break

    # process 4: updating the csv
    try:
        with open(SHELF, "w") as file:
            writer = csv.DictWriter(file, fieldnames=field_names)
            if not field_names:
                sys.exit(f"No headers found for '{SHELF}'")
            writer.writeheader()
            writer.writerows(file_content)
            for item_object in new_items_list:
                writer.writerow(
                    {
                        "title": item_object.title,
                        "id": item_object.id,
                        "count": item_object.count,
                        "type": item_type,
                    }
                )
            print("Operation completed with no errors")
    except FileNotFoundError:
        sys.exit(f"'{SHELF}' is not in the running folder")


def borrow_item():
    # get the member unique email
    try:
        with open(MEMBERS_DB, newline="") as file:
            reader = csv.DictReader(file)
            members_file_headers = reader.fieldnames
            members_file_content = list(reader)
            if len(members_file_content) == 0:
                sys.exit(f"{MEMBERS_DB} is empty")
    except FileNotFoundError:
        sys.exit(f"{MEMBERS_DB} is not in the running folder")

    while True:
        member_email = input("Member Email: ").strip()
        if not member_email:
            print("Member email field cannot be empty.")
            continue

        email_match = None
        for row in members_file_content:
            if row["email"] == member_email:
                email_match = row
        if email_match is None:
            retry = (
                input("No match found. Retry with a new email? (y / n): ")
                .strip()
                .lower()
            )
            if retry == "y" or retry == "yes":
                continue
            else:
                sys.exit("Program is Terminated")

        try:
            email = email_match["email"]
            name = email_match["name"]
            member = models.Member(name=name, email=email)
            limit = email_match["limit"]
            limit_used, _ = limit.split("/")
            member.limit_used = int(limit_used)
            accumulated_penalty = email_match["penalty"]
            member.update_accumulated_penalty(float(accumulated_penalty))

        except (models.MemberNameError, models.InvalidEmailError, ValueError) as e:
            print(e)
            sys.exit(f"{MEMBERS_DB} is corrupt")
        except KeyError as e:
            sys.exit(e)
        break

    # get an item unique id
    try:
        with open(SHELF, newline="") as file:
            reader = csv.DictReader(file)
            shelf_file_content = list(reader)
            if len(shelf_file_content) == 0:
                sys.exit(f"{SHELF} is empty")
    except FileNotFoundError:
        sys.exit(f"{SHELF} is not in the running folder")

    while True:
        item_id = input("LibraryItem ID: ")

        if not item_id:
            print(f"'item_id' field cannot be empty")
            continue

        id_match = None
        for row in shelf_file_content:
            if row["id"] == item_id:
                id_match = row
        if id_match is None:
            retry = (
                input("No match found. Retry with a valid ID? (y / n): ")
                .strip()
                .lower()
            )
            if retry == "y" or retry == "yes":
                continue
            else:
                sys.exit("Program is Terminated")

        item_type = id_match["type"].lower().strip()
        item_title = id_match["title"]

        if not item_type == "book" and not item_type == "dvd":
            sys.exit(f"{SHELF} column: 'type' is corrupt")
        if not item_title:
            sys.exit(f"{SHELF} column: 'title' is corrupt")

        if item_type == "dvd":
            item = models.Dvd(item_title)
            item.change_id(item_id)
        else:
            item = models.Book(item_title)
            item.change_id(item_id)
        break

    # get the date for borrow operation
    while True:
        try:
            date = input("yyyy,mm,dd: ")
            year, month, day = date.split(",")
            year, month, day = int(year), int(month), int(day)
            borrow_date = dt.date(year=year, month=month, day=day)
        except ValueError as e:
            print(e)
            print("invalid date input. Retry")
            continue
        break

    # read transaction log
    while True:
        try:
            with open(TRANSACTION_HISTORY, newline="") as file:
                reader = csv.DictReader(file)
                transaction_file_content_headers = reader.fieldnames
                transaction_file_content = list(reader)
            for row in transaction_file_content:
                if row["item_id"] == item.id and row["STATUS"] == "unavailable":
                    sys.exit(f"{item.title} is rented by another")

        except FileNotFoundError:
            print(f"{TRANSACTION_HISTORY} does not exist in the current directory")
            with open(TRANSACTION_HISTORY, "w") as file:
                fields = [
                    "name",
                    "email",
                    "item_title",
                    "item_id",
                    "STATUS",
                    "rent_date",
                    "return_date",
                ]
                writer = csv.DictWriter(file, fieldnames=fields)
                writer.writeheader()
                print(
                    f"new file: {TRANSACTION_HISTORY} created in current directory. rerun program"
                )
                sys.exit()
        break

    # call the borrow operation
    try:
        librarian.borrow(member=member, item=item, rent_date=borrow_date)
        receipt = loan.generate_receipt(
            member_object=member, item_object=item, rent_date=borrow_date
        )
        del receipt["penalty"]
        del receipt["limit"]
        for row in transaction_file_content:
            if row["item_id"] == item_id and row["STATUS"] == "available":
                row["name"] = receipt["name"]
                row["email"] = receipt["email"]
                row["item_id"] = receipt["item_id"]
                row["item_title"] = receipt["item_title"]
                row["STATUS"] = receipt["STATUS"]
                row["rent_date"] = receipt["rent_date"]
                row["return_date"] = receipt["return_date"]
                break
        else:
            transaction_file_content.append(receipt)

    except models.LoanLimitError as e:
        sys.exit(e)
    except models.ItemUnavailableError as e:
        sys.exit(e)

    while True:
        try:
            # updating the log
            with open(TRANSACTION_HISTORY, "w") as file:
                writer = csv.DictWriter(
                    file, fieldnames=transaction_file_content_headers
                )
                writer.writeheader()
                writer.writerows(transaction_file_content)
                for row in members_file_content:
                    if row["email"] == member.email:
                        row["limit"] = f"{member.limit_used}/{member.rental_limit}"
                with open(MEMBERS_DB, "w") as file:
                    writer = csv.DictWriter(file, fieldnames=members_file_headers)
                    writer.writeheader()
                    writer.writerows(members_file_content)
                print("Operation completed with no errors")

        except TypeError:
            print(f"{TRANSACTION_HISTORY} is corrupt. There a no headers in the file")
            sys.exit()
        break


def return_item():
    # get the member unique email
    try:
        with open(MEMBERS_DB, newline="") as file:
            reader = csv.DictReader(file)
            members_file_headers = reader.fieldnames
            members_file_content = list(reader)
            if len(members_file_content) == 0:
                sys.exit(f"{MEMBERS_DB} is empty")
    except FileNotFoundError:
        sys.exit(f"{MEMBERS_DB} is not in the running folder")

    while True:
        member_email = input("Member Email: ").strip()
        if not member_email:
            print("Member email field cannot be empty.")
            continue

        email_match = None
        for row in members_file_content:
            if row["email"] == member_email:
                email_match = row
        if email_match is None:
            retry = (
                input("No match found. Retry with a new email? (y / n): ")
                .strip()
                .lower()
            )
            if retry == "y" or retry == "yes":
                continue
            else:
                sys.exit("Program is Terminated")

        try:
            email = email_match["email"]
            name = email_match["name"]
            member = models.Member(name=name, email=email)
            limit = email_match["limit"]
            limit_used, _ = limit.split("/")
            member.limit_used = int(limit_used)
            member.update_accumulated_penalty(float(email_match["penalty"]))

        except (models.MemberNameError, models.InvalidEmailError) as e:
            print(e)
            print(f"{MEMBERS_DB} is corrupt")
        except KeyError as e:
            print(e)
        break

    # get an item unique id
    try:
        with open(SHELF, newline="") as file:
            reader = csv.DictReader(file)
            shelf_file_content = list(reader)
            if len(shelf_file_content) == 0:
                sys.exit(f"{SHELF} is empty")
    except FileNotFoundError:
        sys.exit(f"{SHELF} is not in the running folder")

    while True:
        item_id = input("LibraryItem ID: ")

        if not item_id:
            print(f"'item_id' field cannot be empty")
            continue

        id_match = None
        for row in shelf_file_content:
            if row["id"] == item_id:
                id_match = row
        if id_match is None:
            retry = (
                input("No match found. Retry with a valid ID? (y / n): ")
                .strip()
                .lower()
            )
            if retry == "y" or retry == "yes":
                continue
            else:
                sys.exit("Program is Terminated")

        item_type = id_match["type"].lower().strip()
        item_title = id_match["title"]

        if not item_type == "book" and not item_type == "dvd":
            sys.exit(f"{SHELF} column: 'type' is corrupt")
        if not item_title:
            sys.exit(f"{SHELF} column: 'title' is corrupt")

        if item_type == "dvd":
            item = models.Dvd(item_title)
            item.change_id(item_id)
        else:
            item = models.Book(item_title)
            item.change_id(item_id)
        break

    # get the date for return operation
    while True:
        try:
            date = input("yyyy,mm,dd: ")
            year, month, day = date.split(",")
            year, month, day = int(year), int(month), int(day)
            return_date = dt.date(year=year, month=month, day=day)
        except ValueError as e:
            print(e)
            print("invalid date input. Retry")
            continue
        break

    # read previous transaction history
    try:
        with open(TRANSACTION_HISTORY, newline="") as file:
            reader = csv.DictReader(file)
            transaction_file_headers = reader.fieldnames
            transaction_file_content = list(reader)
            if len(transaction_file_content) == 0:
                sys.exit(f"{TRANSACTION_HISTORY} is empty")

            name_matches_borrowed_item = False
            for row in transaction_file_content:
                if row["item_id"] == item_id and row["name"] == member.name:
                    status = row["STATUS"].strip().lower()
                    name_matches_borrowed_item = True
                    if status == "available":
                        item.status = models.Status.AVAILABLE
                        sys.exit(f"'{item.title}' id:{item.id} was not borrowed")
                    elif status == "unavailable":
                        item.status = models.Status.UNAVAILABLE

                        year, month, day = row["rent_date"].split("-")
                        year, month, day = int(year), int(month), int(day)
                        rent_date = dt.date(year=year, month=month, day=day)
                        item.rent_date = rent_date

                        # calling the return operation
                        librarian.return_item(
                            member=member, item=item, return_date=return_date
                        )

                        receipt = loan.generate_receipt(
                            member_object=member, item_object=item, rent_date=rent_date
                        )
                        receipt["return_date"] = return_date
                        # modifying the content of the row
                        row["name"] = receipt["name"]
                        row["email"] = receipt["email"]
                        row["item_title"] = receipt["item_title"]
                        row["item_id"] = receipt["item_id"]
                        row["STATUS"] = receipt["STATUS"]
                        row["return_date"] = return_date

                    else:
                        sys.exit(
                            f"col: 'STATUS' in '{TRANSACTION_HISTORY}' is/are corrupt"
                        )
            if name_matches_borrowed_item is False:
                sys.exit(f"'{item.title}' wasn't borrowed by {member.email}")
    except FileNotFoundError:
        sys.exit(f"file: '{TRANSACTION_HISTORY}' not found in current directory")
    except KeyError as e:
        print(e)
        sys.exit(
            f"{TRANSACTION_HISTORY} is corrupt. the headers of {TRANSACTION_HISTORY} are corrupt."
        )
    except (ValueError, TypeError) as e:
        sys.exit(e)

    # updating the log
    try:
        with open(TRANSACTION_HISTORY, "w") as file:
            writer = csv.DictWriter(file, fieldnames=transaction_file_headers)
            writer.writeheader()
            writer.writerows(transaction_file_content)
            for row in members_file_content:
                if row["email"] == member.email:
                    row["limit"] = f"{member.limit_used}/{member.rental_limit}"
                    row["penalty"] = member.accumulated_penalty
            with open(MEMBERS_DB, "w") as file:
                writer = csv.DictWriter(file, fieldnames=members_file_headers)
                writer.writeheader()
                writer.writerows(members_file_content)
        print("Operation completed with no errors")

    except FileNotFoundError:
        sys.exit()


def change_item_title():
    while True:
        try:
            item_id = input("item ID: ").strip()

            """scanning the csv file for email match"""
            with open(SHELF, newline="") as file:
                reader = csv.DictReader(file)
                field_names = reader.fieldnames
                content_list = list(reader)
                id_db_check_result = None

                for dict_item in content_list:
                    if dict_item["id"] == item_id:
                        id_db_check_result = True

                if id_db_check_result is None:
                    print(f"-- ID: '{item_id}' not found! --")
                    continue

                if id_db_check_result is True:
                    while True:
                        try:
                            new_title = input("new title: ").strip()
                            if not new_title:
                                continue
                            type_match = None
                            for dict_item in content_list:
                                if dict_item["id"] == item_id:
                                    if dict_item["type"].strip().lower() == "book":
                                        item_object = models.Book(dict_item["title"])
                                        type_match = True
                                    elif dict_item["type"].strip().lower() == "dvd":
                                        item_object = models.Dvd(dict_item["title"])
                                        type_match = True

                                    if type_match is None:
                                        raise ValueError(
                                            f"The value of col: title '{dict_item["type"]} is not of type book or dvd"
                                        )
                                    item_object.change_title(new_title=new_title)
                                    dict_item["title"] = item_object.title

                            """writing the name change to the csv file"""
                            with open(SHELF, "w") as file:
                                writer = csv.DictWriter(file, fieldnames=field_names)
                                writer.writeheader()
                                writer.writerows(content_list)
                                print("operation completed with no errors")

                        except ValueError as e:
                            sys.exit(e)
                        break

        except FileNotFoundError:
            print(
                f"'{SHELF}' does not exist. create the file to perform a name change operation"
            )
        break


def search():
    while True:
        keyword = input("Search: ")
        if not keyword:
            continue
        break
    try:
        with open(SHELF, newline="") as file:
            reader = csv.DictReader(file)
            file_content = list(reader)
            class_container = []

            for dict_item in file_content:
                title = dict_item["title"]
                id = dict_item["id"]
                if not title or not id:
                    raise ValueError()
                object = models.Book(title)
                object.change_id(id)
                class_container.append(object)

            librarian.search(keyword=keyword, container=class_container)
    except KeyError as e:
        sys.exit(f"{e}\n '{SHELF}' is corrupt")
    except ValueError:
        sys.exit(f"{SHELF} is corrupt")


if __name__ == "__main__":
    main()
