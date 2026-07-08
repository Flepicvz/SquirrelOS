#!/usr/bin/env python3
"""
BigSquirrelOS - a tiny console 'OS shell' that runs on top of a minimal
Debian install. Acts as the main menu you land in after login.
"""

import os
import subprocess
import shutil
import shlex
import sys

HOME = os.path.expanduser("~")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def clear():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nPress Enter to continue...")


def run(cmd, shell=False):
    """Run a command, show output, and never crash the whole OS on failure."""
    try:
        subprocess.run(cmd, shell=shell)
    except FileNotFoundError:
        print(f"Command not found: {cmd}")
    except Exception as e:
        print(f"Something went wrong running that: {e}")


def tool_installed(name):
    return shutil.which(name) is not None


# ---------------------------------------------------------------------------
# File explorer ("Acorn Stash")
# ---------------------------------------------------------------------------

def createfile():
    clear()
    name = input("Enter the filename to bury (create): ").strip()
    try:
        with open(name, "x") as f:
            content = input("Enter file content (optional): ")
            f.write(content)
        print(f"Buried '{name}' safely in the cache.")
    except FileExistsError:
        print("You've already buried a file with that name!")
    except OSError as e:
        print(f"Couldn't bury file: {e}")


def viewfile():
    clear()
    name = input("Enter the filename to dig up (view): ").strip()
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
    clear()
    name = input("Enter the filename to nibble on (edit): ").strip()
    if not os.path.exists(name):
        print("No acorn buried with that name.")
        return
    mode = input("Overwrite (o) or append (a)? ").strip().lower()
    content = input("Enter content to add: ")
    try:
        with open(name, "w" if mode == "o" else "a") as f:
            f.write(content)
        print(f"'{name}' nibbled and updated.")
    except OSError as e:
        print(f"Couldn't edit file: {e}")


def deletefile():
    clear()
    name = input("Enter the filename to toss (delete): ").strip()
    try:
        os.remove(name)
        print(f"Tossed '{name}' out of the tree.")
    except FileNotFoundError:
        print("No acorn buried with that name.")
    except OSError as e:
        print(f"Couldn't delete file: {e}")


def listfiles():
    clear()
    print(f"--- Acorns in {os.getcwd()} ---")
    try:
        entries = os.listdir(".")
        if not entries:
            print("(empty - no acorns here)")
        for entry in sorted(entries):
            tag = "/" if os.path.isdir(entry) else ""
            print(f"  {entry}{tag}")
    except OSError as e:
        print(f"Couldn't list directory: {e}")


def walnut():
    while True:
        clear()
        print("Welcome to the BigSquirrelOS Walnut (File Explorer)")
        print(f"Current directory: {os.getcwd()}")
        print("A Bury a new acorn (create file)")
        print("B Dig up an acorn (view file)")
        print("C Nibble on an acorn (edit file)")
        print("D Toss an acorn (delete file)")
        print("F List acorns in this directory")
        print("E Scurry back")
        choice = input("What would you like to do? ").strip().lower()
        if choice == "a":
            createfile()
        elif choice == "b":
            viewfile()
        elif choice == "c":
            editfile()
        elif choice == "d":
            deletefile()
        elif choice == "f":
            listfiles()
        elif choice == "e":
            return
        else:
            print("Invalid option. Try again.")
            pause()
            continue
        pause()


# ---------------------------------------------------------------------------
# System info (fastfetch)
# ---------------------------------------------------------------------------

def show_fastfetch():
    clear()
    if tool_installed("fastfetch"):
        run(["fastfetch"])
    else:
        print("fastfetch isn't installed yet.")
        print("Install it with: sudo apt install -y fastfetch")
    pause()


# ---------------------------------------------------------------------------
# GUI / Firefox launcher
# ---------------------------------------------------------------------------

def launch_gui():
    """Start i3 via startx. Blocks until the WM session is closed."""
    clear()
    if not tool_installed("startx"):
        print("startx isn't installed. Install xorg first:")
        print("  sudo apt install -y xorg")
        pause()
        return
    print("Launching graphical environment (i3)...")
    print("Close/exit i3 (default: Mod+Shift+E) to return here.")
    run("startx", shell=True)
    print("Back in BigSquirrelOS.")
    pause()


def launch_firefox_direct():
    """
    One-shot shortcut: start X + i3, then immediately open Firefox inside it,
    without needing to manually open a terminal in i3 first.
    Requires an ~/.xinitrc that execs i3 (or i3 config with an autostart
    exec for firefox) - see setup notes below.
    """
    clear()
    if not tool_installed("startx"):
        print("startx isn't installed. Install xorg first:")
        print("  sudo apt install -y xorg")
        pause()
        return
    if not tool_installed("firefox") and not tool_installed("firefox-esr"):
        print("Firefox isn't installed. Install it with:")
        print("  sudo apt install -y firefox-esr")
        pause()
        return

    firefox_bin = "firefox" if tool_installed("firefox") else "firefox-esr"

    print("Launching i3 and opening Firefox automatically...")
    print("Close Firefox and exit i3 (Mod+Shift+E) to return here.")

    # This launches X with a one-off command instead of reading .xinitrc,
    # so it starts i3 AND firefox together without editing your normal
    # .xinitrc setup.
    cmd = f"startx /usr/bin/i3 -- vt$(fgconsole) & sleep 1.5 && DISPLAY=:0 {firefox_bin}"
    run(cmd, shell=True)
    print("Back in BigSquirrelOS.")
    pause()


# ---------------------------------------------------------------------------
# Misc extra features
# ---------------------------------------------------------------------------

def run_shell_command():
    clear()
    print("Run a one-off shell command (type 'back' to cancel).")
    cmd = input("$ ").strip()
    if cmd.lower() in ("back", ""):
        return
    try:
        args = shlex.split(cmd)
        run(args)
    except ValueError as e:
        print(f"Couldn't parse that command: {e}")
    pause()


def system_info():
    clear()
    print("--- BigSquirrelOS System Info ---")
    print(f"Hostname : {subprocess.getoutput('hostname')}")
    print(f"Uptime   : {subprocess.getoutput('uptime -p')}")
    print(f"Kernel   : {subprocess.getoutput('uname -r')}")
    print(f"Disk     : {subprocess.getoutput('df -h / --output=used,size,pcent | tail -1')}")
    print(f"Memory   : {subprocess.getoutput(chr(39).join(['free -h | awk ', '/Mem/ {print $3\"/\"$2}', '']))}")
    pause()


def about():
    clear()
    print("BigSquirrelOS - the nuttiest OS in the forest")
    print("A lightweight console shell built on minimal Debian + i3.")
    print("Features: file management, system info, quick GUI/Firefox launch.")
    pause()


def help_menu():
    clear()
    print("--- Help ---")
    print("A - Open the Walnut, your file manager")
    print("B - Show fastfetch system info panel")
    print("C - Launch i3 (graphical session)")
    print("D - Launch i3 + Firefox instantly")
    print("S - Run a one-off shell command")
    print("I - Basic system info (no fastfetch needed)")
    print("H - This help screen")
    print("Q - Hibernate (exit BigSquirrelOS)")
    pause()


# ---------------------------------------------------------------------------
# Home menu
# ---------------------------------------------------------------------------

def home():
    while True:
        clear()
        print("Welcome to BigSquirrelOS - the nuttiest OS in the forest")
        print("A Open the Walnut (file explorer)")
        print("B Show fastfetch info")
        print("C Launch graphical session (i3)")
        print("D Launch i3 + Firefox instantly")
        print("S Run a shell command")
        print("I System info")
        print("H Help")
        print("Q Hibernate (shut down)")
        choice = input("Enter the corresponding letter: ").strip().lower()

        if choice == "a":
            walnut()
        elif choice == "b":
            show_fastfetch()
        elif choice == "c":
            launch_gui()
        elif choice == "d":
            launch_firefox_direct()
        elif choice == "s":
            run_shell_command()
        elif choice == "i":
            system_info()
        elif choice == "h":
            help_menu()
        elif choice == "q":
            clear()
            print("Curling up for hibernation... goodbye!")
            break
        else:
            print("That's not a valid option, try again.")
            pause()


if __name__ == "__main__":
    home()