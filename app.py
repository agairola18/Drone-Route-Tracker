from flask import Flask, render_template, request
import networkx as nx
import matplotlib
matplotlib.use('Agg')

import matplotlib.pyplot as plt
import heapq
import os
import time
from itertools import permutations
from city_map import city_graph

# ---------------- APP ----------------

app = Flask(__name__, template_folder="templates")

# ---------------- CHARGING STATIONS ----------------

charging_stations = [

    node for node in city_graph

    if "Charging" in node
    or "Hospital" in node
    or "Hub" in node
]

# ---------------- GRAPH ----------------

G = nx.Graph()

for node, neighbors in city_graph.items():

    for neighbor, weight in neighbors.items():

        G.add_edge(node, neighbor, weight=weight)

# Better graph layout
pos = nx.spring_layout(
    G,
    seed=42,
    k=2
)

# ---------------- DIJKSTRA ----------------

def get_shortest_path(start, end, blocked):

    queue = [(0, start, [start])]
    visited = set()

    while queue:

        cost, current, path = heapq.heappop(queue)

        if current in blocked:
            continue

        if current in visited:
            continue

        visited.add(current)

        if current == end:
            return path, cost

        for neighbor, weight in city_graph.get(current, {}).items():

            if neighbor in blocked:
                continue

            if neighbor not in visited:

                heapq.heappush(
                    queue,
                    (
                        cost + weight,
                        neighbor,
                        path + [neighbor]
                    )
                )

    return None, None

# ---------------- BATTERY ----------------

def check_battery(cost, payload, battery):

    required = cost * payload

    return required <= battery, required

# ---------------- SINGLE ROUTE ----------------

def find_path_with_charging(
    start,
    end,
    blocked,
    payload,
    battery
):

    path, cost = get_shortest_path(
        start,
        end,
        blocked
    )

    if path is None:
        return None, None, "No Path", []

    safe, required = check_battery(
        cost,
        payload,
        battery
    )

    # Enough battery
    if safe:

        return (
            path,
            cost,
            "Safe",
            []
        )

    # Find charging station
    best_path = None
    best_cost = float('inf')
    best_station = None

    for station in charging_stations:

        if station in blocked:
            continue

        p1, c1 = get_shortest_path(
            start,
            station,
            blocked
        )

        p2, c2 = get_shortest_path(
            station,
            end,
            blocked
        )

        if p1 and p2:

            total = c1 + c2

            if total < best_cost:

                best_cost = total

                best_path = p1 + p2[1:]

                best_station = station

    if best_path:

        return (
            best_path,
            best_cost,
            "Charging Required",
            [best_station]
        )

    return None, None, "Unsafe", []

# ---------------- TSP ----------------

def tsp_with_battery(
    start,
    deliveries,
    blocked,
    payload,
    battery
):

    min_cost = float('inf')

    best_path = None

    best_stops = []

    for order in permutations(deliveries):

        current = start

        total_cost = 0

        full_path = [start]

        stops = []

        valid = True

        for point in order:

            path, cost, _, cs = find_path_with_charging(
                current,
                point,
                blocked,
                payload,
                battery
            )

            if path is None:

                valid = False

                break

            total_cost += cost

            full_path += path[1:]

            stops += cs

            current = point

        if valid and total_cost < min_cost:

            min_cost = total_cost

            best_path = full_path

            best_stops = stops

    if best_path:

        return (
            best_path,
            min_cost,
            "TSP Optimized",
            best_stops
        )

    return None, None, "No Valid Route", []

# ---------------- GRAPH IMAGE ----------------

def generate_graph(path, blocked, status):

    plt.figure(figsize=(13, 9))

    # Draw edges
    nx.draw_networkx_edges(
        G,
        pos,
        edge_color='gray',
        width=2
    )

    # Normal nodes
    normal_nodes = [

        node for node in G.nodes()

        if node not in charging_stations
    ]

    nx.draw_networkx_nodes(
        G,
        pos,
        nodelist=normal_nodes,
        node_color='skyblue',
        node_size=3000
    )

    # Charging stations
    nx.draw_networkx_nodes(
        G,
        pos,
        nodelist=charging_stations,
        node_color='orange',
        node_size=3500
    )

    # Labels
    nx.draw_networkx_labels(
        G,
        pos,
        font_size=10,
        font_weight='bold'
    )

    # Blocked nodes
    if blocked:

        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=blocked,
            node_color='black',
            node_size=3500
        )

    # Path color
    if status == "Safe":

        path_color = "green"

    elif "Charging" in status:

        path_color = "red"

    else:

        path_color = "yellow"

    # Draw route
    if path:

        edges = list(zip(path, path[1:]))

        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=edges,
            edge_color=path_color,
            width=6
        )

        nx.draw_networkx_nodes(
            G,
            pos,
            nodelist=path,
            node_color=path_color,
            node_size=3500
        )

    # ---------------- SAVE IMAGE ----------------

    save_folder = "static"

    # Make static folder if not exists
    if not os.path.exists(save_folder):

        os.makedirs(save_folder)

    # Image filename
    filename = f"graph_{int(time.time())}.png"

    # Full path
    full_path = os.path.join(save_folder, filename)

    # Save image
    plt.axis('off')

    plt.savefig(
        full_path,
        bbox_inches='tight'
    )

    plt.close()

    # Return filename only
    return filename

# ---------------- MAIN ROUTE ----------------

@app.route("/", methods=["GET", "POST"])

def index():

    path = None
    cost = None
    image = None
    status = None
    mode = None
    stops = []

    if request.method == "POST":

        start = request.form.get("start")

        end = request.form.get("end")

        blocked = request.form.getlist("blocked")

        deliveries = request.form.getlist("deliveries")

        payload = float(
            request.form.get("payload")
        )

        battery = float(
            request.form.get("battery")
        )

        # TSP
        if deliveries:

            path, cost, status, stops = tsp_with_battery(
                start,
                deliveries,
                blocked,
                payload,
                battery
            )

            mode = "TSP + Battery"

        # Single route
        else:

            path, cost, status, stops = find_path_with_charging(
                start,
                end,
                blocked,
                payload,
                battery
            )

            mode = "Single Route"

        # Generate graph
        if path:

            image = generate_graph(
                path,
                blocked,
                status
            )

    return render_template(

        "index.html",

        locations=list(city_graph.keys()),

        path=path,

        cost=cost,

        image=image,

        status=status,

        mode=mode,

        stops=stops
    )

# ---------------- RUN APP ----------------

if __name__ == "__main__":

    app.run(debug=True)