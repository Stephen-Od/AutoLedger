import os
from tempfile import TemporaryDirectory
from pathlib import Path
from math import isclose
from main import load_expenses
import fuel

original_file = fuel.FUEL_FILE
original_directory = os.getcwd()

with TemporaryDirectory() as test_directory:
    try:
        os.chdir(test_directory)
        fuel.FUEL_FILE = Path(test_directory) / "fuel.json"

        # Test new fuel purchases
        fuel.add_refuel(40, 66.80, 80000, True)
        assert fuel.get_consumption() is None

        fuel.add_refuel(15, 25.05, 80200, False)
        assert fuel.get_consumption() is None

        fuel.add_refuel(20, 33.40, 80500, True)

        # Test fuel calculations
        assert isclose(fuel.get_consumption(), 7.0)
        assert isclose(fuel.get_average_fuel_price(), 1.67)
        assert isclose(fuel.get_cost_per_km(), 0.1169)
        assert isclose(fuel.estimate_journey_cost(20), 2.338)

        print("Fuel calculations passed!")

        # Test automatic expense creation
        expenses = load_expenses()

        assert len(expenses) == 3
        assert all(e["category"] == "Fuel" for e in expenses)
        assert isclose(sum(e["amount"] for e in expenses), 125.25)

        print("Automatic expense creation passed!")

        # Test previously recorded purchase
        fuel.add_refuel(
            10, 16.70, 80600, False,
            already_recorded=True
        )

        assert len(fuel.load_fuel()) == 4
        assert len(load_expenses()) == 3

        print("Existing expense protection passed!")

        # Test duplicate prevention
        try:
            fuel.add_refuel(10, 16.70, 80600, False)
        except ValueError:
            print("Duplicate refuelling protection passed!")
        else:
            raise AssertionError("Duplicate was accepted")

        assert len(fuel.load_fuel()) == 4
        assert len(load_expenses()) == 3

        print("All fuel integration tests passed!")

    finally:
        fuel.FUEL_FILE = original_file
        os.chdir(original_directory)