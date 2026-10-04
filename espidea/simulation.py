"""
Pure Simulation & Navigation Engine for Indoor Positioning
Standalone algorithmic module with zero GUI dependencies:
- Log-Distance Path Loss RSSI Signal Model with Wall Loss & Gaussian Noise
- Line Segment Wall Occlusion Intersection Testing
- Weighted Centroid Trilateration Position Estimator with EMA Smoothing
- 8-Direction A* Grid Pathfinding with Diagonal Corner-Cutting Prevention
"""

import math
import heapq
import random


def distance(p1, p2):
    """Euclidean distance between two 2D points (x, y)."""
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def ccw(A, B, C):
    """Tests counter-clockwise orientation of 3 points."""
    return (C[1] - A[1]) * (B[0] - A[0]) > (B[1] - A[1]) * (C[0] - A[0])


def segments_intersect(A, B, C, D):
    """
    Returns True if line segment AB intersects line segment CD.
    A=(x1, y1), B=(x2, y2), C=(x3, y3), D=(x4, y4)
    """
    return (ccw(A, C, D) != ccw(B, C, D)) and (ccw(A, B, C) != ccw(A, B, D))


def build_wall_segments(rooms, corridors=None):
    """
    Precomputes all 4 wall segments of every room and all sub-room partitions.
    Returns list of tuples: ((x1, y1), (x2, y2))
    """
    segments = []
    for r in rooms:
        x1, y1 = float(r.x), float(r.y)
        x2, y2 = float(r.x + r.width), float(r.y + r.height)

        # 4 room boundary edges
        segments.append(((x1, y1), (x2, y1)))  # South
        segments.append(((x2, y1), (x2, y2)))  # East
        segments.append(((x2, y2), (x1, y2)))  # North
        segments.append(((x1, y2), (x1, y1)))  # West

        # Sub-room partitions
        for sr in getattr(r, "sub_rooms", []):
            sx1, sy1 = float(sr.x), float(sr.y)
            sx2, sy2 = float(sr.x + sr.width), float(sr.y + sr.height)
            segments.append(((sx1, sy1), (sx2, sy1)))
            segments.append(((sx2, sy1), (sx2, sy2)))
            segments.append(((sx2, sy2), (sx1, sy2)))
            segments.append(((sx1, sy2), (sx1, sy1)))

    return segments


def count_wall_intersections(p_start, p_end, wall_segments):
    """
    Counts number of wall segments intersected by line segment from p_start to p_end.
    To avoid counting the beacon's own wall, p_end is offset 0.1m towards p_start.
    """
    d = distance(p_start, p_end)
    if d <= 0.15:
        target_end = p_start
    else:
        # Move target point 0.1m back from beacon towards phone
        ratio = max(0.0, (d - 0.1) / d)
        target_end = (
            p_start[0] + (p_end[0] - p_start[0]) * ratio,
            p_start[1] + (p_end[1] - p_start[1]) * ratio
        )

    count = 0
    for w_start, w_end in wall_segments:
        if segments_intersect(p_start, target_end, w_start, w_end):
            count += 1
    return count


def calculate_rssi(phone_pos, beacon_pos, wall_segments, n=2.5, sigma=3.0, wall_loss=4.0):
    """
    Computes simulated RSSI for a single BLE beacon:
    d = max(dist(phone, beacon), 0.5)
    rssi = -59 - 10*n*log10(d) - wall_loss*wall_count + gaussian_noise(0, sigma)
    Returns RSSI (float) or None if rssi <= -90 dBm.
    """
    d = max(distance(phone_pos, beacon_pos), 0.5)
    wall_cnt = count_wall_intersections(phone_pos, beacon_pos, wall_segments)
    noise = random.gauss(0, sigma) if sigma > 0 else 0.0

    rssi = -59.0 - (10.0 * n * math.log10(d)) - (wall_loss * wall_cnt) + noise
    if rssi <= -90.0:
        return None
    return rssi


def estimate_position(heard_beacons, prev_est=None, n=2.5, ema_alpha=0.35):
    """
    Estimates 2D user position from heard beacons using weighted centroid trilateration:
    - Sorts heard beacons by RSSI descending
    - Takes top 3 (or fewer)
    - Distance estimate: d_est = 10^((-59 - rssi) / (10*n))
    - Weight: w = 1 / (d_est^2 + 0.1)
    - Weighted centroid: (sum(w*x)/sum(w), sum(w*y)/sum(w))
    - Applies Exponential Moving Average (EMA) smoothing with prev_est
    """
    if not heard_beacons:
        return None

    # heard_beacons: list of dict/tuple: {"id": str, "x": float, "y": float, "rssi": float, "room_id": str}
    sorted_beacons = sorted(heard_beacons, key=lambda b: b["rssi"], reverse=True)[:3]

    total_weight = 0.0
    weighted_x = 0.0
    weighted_y = 0.0

    for b in sorted_beacons:
        rssi = b["rssi"]
        # d_est from log-distance model
        exponent = (-59.0 - rssi) / (10.0 * n)
        d_est = 10.0 ** exponent
        w = 1.0 / (d_est ** 2 + 0.1)

        weighted_x += b["x"] * w
        weighted_y += b["y"] * w
        total_weight += w

    if total_weight <= 0:
        return None

    raw_x = weighted_x / total_weight
    raw_y = weighted_y / total_weight

    if prev_est is None:
        return (raw_x, raw_y)

    # EMA Smoothing
    smoothed_x = prev_est[0] + ema_alpha * (raw_x - prev_est[0])
    smoothed_y = prev_est[1] + ema_alpha * (raw_y - prev_est[1])
    return (smoothed_x, smoothed_y)


# --- 1-Meter Grid & A* Pathfinding Engine ---

def build_walkable_grid(rooms, b_width=120.0, b_height=90.0, cell_size=1.0):
    """
    Constructs a 2D boolean grid (cols x rows) where True = walkable (corridor/open space),
    and False = blocked (inside a room rectangle).
    """
    cols = max(1, int(math.ceil(b_width / cell_size)))
    rows = max(1, int(math.ceil(b_height / cell_size)))

    # Start with all walkable
    grid = [[True for _ in range(rows)] for _ in range(cols)]

    for r in rooms:
        # If room is categorized as Corridor, it is walkable
        if getattr(r, "category", "") == "Corridor":
            continue

        min_c = max(0, int(math.floor(r.x / cell_size)))
        max_c = min(cols - 1, int(math.floor((r.x + r.width) / cell_size)))
        min_r = max(0, int(math.floor(r.y / cell_size)))
        max_r = min(rows - 1, int(math.floor((r.y + r.height) / cell_size)))

        for c in range(min_c, max_c + 1):
            for row in range(min_r, max_r + 1):
                # Check center of cell
                cx = (c + 0.5) * cell_size
                cy = (row + 0.5) * cell_size
                if r.x < cx < (r.x + r.width) and r.y < cy < (r.y + r.height):
                    grid[c][row] = False

    return {
        "grid": grid,
        "cols": cols,
        "rows": rows,
        "cell_size": cell_size,
        "b_width": b_width,
        "b_height": b_height
    }


def snap_to_free_cell(pt, grid_info, max_search_radius=60):
    """
    Snaps a world coordinate (x, y) to the nearest walkable cell center.
    Uses BFS expansion to quickly locate the closest free walkable cell.
    """
    grid = grid_info["grid"]
    cols = grid_info["cols"]
    rows = grid_info["rows"]
    cs = grid_info["cell_size"]

    c = int(math.floor(pt[0] / cs))
    r = int(math.floor(pt[1] / cs))
    c = max(0, min(cols - 1, c))
    r = max(0, min(rows - 1, r))

    if grid[c][r]:
        return ((c + 0.5) * cs, (r + 0.5) * cs), (c, r)

    # Fast BFS queue
    from collections import deque
    queue = deque([(c, r)])
    visited = {(c, r)}

    while queue:
        curr_c, curr_r = queue.popleft()
        if grid[curr_c][curr_r]:
            return ((curr_c + 0.5) * cs, (curr_r + 0.5) * cs), (curr_c, curr_r)

        if abs(curr_c - c) > max_search_radius or abs(curr_r - r) > max_search_radius:
            continue

        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            nc, nr = curr_c + dc, curr_r + dr
            if 0 <= nc < cols and 0 <= nr < rows and (nc, nr) not in visited:
                visited.add((nc, nr))
                queue.append((nc, nr))

    return ((c + 0.5) * cs, (r + 0.5) * cs), (c, r)


def astar(start_pt, goal_pt, grid_info):
    """
    8-Direction A* Pathfinding Algorithm with diagonal corner-cutting prevention and heapq.
    Returns: (path_points, total_length_meters) or ([], 0.0) if unreachable.
    """
    grid = grid_info["grid"]
    cols = grid_info["cols"]
    rows = grid_info["rows"]
    cs = grid_info["cell_size"]

    (start_world, start_cell) = snap_to_free_cell(start_pt, grid_info)
    (goal_world, goal_cell) = snap_to_free_cell(goal_pt, grid_info)

    sc, sr = start_cell
    gc, gr = goal_cell

    if sc == gc and sr == gr:
        return [start_pt, goal_pt], distance(start_pt, goal_pt)

    # 8-Neighbor offsets: (dc, dr, cost)
    SQRT2 = math.sqrt(2.0)
    neighbors = [
        (1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),  # Straight
        (1, 1, SQRT2), (1, -1, SQRT2), (-1, 1, SQRT2), (-1, -1, SQRT2)  # Diagonal
    ]

    open_set = []
    heapq.heappush(open_set, (0.0, 0.0, (sc, sr)))

    came_from = {}
    g_score = {(sc, sr): 0.0}

    def heuristic(c, r):
        # Euclidean distance
        return math.hypot(c - gc, r - gr)

    found = False

    while open_set:
        _, current_g, current = heapq.heappop(open_set)
        cc, cr = current

        if current == (gc, gr):
            found = True
            break

        if current_g > g_score.get(current, float("inf")):
            continue

        for dc, dr, move_cost in neighbors:
            nc = cc + dc
            nr = cr + dr

            if not (0 <= nc < cols and 0 <= nr < rows):
                continue
            if not grid[nc][nr]:
                continue

            # Prevent diagonal corner-cutting through blocked cells
            if dc != 0 and dr != 0:
                if not grid[cc + dc][cr] or not grid[cc][cr + dr]:
                    continue

            tentative_g = current_g + move_cost * cs
            if tentative_g < g_score.get((nc, nr), float("inf")):
                came_from[(nc, nr)] = current
                g_score[(nc, nr)] = tentative_g
                f_score = tentative_g + heuristic(nc, nr) * cs
                heapq.heappush(open_set, (f_score, tentative_g, (nc, nr)))

    if not found:
        return [], 0.0

    # Reconstruct path
    curr = (gc, gr)
    cell_path = [curr]
    while curr in came_from:
        curr = came_from[curr]
        cell_path.append(curr)
    cell_path.reverse()

    # Convert cell coordinates to world coordinates (in meters)
    world_path = [start_pt]
    for c, r in cell_path:
        world_path.append(((c + 0.5) * cs, (r + 0.5) * cs))
    world_path.append(goal_pt)

    # Compute total path distance
    total_len = 0.0
    for i in range(len(world_path) - 1):
        total_len += distance(world_path[i], world_path[i + 1])

    return world_path, round(total_len, 1)
