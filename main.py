from typing import Callable
from abc import abstractmethod, ABC
import enum

from tabulate import tabulate

from components import *
import pickle


class View(ABC):

    @abstractmethod
    def show_message(self, message : str):
        pass

    @abstractmethod
    def show_error(self, error : str):
        pass

    @abstractmethod
    def show_table(self, table):
        pass


class ConsoleView(View):

    def show_message(self, message):
        """
        Вивід повідомлення користувачеві
        """

        print(message)
    
    def show_error(self, error):
        """
        Вивід повідомлення про помилку користувачеві
        """
        print(error)

    def show_table(self, table, headers):

        """
        Вивід таблиці з результатами запиту
        """
        
        print(tabulate(
            table,
            headers=headers,
            tablefmt="grid"
            ))



def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()


def parse_input(user_input: str) -> tuple[str, list[str]]:
    """
    Розбирає введення користувача на команду та аргументи.
    """
    parts = user_input.split()

    if not parts:
        return "", []

    command, *args = parts
    return command.lower(), args


def add_contact(args: list[str], book: AddressBook):

    if len(args) != 2:
        raise IndexError("Usage: add <name> <phone>")

    name, phone = args
    record : Record = book.find(name.capitalize())

    if book.check_phone(phone):
        if record is None:
            temp_record = Record(name)
            temp_record.add_phone(phone)  
            book.add_record(temp_record)   
            return "Contact added."
        record.add_phone(phone)
        return "Contact updated."
    raise PhoneExistError("Phone already exists")

def show_birthday(args : list[str], book: AddressBook) -> datetime:

    if len(args) != 1:
        raise IndexError("Usage: show-birthday <name>")
    name = args[0]
    record: Record = book.find(name.capitalize())
    if record:
        return record.get_birthday()
    raise RecordNotFound("Record not found")

def add_birthday(args, book: AddressBook) -> str: 

    if len(args) != 2:
        raise IndexError("Usage: add-birthday <name> <birthday>")
    
    name, date = args
    record : Record = book.find(name.capitalize())
    if record:
        record.add_birthday(date)
        return "Birthday added"
    raise RecordNotFound("Record not found")


def change_contact(args: list[str], book: AddressBook) -> str:
    """
    Змінює номер існуючого контакту.
    """

    if len(args) != 3:
        raise IndexError("Usage: сhange <name> <old-phone> <new-phone>")

    name, old_phone, new_phone = args

    record: Record = book.find(name.capitalize())
    if record is None:
        raise RecordNotFound("Record not found")

    if not record.find_phone(old_phone):
        raise PhoneNotExistError("Phone not found")

    record.edit_phone(old_phone, new_phone)

    return "Contact updated."

def birthdays(args, book: AddressBook):

    if args:
        raise IndexError("Usage: birthdays")

    upcomming_birthday = book.get_upcoming_birthday()
    if not upcomming_birthday:
        raise NoUpcomingBirthdayError("No upcoming birthdays.")

    table =  []
    for item in upcomming_birthday:
        table.append([
            item["name"],
            item["birthday"]])
        
    return table



def show_phone(args: list[str], book: AddressBook) -> str:
    """
    Показує номер контакту.
    """
    if len(args) != 1:
        raise IndexError("Usage: phone <name>")    

    name = args[0]

    record = book.data.get(name.capitalize())
    if record:
        return ", ".join(p.value for p in record.phones)
    raise RecordNotFound("Record not found")


def show_all(args: list[str], book: AddressBook) -> str:
    """
    Показує всі контакти у вигляді таблиці.
    """

    if not book.data:
        raise ContactNotFound("No contacts found.")

    if args:
        raise IndexError("Usage: all")

    table = []

    for record in book.data.values():

        phones = ", ".join(phone.value for phone in record.phones)

        birthday = (
            record.birthday.value
            if record.birthday is not None
            else "Not set"
        )

        table.append([
            record.name.value,
            phones,
            birthday
        ])

    return table


class TEXT(enum.Enum):

    WELCOME = "Welcome to assistant bot!"
    WRONG_COMAND = "Invalid command."
    GOOD_BYE = "Thanks for using Address Book Assistant. Goodbye!"
    HELLO = "How can i help you ?"
    HELP = """
            Available commands:

            hello                 - greeting
            add <name> <phone>    - add a new contact
            change <name> <old_phone> <new_phone>
                                - change contact phone
            phone <name>          - show contact phones
            all                   - show all contacts

            add-birthday <name> <DD.MM.YYYY>
                                - add birthday
            show-birthday <name>  - show birthday
            birthdays             - show upcoming birthdays

            help                  - show this help message
            close / exit          - save data and exit
            """


def main() -> None:
    """
    Основна функція запуску бота.
    """
    contacts: AddressBook = load_data()

    con_view = ConsoleView()
    con_view.show_message(TEXT.WELCOME.value)

    while True:

        try:
            user_input = input("Enter a command: ")
        except KeyboardInterrupt:
            con_view.show_message("\n" + TEXT.GOOD_BYE.value)
            save_data(contacts)
            break

        command, args = parse_input(user_input)

        if command in ("close", "exit"):
            con_view.show_message(TEXT.GOOD_BYE.value)
            save_data(contacts)
            break

        elif command == "hello":
            con_view.show_message(TEXT.HELLO.value)

        elif command == "help":
            con_view.show_message(TEXT.HELP.value)
            
        elif command == "add":
            try: 
                result = add_contact(args, contacts)
                con_view.show_message(result)
            except Exception as e:
                con_view.show_error(str(e))
                
        elif command == "change":
            try:
                result = change_contact(args, contacts) 
                con_view.show_message(result)
            except Exception as e:
                con_view.show_error(str(e))
        
    
        elif command == "phone":
            try:
                result = show_phone(args, contacts)
                con_view.show_message(result)
            except Exception as e:
                con_view.show_error(str(e))

        elif command == "all":
            try:
                result = show_all(args, contacts)
                con_view.show_table(
                    result,
                    headers=["Name", "Phones", "Birthday"])
            except Exception as e:
                con_view.show_error(str(e))

        elif command == "add-birthday":
            try:
                result = add_birthday(args,contacts)
                con_view.show_message(result)
            except Exception as e:
                con_view.show_error(str(e))

        elif command == "show-birthday":
            try:
                result = show_birthday(args,contacts)
                con_view.show_message(result)
            except Exception as e:
                con_view.show_error(e)

        elif command == "birthdays":
            try:
                result = birthdays(args,contacts)
                con_view.show_table(
                    result,
                    headers=["Name", "Birthdays"])
            except Exception as e:
                con_view.show_error(e)
        else:
            con_view.show_message(TEXT.WRONG_COMAND.value)


if __name__ == "__main__":
    main()