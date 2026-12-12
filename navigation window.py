
"""Tkinter interface for route finding, ranking and destination search."""

import json
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from engine.place_lookup import (
    brute_force_search,
    rabin_karp_search
)

from engine.route_ranking import (
    merge_sort,
    quick_sort
)


class NavigationWindow:

    def __init__(self, root, graph, data_path):
        self.root = root
        self.graph = graph
        self.data_path = Path(data_path)

        self.root.title(
            "UrbanPathFinder - City Navigation System"
        )

        self.root.geometry("1120x760")
        self.root.minsize(900, 620)

        self._build_header()
        self._build_tabs()
        self._refresh_location_choices()

    def _build_header(self):
        header = tk.Frame(
            self.root,
            bg="#17365d",
            height=86
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="URBAN PATH FINDER",
            font=("Arial", 22, "bold"),
            fg="white",
            bg="#17365d"
        ).pack(pady=(12, 3))

        tk.Label(
            header,
            text="City Navigation System | Graph Algorithms and String Matching",
            font=("Arial", 10),
            fg="#dce6f1",
            bg="#17365d"
        ).pack()

    def _build_tabs(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        self.route_tab = ttk.Frame(
            self.notebook,
            padding=14
        )

        self.network_tab = ttk.Frame(
            self.notebook,
            padding=14
        )

        self.ranking_tab = ttk.Frame(
            self.notebook,
            padding=14
        )

        self.search_tab = ttk.Frame(
            self.notebook,
            padding=14
        )

        self.notebook.add(
            self.route_tab,
            text="Shortest Route"
        )

        self.notebook.add(
            self.network_tab,
            text="Locations and Roads"
        )

        self.notebook.add(
            self.ranking_tab,
            text="Route Ranking"
        )

        self.notebook.add(
            self.search_tab,
            text="Destination Search"
        )

        self._build_route_tab()
        self._build_network_tab()
        self._build_ranking_tab()
        self._build_search_tab()

    def _refresh_location_choices(self):
        locations = self.graph.locations

        for name in (
            "start_box",
            "end_box",
            "road_source_box",
            "road_destination_box"
        ):
            widget = getattr(self, name, None)

            if widget is not None:
                widget["values"] = locations

        if locations:

            if self.start_box.get() not in locations:
                self.start_box.current(0)

            if self.end_box.get() not in locations:
                self.end_box.current(
                    min(1, len(locations) - 1)
                )

            if self.road_source_box.get() not in locations:
                self.road_source_box.current(0)

            if self.road_destination_box.get() not in locations:
                self.road_destination_box.current(
                    min(1, len(locations) - 1)
                )

    def _save_network(self):
        self.data_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self.data_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            json.dump(
                self.graph.to_dict(),
                file,
                indent=2,
                ensure_ascii=False
            )

    # SHORTEST ROUTE

    def _build_route_tab(self):
        ttk.Label(
            self.route_tab,
            text="Find the Shortest Route",
            font=("Arial", 17, "bold")
        ).pack(
            anchor="w",
            pady=(0, 14)
        )

        form = ttk.Frame(self.route_tab)
        form.pack(anchor="w", fill="x")

        ttk.Label(
            form,
            text="Starting location:"
        ).grid(
            row=0,
            column=0,
            sticky="w",
            padx=6,
            pady=8
        )

        self.start_box = ttk.Combobox(
            form,
            state="readonly",
            width=28
        )
        self.start_box.grid(
            row=0,
            column=1,
            padx=6,
            pady=8
        )

        ttk.Label(
            form,
            text="Destination:"
        ).grid(
            row=1,
            column=0,
            sticky="w",
            padx=6,
            pady=8
        )

        self.end_box = ttk.Combobox(
            form,
            state="readonly",
            width=28
        )
        self.end_box.grid(
            row=1,
            column=1,
            padx=6,
            pady=8
        )

        ttk.Label(
            form,
            text="Find shortest by:"
        ).grid(
            row=2,
            column=0,
            sticky="w",
            padx=6,
            pady=8
        )

        self.route_weight_box = ttk.Combobox(
            form,
            state="readonly",
            width=28,
            values=["Distance", "Travel time"]
        )
        self.route_weight_box.grid(
            row=2,
            column=1,
            padx=6,
            pady=8
        )
        self.route_weight_box.current(0)

        ttk.Button(
            form,
            text="Find Route",
            command=self._find_route
        ).grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="w",
            padx=6,
            pady=12
        )

        self.route_output = tk.Text(
            self.route_tab,
            height=13,
            wrap="word",
            font=("Consolas", 11)
        )

        self.route_output.pack(
            fill="both",
            expand=True,
            pady=(12, 0)
        )

        self.route_output.insert(
            "end",
            "Select a starting location and destination, then click Find Route."
        )

    def _find_route(self):
        start = self.start_box.get()
        destination = self.end_box.get()

        if not start or not destination:
            messagebox.showwarning(
                "Locations required",
                "Please select both locations."
            )
            return

        weight = (
            "distance"
            if self.route_weight_box.get() == "Distance"
            else "time"
        )

        try:
            result = self.graph.shortest_path(
                start,
                destination,
                weight
            )

        except (ValueError, KeyError) as error:
            messagebox.showerror(
                "Route error",
                str(error)
            )
            return

        self.route_output.delete("1.0", "end")

        if result is None:
            self.route_output.insert(
                "end",
                f"No route connects {start} and {destination}."
            )
            return

        self.route_output.insert(
            "end",
            "SHORTEST ROUTE RESULT\n"
        )

        self.route_output.insert(
            "end",
            "=" * 48 + "\n\n"
        )

        self.route_output.insert(
            "end",
            " -> ".join(result["path"]) + "\n\n"
        )

        self.route_output.insert(
            "end",
            f"Total distance: {result['distance']:.2f} km\n"
        )

        self.route_output.insert(
            "end",
            f"Estimated travel time: {result['time']:.2f} minutes\n"
        )

        self.route_output.insert(
            "end",
            f"Intermediate stops: {result['stops']}\n"
        )

        self.route_output.insert(
            "end",
            f"Optimized by: {weight.title()}\n"
        )

    # ADD LOCATIONS AND ROADS

    def _build_network_tab(self):
        ttk.Label(
            self.network_tab,
            text="Manage City Network",
            font=("Arial", 17, "bold")
        ).pack(
            anchor="w",
            pady=(0, 12)
        )

        location_frame = ttk.LabelFrame(
            self.network_tab,
            text="Add a Location",
            padding=12
        )

        location_frame.pack(
            fill="x",
            pady=6
        )

        ttk.Label(
            location_frame,
            text="Location name:"
        ).grid(
            row=0,
            column=0,
            padx=6,
            pady=6,
            sticky="w"
        )

        self.new_location_entry = ttk.Entry(
            location_frame,
            width=32
        )

        self.new_location_entry.grid(
            row=0,
            column=1,
            padx=6,
            pady=6
        )

        ttk.Button(
            location_frame,
            text="Add Location",
            command=self._add_location
        ).grid(
            row=0,
            column=2,
            padx=6,
            pady=6
        )

        road_frame = ttk.LabelFrame(
            self.network_tab,
            text="Build or Update a Road",
            padding=12
        )

        road_frame.pack(
            fill="x",
            pady=10
        )

        ttk.Label(
            road_frame,
            text="From:"
        ).grid(
            row=0,
            column=0,
            padx=6,
            pady=6,
            sticky="w"
        )

        self.road_source_box = ttk.Combobox(
            road_frame,
            state="readonly",
            width=22
        )

        self.road_source_box.grid(
            row=0,
            column=1,
            padx=6,
            pady=6
        )

        ttk.Label(
            road_frame,
            text="To:"
        ).grid(
            row=0,
            column=2,
            padx=6,
            pady=6,
            sticky="w"
        )

        self.road_destination_box = ttk.Combobox(
            road_frame,
            state="readonly",
            width=22
        )

        self.road_destination_box.grid(
            row=0,
            column=3,
            padx=6,
            pady=6
        )

        ttk.Label(
            road_frame,
            text="Distance (km):"
        ).grid(
            row=1,
            column=0,
            padx=6,
            pady=6,
            sticky="w"
        )

        self.distance_entry = ttk.Entry(
            road_frame,
            width=25
        )

        self.distance_entry.grid(
            row=1,
            column=1,
            padx=6,
            pady=6
        )

        ttk.Label(
            road_frame,
            text="Travel time (minutes):"
        ).grid(
            row=1,
            column=2,
            padx=6,
            pady=6,
            sticky="w"
        )

        self.time_entry = ttk.Entry(
            road_frame,
            width=25
        )

        self.time_entry.grid(
            row=1,
            column=3,
            padx=6,
            pady=6
        )

        ttk.Button(
            road_frame,
            text="Save Road",
            command=self._add_road
        ).grid(
            row=2,
            column=0,
            columnspan=4,
            padx=6,
            pady=12,
            sticky="w"
        )

        self.network_status = tk.StringVar(
            value="Add locations before connecting them with roads."
        )

        ttk.Label(
            self.network_tab,
            textvariable=self.network_status,
            wraplength=850
        ).pack(
            anchor="w",
            pady=10
        )

    def _add_location(self):
        name = self.new_location_entry.get().strip()

        try:
            self.graph.add_location(name)
            self._save_network()
            self._refresh_location_choices()

            self.new_location_entry.delete(0, "end")

            self.network_status.set(
                f"Location '{name}' added and saved."
            )

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Could not add location",
                str(error)
            )

    def _add_road(self):
        source = self.road_source_box.get()
        destination = self.road_destination_box.get()

        distance = self.distance_entry.get().strip()
        travel_time = self.time_entry.get().strip()

        if not source or not destination:
            messagebox.showwarning(
                "Locations required",
                "Select both road endpoints."
            )
            return

        try:
            self.graph.add_road(
                source,
                destination,
                distance,
                travel_time
            )

            self._save_network()

            self.distance_entry.delete(0, "end")
            self.time_entry.delete(0, "end")

            self.network_status.set(
                f"Road saved: {source} <-> {destination}."
            )

        except (ValueError, OSError) as error:
            messagebox.showerror(
                "Could not save road",
                str(error)
            )

    # ROUTE RANKING

    def _build_ranking_tab(self):
        ttk.Label(
            self.ranking_tab,
            text="Rank Available Routes",
            font=("Arial", 17, "bold")
        ).pack(
            anchor="w",
            pady=(0, 10)
        )

        controls = ttk.Frame(self.ranking_tab)
        controls.pack(fill="x", pady=6)

        ttk.Label(
            controls,
            text="Rank by:"
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=5
        )

        self.rank_metric_box = ttk.Combobox(
            controls,
            state="readonly",
            width=23,
            values=[
                "Distance",
                "Travel time",
                "Intermediate stops"
            ]
        )

        self.rank_metric_box.grid(
            row=0,
            column=1,
            padx=5,
            pady=5
        )

        self.rank_metric_box.current(0)

        ttk.Label(
            controls,
            text="Sorting algorithm:"
        ).grid(
            row=0,
            column=2,
            padx=5,
            pady=5
        )

        self.sort_algorithm_box = ttk.Combobox(
            controls,
            state="readonly",
            width=18,
            values=["Merge Sort", "Quick Sort"]
        )

        self.sort_algorithm_box.grid(
            row=0,
            column=3,
            padx=5,
            pady=5
        )

        self.sort_algorithm_box.current(0)

        ttk.Button(
            controls,
            text="Rank Routes",
            command=self._rank_routes
        ).grid(
            row=0,
            column=4,
            padx=5,
            pady=5
        )

        ttk.Button(
            controls,
            text="Compare Algorithms",
            command=self._compare_sorts
        ).grid(
            row=0,
            column=5,
            padx=5,
            pady=5
        )

        columns = (
            "origin",
            "destination",
            "route",
            "distance",
            "time",
            "stops"
        )

        self.route_table = ttk.Treeview(
            self.ranking_tab,
            columns=columns,
            show="headings",
            height=15
        )

        headings = {
            "origin": "Origin",
            "destination": "Destination",
            "route": "Shortest path",
            "distance": "Distance (km)",
            "time": "Time (min)",
            "stops": "Stops"
        }

        widths = {
            "origin": 110,
            "destination": 110,
            "route": 300,
            "distance": 100,
            "time": 100,
            "stops": 70
        }

        for column in columns:
            self.route_table.heading(
                column,
                text=headings[column]
            )

            self.route_table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.route_table.pack(
            fill="both",
            expand=True,
            pady=(10, 4)
        )

        self.ranking_status = tk.StringVar(
            value="Routes are generated from the current city network."
        )

        ttk.Label(
            self.ranking_tab,
            textvariable=self.ranking_status
        ).pack(
            anchor="w",
            pady=4
        )

    def _build_route_catalog(self, metric):
        locations = self.graph.locations

        optimize_by = (
            metric
            if metric in ("distance", "time")
            else "distance"
        )

        routes = []

        for index, origin in enumerate(locations):

            for destination in locations[index + 1:]:

                result = self.graph.shortest_path(
                    origin,
                    destination,
                    optimize_by
                )

                if result is not None:
                    routes.append({
                        "origin": origin,
                        "destination": destination,
                        "path": result["path"],
                        "distance": result["distance"],
                        "time": result["time"],
                        "stops": result["stops"]
                    })

        return routes

    def _selected_sort_key(self):
        selected = self.rank_metric_box.get()

        if selected == "Travel time":
            return "time"

        if selected == "Intermediate stops":
            return "stops"

        return "distance"

    def _run_selected_sort(self):
        key = self._selected_sort_key()

        routes = self._build_route_catalog(key)

        algorithm = self.sort_algorithm_box.get()

        started = time.perf_counter()

        if algorithm == "Quick Sort":
            ranked = quick_sort(routes, key)
        else:
            ranked = merge_sort(routes, key)

        elapsed = time.perf_counter() - started

        return ranked, elapsed, key

    def _display_ranked_routes(self, ranked):
        for item in self.route_table.get_children():
            self.route_table.delete(item)

        for route in ranked:
            self.route_table.insert(
                "",
                "end",
                values=(
                    route["origin"],
                    route["destination"],
                    " -> ".join(route["path"]),
                    f"{route['distance']:.2f}",
                    f"{route['time']:.2f}",
                    route["stops"]
                )
            )

    def _rank_routes(self):
        ranked, elapsed, key = self._run_selected_sort()

        self._display_ranked_routes(ranked)

        self.ranking_status.set(
            f"{len(ranked)} route(s) ranked by {key}. "
            f"Sorting time: {elapsed:.8f} seconds."
        )

    def _compare_sorts(self):
        key = self._selected_sort_key()

        routes = self._build_route_catalog(key)

        started = time.perf_counter()
        merge_result = merge_sort(routes, key)
        merge_elapsed = time.perf_counter() - started

        started = time.perf_counter()
        quick_result = quick_sort(routes, key)
        quick_elapsed = time.perf_counter() - started

        self._display_ranked_routes(merge_result)

        self.ranking_status.set(
            f"Compared on {len(routes)} route(s), ranked by {key}. "
            f"Merge Sort: {merge_elapsed:.8f} s | "
            f"Quick Sort: {quick_elapsed:.8f} s."
        )

    # DESTINATION SEARCH

    def _build_search_tab(self):
        ttk.Label(
            self.search_tab,
            text="Search Destinations by Partial Name",
            font=("Arial", 17, "bold")
        ).pack(
            anchor="w",
            pady=(0, 12)
        )

        controls = ttk.Frame(self.search_tab)
        controls.pack(
            anchor="w",
            fill="x"
        )

        ttk.Label(
            controls,
            text="Destination name or part of name:"
        ).grid(
            row=0,
            column=0,
            padx=5,
            pady=8,
            sticky="w"
        )

        self.search_entry = ttk.Entry(
            controls,
            width=32
        )

        self.search_entry.grid(
            row=0,
            column=1,
            padx=5,
            pady=8
        )

        ttk.Label(
            controls,
            text="Algorithm:"
        ).grid(
            row=1,
            column=0,
            padx=5,
            pady=8,
            sticky="w"
        )

        self.search_algorithm_box = ttk.Combobox(
            controls,
            state="readonly",
            width=29,
            values=["Brute Force", "Rabin-Karp"]
        )

        self.search_algorithm_box.grid(
            row=1,
            column=1,
            padx=5,
            pady=8,
            sticky="w"
        )

        self.search_algorithm_box.current(0)

        ttk.Button(
            controls,
            text="Search",
            command=self._search_destinations
        ).grid(
            row=2,
            column=0,
            columnspan=2,
            padx=5,
            pady=10,
            sticky="w"
        )

        self.search_results = tk.Listbox(
            self.search_tab,
            height=13,
            font=("Arial", 11)
        )

        self.search_results.pack(
            fill="both",
            expand=True,
            pady=10
        )

        self.search_status = tk.StringVar(
            value="Search matches are case-insensitive."
        )

        ttk.Label(
            self.search_tab,
            textvariable=self.search_status
        ).pack(anchor="w")

    def _search_destinations(self):
        pattern = self.search_entry.get().strip()

        if not pattern:
            messagebox.showwarning(
                "Search text required",
                "Enter a full or partial destination name."
            )
            return

        algorithm = self.search_algorithm_box.get()

        started = time.perf_counter()

        if algorithm == "Rabin-Karp":
            matches = rabin_karp_search(
                self.graph.locations,
                pattern
            )
        else:
            matches = brute_force_search(
                self.graph.locations,
                pattern
            )

        elapsed = time.perf_counter() - started

        self.search_results.delete(0, "end")

        if matches:
            for match in matches:
                self.search_results.insert(
                    "end",
                    match
                )
        else:
            self.search_results.insert(
                "end",
                "No matching destinations found."
            )

        self.search_status.set(
            f"{algorithm}: {len(matches)} match(es) found "
            f"in {elapsed:.8f} seconds."
        )
