from pathlib import Path

from tabulate import tabulate

INVENTORY_FILE = Path(__file__).parent / "inventory.txt"
HEADERS = ["Country", "Code", "Product", "Cost", "Quantity"]


class Shoe:

    def __init__(self, country, code, product, cost, quantity):
        self.country = country
        self.code = code
        self.product = product
        self.cost = cost
        self.quantity = quantity

    def get_cost(self):
        return self.cost

    def get_quantity(self):
        return self.quantity

    def valuation(self):
        return self.cost * self.quantity

    def to_row(self):
        return [self.country, self.code, self.product,
                self.cost, self.quantity]

    def __str__(self):
        return (f"{self.country}, {self.code}, {self.product}, "
                f"{self.cost}, {self.quantity}")


#  =============Shoe list===========

shoe_list = []


#  ==========Functions outside the class==============

def show_table(title, rows, headers=HEADERS):
    """Print a titled table."""
    print(f"\n{title}")
    print("=" * 50)
    print(tabulate(rows, headers=headers, tablefmt="grid"))


def read_shoes_data():
    """Read inventory.txt, skip the header and fill the shoe list."""
    shoe_list.clear()
    try:
        with open(INVENTORY_FILE, "r", encoding="utf-8-sig") as file:
            next(file, None)
            for line in file:
                if not line.strip():
                    continue
                try:
                    country, code, product, cost, quantity = (
                        line.strip().split(","))
                    shoe_list.append(Shoe(country, code, product,
                                          float(cost), int(quantity)))
                except ValueError:
                    print(f"Bad line skipped: {line.strip()}")
    except FileNotFoundError:
        print(f"File not found: {INVENTORY_FILE}")
    print(f"{len(shoe_list)} shoes loaded.")


def save_shoes():
    """Write the shoe list back to inventory.txt."""
    try:
        with open(INVENTORY_FILE, "w", encoding="utf-8") as file:
            file.write(",".join(HEADERS) + "\n")
            for s in shoe_list:
                cost = int(s.cost) if s.cost.is_integer() else s.cost
                file.write(f"{s.country},{s.code},{s.product},"
                           f"{cost},{s.quantity}\n")
        print("Stock file updated.")
    except OSError as error:
        print(f"Could not save the file: {error}")


def ask_number(prompt, minimum, maximum=None):
    """Ask until the user enters a whole number in range."""
    while True:
        try:
            number = int(input(prompt))
        except ValueError:
            print("Please enter a whole number.")
            continue
        if number < minimum or (maximum is not None and number > maximum):
            print("That number is out of range.")
            continue
        return number


def view_all():
    """Show all shoes."""
    show_table("Stock Report", [s.to_row() for s in shoe_list])


def low_stock_report():
    """Show the lowest stock items and optionally update them."""
    count = ask_number(
        f"How many low stock items to show (1-{len(shoe_list)}): ",
        1, len(shoe_list))
    low_stock = sorted(shoe_list, key=lambda s: s.quantity)[:count]
    show_table("Low Stock Report", [s.to_row() for s in low_stock])

    answer = input("Update these quantities? (Y/N): ").strip().lower()
    if answer != "y":
        return

    for shoe in low_stock:
        shoe.quantity = ask_number(
            f"{shoe.product} (current {shoe.quantity}) - new quantity: ", 0)
    save_shoes()
    show_table("Updated Low Stock Report", [s.to_row() for s in low_stock])


def search_shoe():
    """Search by shoe code or product name."""
    check = input("Do you know the shoe code? (Y/N): ").strip().lower()
    if check not in ("y", "n"):
        print("Invalid entry.")
        return

    for attempt in range(1, 4):
        if check == "y":
            term = input("Enter the shoe code: ").strip().lower()
            found = [s for s in shoe_list if s.code.lower() == term]
        else:
            term = input("Enter the product name: ").strip().lower()
            found = [s for s in shoe_list
                     if term and term in s.product.lower()]

        if found:
            show_table("Search Report", [s.to_row() for s in found])
            return
        print(f"No match found. Attempt {attempt} of 3.")

    print("Too many invalid attempts.")


def valuation_report():
    """Show value (cost x quantity) for every shoe."""
    rows = [s.to_row() + [s.valuation()] for s in shoe_list]
    show_table("Valuation Report", rows, HEADERS + ["Value"])
    total = sum(s.valuation() for s in shoe_list)
    print(f"Total stock value: {total:,.2f}")


def highest_qty():
    """Show the shoe with the highest quantity as being for sale."""
    shoe = max(shoe_list, key=lambda s: s.quantity)
    show_table("FOR SALE", [shoe.to_row()])


#  ==========Main Menu=============

MENU = {
    "1": ("View stock report", view_all),
    "2": ("Update low stock report", low_stock_report),
    "3": ("Search for shoes", search_shoe),
    "4": ("Generate a valuation report", valuation_report),
    "5": ("Generate a sales report", highest_qty),
}


def run():
    """Load the data and run the menu."""
    read_shoes_data()
    if not shoe_list:
        return

    while True:
        print("\nMenu")
        for key, (label, _) in MENU.items():
            print(f"{key}. {label}")
        print("0. Exit")

        choice = input("Choose: ").strip()
        if choice == "0":
            print("Goodbye")
            break
        if choice in MENU:
            MENU[choice][1]()
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    run()
