import os

def createfile():
    name = input("Enter the filename to bury: ").strip()
    try:
        with open(name, "x") as f:
            content = input("Enter file content: ")
            f.write(content)
        print(f"Buried '{name}' safely.")
    except FileExistsError:
        print("You've already buried a file with that name!")
    except OSError as e:
        print(f"Couldn't bury file: {e}")

def viewfile():
    name = input("Enter the filename to dig up: ").strip()
    try:
        with open(name, "r") as f:
            print("--- Acorn contents ---")
            print(f.read())
            print("----------------------")
    except FileNotFoundError:
        print("No acorn buried with that name.")
    except OSError as e:
        print(f"Couldn't dig up file: {e}")

def editfile():
    name = input("Enter the filename to nibble on: ").strip()
    if not os.path.exists(name):
        print("No acorn buried with that name.")
        return
    mode = input("Overwrite (o) or append (a)? ").strip().lower()
    content = input("Enter content to add: ")
    try:
        with open(name, "w" if mode == "o" else "a") as f:
            f.write(content)
        print(f"'{name}' updated.")
    except OSError as e:
        print(f"Couldn't edit file: {e}")

def deletefile():
    name = input("Enter the filename to toss: ").strip()
    try:
        os.remove(name)
        print(f"Tossed '{name}'.")
    except FileNotFoundError:
        print("No acorn buried with that name.")
    except OSError as e:
        print(f"Couldn't delete file: {e}")

def walnut():
    while True:
        print("\nWelcome to the BigSquirrelOS Walnut")
        print("[A] Bury a new acorn")
        print("[B] Dig up an acorn")
        print("[C] Nibble on an acorn")
        print("[D] Toss an acorn")
        print("[E] Scurry back")
        choice = input("What would you like to do? ").strip().lower()
        if choice == "a":
            createfile()
        elif choice == "b":
            viewfile()
        elif choice == "c":
            editfile()
        elif choice == "d":
            deletefile()
        elif choice == "e":
            return
        else:
            print("Invalid option. Try again.")

def home():
    while True:
        print("\nWelcome to BigSquirrelOS")
        print("[A] Open the Walnut")
        print("[Q] Hibernate")
        choice = input("Enter the corresponding letter: ").strip().lower()
        if choice == "a":
            walnut()
        elif choice == "q":
            print("Curling up for hibernation... goodbye!")
            break
        else:
            print("That's not a valid option, try again.")

if __name__ == "__main__":
    home()