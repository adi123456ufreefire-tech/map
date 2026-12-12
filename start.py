
"""Application entry point for UrbanPathFinder."""

import importlib.util
import json
import sys
import tkinter as tk
import traceback
from pathlib import Path
from tkinter import messagebox

from engine.network_engine import CityGraph


PROJECT_DIR = Path(__file__).resolve().parent

DATA_FILE = PROJECT_DIR / "resources" / "city_network.json"

GUI_FILE = PROJECT_DIR / "gui" / "navigation window.py"


def load_city_graph():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"City data file was not found: {DATA_FILE}"
        )

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if (
        not isinstance(data, dict)
        or "locations" not in data
        or "roads" not in data
    ):
        raise ValueError(
            "city_network.json must contain 'locations' and 'roads'."
        )

    graph = CityGraph()

    for location in data["locations"]:
        graph.add_location(location)

    for road in data["roads"]:

        if not isinstance(road, list) or len(road) != 4:
            raise ValueError(
                "Each road must be "
                "[source, destination, distance, travel_time]."
            )

        source, destination, distance, travel_time = road

        graph.add_road(
            source,
            destination,
            distance,
            travel_time
        )

    return graph


def load_navigation_window_class():
    """Load the GUI module whose filename contains a space."""

    spec = importlib.util.spec_from_file_location(
        "navigation_window",
        GUI_FILE
    )

    if spec is None or spec.loader is None:
        raise ImportError(
            f"Could not load the GUI module: {GUI_FILE}"
        )

    module = importlib.util.module_from_spec(spec)

    sys.modules[spec.name] = module

    spec.loader.exec_module(module)

    return module.NavigationWindow


def main():
    try:
        graph = load_city_graph()

        NavigationWindow = load_navigation_window_class()

        root = tk.Tk()

        NavigationWindow(
            root,
            graph,
            DATA_FILE
        )

        root.mainloop()

    except Exception as error:
        traceback.print_exc()

        error_root = tk.Tk()
        error_root.withdraw()

        messagebox.showerror(
            "UrbanPathFinder Error",
            str(error)
        )

        error_root.destroy()


if __name__ == "__main__":
    main()
