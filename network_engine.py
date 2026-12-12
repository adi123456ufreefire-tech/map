
"""Adjacency-list city graph and Dijkstra shortest-path implementation."""

from heapq import heappop, heappush
from math import inf


class CityGraph:
    VALID_WEIGHTS = {"distance", "time"}

    def __init__(self):
        self.adjacency_list = {}

    @property
    def locations(self):
        return list(self.adjacency_list.keys())

    def add_location(self, name):
        name = " ".join(str(name).split())

        if not name:
            raise ValueError("Location name cannot be empty.")

        existing = next(
            (place for place in self.adjacency_list
             if place.casefold() == name.casefold()),
            None
        )

        if existing:
            raise ValueError(f"Location '{existing}' already exists.")

        self.adjacency_list[name] = {}
        return name

    def add_road(self, source, destination, distance, travel_time):
        source = str(source).strip()
        destination = str(destination).strip()

        if source not in self.adjacency_list:
            raise ValueError(f"Unknown location: {source}")

        if destination not in self.adjacency_list:
            raise ValueError(f"Unknown location: {destination}")

        if source == destination:
            raise ValueError("A road must connect two different locations.")

        try:
            distance = float(distance)
            travel_time = float(travel_time)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "Distance and travel time must be numbers."
            ) from exc

        if distance <= 0 or travel_time <= 0:
            raise ValueError(
                "Distance and travel time must be greater than zero."
            )

        road_data = {
            "distance": distance,
            "time": travel_time
        }

        self.adjacency_list[source][destination] = road_data.copy()
        self.adjacency_list[destination][source] = road_data.copy()

    def shortest_path(self, start, end, weight="distance"):
        if weight not in self.VALID_WEIGHTS:
            raise ValueError("Weight must be 'distance' or 'time'.")

        if start not in self.adjacency_list:
            raise ValueError(f"Unknown starting location: {start}")

        if end not in self.adjacency_list:
            raise ValueError(f"Unknown destination: {end}")

        distances = {
            place: inf for place in self.adjacency_list
        }

        previous = {}
        distances[start] = 0.0

        priority_queue = [(0.0, start)]

        while priority_queue:
            current_cost, current = heappop(priority_queue)

            if current_cost > distances[current]:
                continue

            if current == end:
                break

            for neighbour, road in self.adjacency_list[current].items():
                new_cost = current_cost + road[weight]

                if new_cost < distances[neighbour]:
                    distances[neighbour] = new_cost
                    previous[neighbour] = current

                    heappush(
                        priority_queue,
                        (new_cost, neighbour)
                    )

        if distances[end] == inf:
            return None

        path = [end]

        while path[-1] != start:
            path.append(previous[path[-1]])

        path.reverse()

        total_distance = 0.0
        total_time = 0.0

        for index in range(len(path) - 1):
            road = self.adjacency_list[path[index]][path[index + 1]]

            total_distance += road["distance"]
            total_time += road["time"]

        return {
            "path": path,
            "distance": total_distance,
            "time": total_time,
            "stops": max(0, len(path) - 2),
            "optimized_by": weight
        }

    def get_unique_roads(self):
        roads = []

        for source, neighbours in self.adjacency_list.items():
            for destination, details in neighbours.items():

                if source < destination:
                    roads.append({
                        "source": source,
                        "destination": destination,
                        "distance": details["distance"],
                        "time": details["time"]
                    })

        return roads

    def to_dict(self):
        roads = [
            [
                road["source"],
                road["destination"],
                road["distance"],
                road["time"]
            ]
            for road in self.get_unique_roads()
        ]

        return {
            "locations": self.locations,
            "roads": roads
        }
