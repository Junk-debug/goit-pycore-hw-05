from functools import wraps

EXIT_COMMANDS = ("exit", "close")

COMMANDS = {}


def input_error(func):
    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Enter the argument for the command. Type 'help' to see the usage."
        except IndexError:
            return "Enter the argument for the command. Type 'help' to see the usage."
        except KeyError:
            return "Contact not found."

    return inner


def command(name: str, usage: str):
    def register(handler):
        COMMANDS[name] = {"usage": usage, "handler": handler}
        return handler

    return register


@command("hello", usage="hello")
@input_error
def greet(args: list[str], contacts: dict[str, str]) -> str:
    return "How can I help you?"


@command("add", usage="add <name> <phone>")
@input_error
def add_contact(args: list[str], contacts: dict[str, str]) -> str:
    name, phone = args
    contacts[name] = phone
    return "Contact added."


@command("change", usage="change <name> <phone>")
@input_error
def change_contact(args: list[str], contacts: dict[str, str]) -> str:
    name, phone = args
    if name not in contacts:
        raise KeyError(name)
    contacts[name] = phone
    return "Contact updated."


@command("phone", usage="phone <name>")
@input_error
def show_phone(args: list[str], contacts: dict[str, str]) -> str:
    name = args[0]
    return contacts[name]


@command("all", usage="all")
@input_error
def show_all(args: list[str], contacts: dict[str, str]) -> str:
    if not contacts:
        return "No contacts saved yet."
    return "\n".join(f"{name}: {phone}" for name, phone in contacts.items())


@command("help", usage="help")
@input_error
def show_help(args: list[str], contacts: dict[str, str]) -> str:
    lines = [command["usage"] for command in COMMANDS.values()]
    lines.append(" | ".join(EXIT_COMMANDS))
    return "Available commands:\n" + "\n".join(f"  {line}" for line in lines)


def parse_input(user_input: str) -> tuple[str, list[str]]:
    name, *args = user_input.split()
    return name.lower(), args


def main() -> None:
    contacts = {}
    print("Welcome to the assistant bot! Type 'help' to see available commands.")

    while True:
        user_input = input("Enter a command: ").strip()

        if not user_input:
            continue

        name, args = parse_input(user_input)

        if name in EXIT_COMMANDS:
            print("Good bye!")
            break

        if name not in COMMANDS:
            print("Invalid command. Type 'help' to see available commands.")
            continue

        handler = COMMANDS[name]["handler"]
        print(handler(args, contacts))


if __name__ == "__main__":
    main()
