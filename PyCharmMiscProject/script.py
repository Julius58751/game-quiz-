from pathlib import Path
from collections import deque
import random
import tkinter as tk


APP_DIR = Path(__file__).resolve().parent
CAT_IMAGE = APP_DIR / "bengal_cat.png"

WHITE = "#ffffff"
INK = "#181818"
MUTED = "#6f6f6f"
BORDER = "#d8d8d8"
RED = "#df3b3b"
BLUE = "#2f80ed"
GREEN = "#52b788"
SKY = "#dff3ff"
YELLOW = "#ffd166"
OCEAN = "#7bd7f2"
DEEP_OCEAN = "#1d77b7"
SEAWEED = "#1f8f5f"
CORAL = "#ff6f61"
CORAL_DARK = "#d9475c"

WINDOW_WIDTH = 640
WINDOW_HEIGHT = 540

NOSE_X = 190
NOSE_Y = 202
NOSE_RADIUS = 36

GAME_WIDTH = 600
GAME_HEIGHT = 420
GROUND_Y = 360
CUBE_SIZE = 28
SPIKE = (430, GROUND_Y, 465, 295, 500, GROUND_Y)

BIRD_SIZE = 24
BIRD_X = 120
PIPE_WIDTH = 60
PIPE_GAP = 220
FLAPPY_TARGET = 3
FLAPPY_SPEED = 2.1
FLAPPY_GRAVITY = 0.3
FLAPPY_FLAP = -6.8

MAZE_COLS = 35
MAZE_ROWS = 35
MAZE_CELL = 24
MAZE_START = (1, 1)
MAZE_GOAL = (17, 17)
MAZE_PLAYER_SIZE = 12
MAZE_SPEED = 4.0


root = tk.Tk()
root.title("Cat Spawner")
root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
root.minsize(420, 460)
root.configure(bg=WHITE)

cat_photo = tk.PhotoImage(file=CAT_IMAGE).subsample(2, 2)
text_var = tk.StringVar()
pressed_keys: set[str] = set()
active_after_id: str | None = None

cube_game = {
    "canvas": None,
    "cube": None,
    "x": 80.0,
    "y": GROUND_Y - CUBE_SIZE,
    "vy": 0.0,
}

flappy_game = {
    "canvas": None,
    "bird": None,
    "bird_y": 190.0,
    "bird_vy": 0.0,
    "pipes": [],
    "clouds": [],
    "passed": 0,
    "started": False,
    "start_text": None,
}

maze_game = {
    "canvas": None,
    "grid": [],
    "player": None,
    "position": MAZE_START,
    "player_x": 0.0,
    "player_y": 0.0,
    "camera_x": 0.0,
    "camera_y": 0.0,
}


def cancel_active_loop() -> None:
    global active_after_id
    if active_after_id is not None:
        try:
            root.after_cancel(active_after_id)
        except tk.TclError:
            pass
        active_after_id = None


def clear_screen() -> None:
    cancel_active_loop()
    root.unbind("<KeyPress>")
    root.unbind("<KeyRelease>")
    for child in root.winfo_children():
        child.destroy()
    pressed_keys.clear()
    root.configure(bg=WHITE, padx=28, pady=28)


def make_text_bar(parent: tk.Widget, submit_callback) -> tk.Entry:
    input_frame = tk.Frame(parent, bg=WHITE, highlightbackground=BORDER, highlightthickness=1)
    input_frame.pack(fill="x")

    entry = tk.Entry(
        input_frame,
        textvariable=text_var,
        bg=WHITE,
        fg=INK,
        relief="flat",
        borderwidth=0,
        insertbackground=INK,
        font=("Segoe UI", 15),
    )
    entry.pack(fill="x", ipady=12, padx=14)
    entry.bind("<Return>", submit_callback)
    entry.focus_set()
    return entry


def show_menu() -> None:
    clear_screen()
    text_var.set("")

    tk.Label(
        root,
        text="Type something",
        bg=WHITE,
        fg=INK,
        font=("Segoe UI", 18, "bold"),
    ).pack(anchor="w", pady=(0, 10))

    tk.Label(
        root,
        text="(a domestic animal)",
        bg=WHITE,
        fg=MUTED,
        font=("Segoe UI", 11),
    ).pack(anchor="w", pady=(0, 14))

    make_text_bar(root, handle_menu_enter)


def handle_menu_enter(event: tk.Event | None = None) -> None:
    if text_var.get().strip().lower() == "cat":
        show_cat()
    else:
        show_menu()


def show_cat() -> None:
    clear_screen()

    cat_label = tk.Label(root, image=cat_photo, bg=WHITE, cursor="hand2")
    cat_label.image = cat_photo
    cat_label.pack(expand=True)
    cat_label.bind("<Button-1>", handle_cat_click)


def handle_cat_click(event: tk.Event) -> None:
    dx = event.x - NOSE_X
    dy = event.y - NOSE_Y
    if dx * dx + dy * dy <= NOSE_RADIUS * NOSE_RADIUS:
        show_cube_game()


def show_cube_game() -> None:
    clear_screen()
    root.configure(bg=WHITE, padx=20, pady=20)
    cube_game.update(
        {
            "x": 80.0,
            "y": GROUND_Y - CUBE_SIZE,
            "vy": 0.0,
        }
    )

    canvas = tk.Canvas(
        root,
        width=GAME_WIDTH,
        height=GAME_HEIGHT,
        bg=WHITE,
        highlightthickness=1,
        highlightbackground=BORDER,
    )
    canvas.pack(expand=True)
    cube_game["canvas"] = canvas

    canvas.create_line(0, GROUND_Y, GAME_WIDTH, GROUND_Y, fill=INK, width=2)
    canvas.create_polygon(*SPIKE, fill=RED, outline=INK, width=2)
    cube_game["cube"] = canvas.create_rectangle(
        cube_game["x"],
        cube_game["y"],
        cube_game["x"] + CUBE_SIZE,
        cube_game["y"] + CUBE_SIZE,
        fill=BLUE,
        outline=INK,
        width=2,
    )

    root.bind("<KeyPress>", cube_key_down)
    root.bind("<KeyRelease>", key_up)
    root.focus_set()
    cube_tick()


def cube_key_down(event: tk.Event) -> None:
    pressed_keys.add(event.keysym)
    if event.keysym == "space" and cube_game["y"] >= GROUND_Y - CUBE_SIZE:
        cube_game["vy"] = -14.0


def key_up(event: tk.Event) -> None:
    pressed_keys.discard(event.keysym)


def cube_tick() -> None:
    global active_after_id
    active_after_id = None
    canvas = cube_game["canvas"]
    if canvas is None:
        return

    if "Left" in pressed_keys:
        cube_game["x"] -= 5
    if "Right" in pressed_keys:
        cube_game["x"] += 5

    cube_game["vy"] += 0.75
    cube_game["y"] += cube_game["vy"]

    if cube_game["y"] >= GROUND_Y - CUBE_SIZE:
        cube_game["y"] = GROUND_Y - CUBE_SIZE
        cube_game["vy"] = 0.0

    cube_game["x"] = max(0, min(GAME_WIDTH - CUBE_SIZE, cube_game["x"]))
    canvas.coords(
        cube_game["cube"],
        cube_game["x"],
        cube_game["y"],
        cube_game["x"] + CUBE_SIZE,
        cube_game["y"] + CUBE_SIZE,
    )

    if cube_hits_spike():
        show_menu()
        return

    if cube_game["x"] >= GAME_WIDTH - CUBE_SIZE:
        show_question_menu()
        return

    active_after_id = root.after(16, cube_tick)


def cube_hits_spike() -> bool:
    left = cube_game["x"]
    top = cube_game["y"]
    right = left + CUBE_SIZE
    bottom = top + CUBE_SIZE
    spike_left = min(SPIKE[0], SPIKE[2], SPIKE[4])
    spike_right = max(SPIKE[0], SPIKE[2], SPIKE[4])
    spike_top = min(SPIKE[1], SPIKE[3], SPIKE[5])

    return right > spike_left and left < spike_right and bottom > spike_top and top < GROUND_Y


def show_question_menu() -> None:
    clear_screen()
    text_var.set("")

    tk.Label(
        root,
        text="Who is the biggest whale of this planet?",
        bg=WHITE,
        fg=INK,
        font=("Segoe UI", 17, "bold"),
        wraplength=560,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))

    make_text_bar(root, handle_question_enter)


def handle_question_enter(event: tk.Event | None = None) -> None:
    if text_var.get().strip().lower() == "arthur":
        show_flappy_game()
    else:
        show_question_menu()


def show_flappy_game() -> None:
    clear_screen()
    root.configure(bg=WHITE, padx=20, pady=20)

    canvas = tk.Canvas(
        root,
        width=GAME_WIDTH,
        height=GAME_HEIGHT,
        bg=OCEAN,
        highlightthickness=1,
        highlightbackground=BORDER,
    )
    canvas.pack(expand=True)
    flappy_game.update(
        {
            "canvas": canvas,
            "bird_y": 190.0,
            "bird_vy": 0.0,
            "pipes": [],
            "clouds": [],
            "passed": 0,
            "started": False,
            "start_text": None,
        }
    )

    canvas.create_rectangle(0, GAME_HEIGHT - 54, GAME_WIDTH, GAME_HEIGHT, fill=DEEP_OCEAN, outline="")
    for x, y in ((80, 70), (310, 110), (520, 55)):
        cloud = canvas.create_oval(x, y, x + 74, y + 26, fill=WHITE, outline="")
        flappy_game["clouds"].append(cloud)

    pipe_layout = [(520, 95), (840, 70), (1160, 125)]
    for x, gap_y in pipe_layout:
        tag = f"ocean_obstacle_{len(flappy_game['pipes'])}"
        draw_ocean_obstacle(canvas, x, gap_y, tag)
        flappy_game["pipes"].append(
            {"x": x, "gap_y": gap_y, "tag": tag, "counted": False}
        )

    flappy_game["bird"] = canvas.create_text(
        BIRD_X + BIRD_SIZE / 2,
        flappy_game["bird_y"] + BIRD_SIZE / 2,
        text="🐋",
        fill=BLUE,
        font=("Segoe UI Emoji", 24),
    )
    flappy_game["start_text"] = canvas.create_text(
        GAME_WIDTH / 2,
        GAME_HEIGHT / 2,
        text="Press Space",
        fill=INK,
        font=("Segoe UI", 24, "bold"),
    )

    root.bind("<KeyPress>", flappy_key_down)
    root.focus_set()


def draw_ocean_obstacle(canvas: tk.Canvas, x: float, gap_y: float, tag: str) -> None:
    for offset in (8, 24, 40, 54):
        blade_x = x + offset
        canvas.create_line(
            blade_x,
            0,
            blade_x - 12,
            gap_y * 0.35,
            blade_x + 10,
            gap_y * 0.7,
            blade_x,
            gap_y,
            fill=SEAWEED,
            width=7,
            smooth=True,
            tags=tag,
        )

    base_y = gap_y + PIPE_GAP
    canvas.create_arc(
        x - 5,
        base_y - 10,
        x + PIPE_WIDTH + 5,
        base_y + 38,
        start=0,
        extent=180,
        fill=CORAL,
        outline=CORAL_DARK,
        width=2,
        tags=tag,
    )
    for offset, height in ((12, 86), (28, 118), (44, 96)):
        branch_x = x + offset
        canvas.create_line(
            branch_x,
            GAME_HEIGHT,
            branch_x,
            GAME_HEIGHT - height,
            fill=CORAL_DARK,
            width=8,
            tags=tag,
        )
        canvas.create_line(
            branch_x,
            GAME_HEIGHT - height + 34,
            branch_x - 15,
            GAME_HEIGHT - height + 10,
            fill=CORAL,
            width=7,
            tags=tag,
        )
        canvas.create_line(
            branch_x,
            GAME_HEIGHT - height + 48,
            branch_x + 16,
            GAME_HEIGHT - height + 20,
            fill=CORAL,
            width=7,
            tags=tag,
        )


def flappy_key_down(event: tk.Event) -> None:
    if event.keysym == "space":
        flappy_game["bird_vy"] = FLAPPY_FLAP
        if not flappy_game["started"]:
            flappy_game["started"] = True
            canvas = flappy_game["canvas"]
            if canvas is not None and flappy_game["start_text"] is not None:
                canvas.delete(flappy_game["start_text"])
                flappy_game["start_text"] = None
            flappy_tick()


def flappy_tick() -> None:
    global active_after_id
    active_after_id = None
    canvas = flappy_game["canvas"]
    if canvas is None:
        return

    flappy_game["bird_vy"] += FLAPPY_GRAVITY
    flappy_game["bird_y"] += flappy_game["bird_vy"]
    canvas.coords(
        flappy_game["bird"],
        BIRD_X + BIRD_SIZE / 2,
        flappy_game["bird_y"] + BIRD_SIZE / 2,
    )

    for cloud in flappy_game["clouds"]:
        canvas.move(cloud, -1.2, 0)
        left, _top, right, _bottom = canvas.coords(cloud)
        if right < 0:
            canvas.move(cloud, GAME_WIDTH + 90, 0)

    for pipe in flappy_game["pipes"]:
        pipe["x"] -= FLAPPY_SPEED
        x = pipe["x"]
        canvas.move(pipe["tag"], -FLAPPY_SPEED, 0)

        if not pipe["counted"] and x + PIPE_WIDTH < BIRD_X:
            pipe["counted"] = True
            flappy_game["passed"] += 1

    if flappy_game["passed"] >= FLAPPY_TARGET:
        show_labyrinth_game()
        return

    if flappy_hits_obstacle():
        show_flappy_game()
        return

    active_after_id = root.after(16, flappy_tick)


def flappy_hits_obstacle() -> bool:
    bird_left = BIRD_X
    bird_top = flappy_game["bird_y"]
    bird_right = BIRD_X + BIRD_SIZE
    bird_bottom = bird_top + BIRD_SIZE

    if bird_top <= 0 or bird_bottom >= GAME_HEIGHT:
        return True

    for pipe in flappy_game["pipes"]:
        x = pipe["x"]
        gap_y = pipe["gap_y"]
        pipe_left = x
        pipe_right = x + PIPE_WIDTH
        inside_pipe_x = bird_right > pipe_left and bird_left < pipe_right
        hits_top = bird_top < gap_y
        hits_bottom = bird_bottom > gap_y + PIPE_GAP
        if inside_pipe_x and (hits_top or hits_bottom):
            return True

    return False


def make_maze() -> list[list[str]]:
    grid = [["#" for _col in range(MAZE_COLS)] for _row in range(MAZE_ROWS)]
    rng = random.Random(54)
    stack = [MAZE_GOAL]
    grid[MAZE_GOAL[1]][MAZE_GOAL[0]] = "."

    while stack:
        col, row = stack[-1]
        neighbors = []
        for dc, dr in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            next_col = col + dc
            next_row = row + dr
            if 1 <= next_col < MAZE_COLS - 1 and 1 <= next_row < MAZE_ROWS - 1:
                if grid[next_row][next_col] == "#":
                    neighbors.append((next_col, next_row, dc, dr))

        if not neighbors:
            stack.pop()
            continue

        next_col, next_row, dc, dr = rng.choice(neighbors)
        grid[row + dr // 2][col + dc // 2] = "."
        grid[next_row][next_col] = "."
        stack.append((next_col, next_row))

    grid[MAZE_GOAL[1]][MAZE_GOAL[0]] = "."
    return grid


def find_hard_maze_start(grid: list[list[str]]) -> tuple[int, int]:
    distances = {MAZE_GOAL: 0}
    queue = deque([MAZE_GOAL])
    farthest = MAZE_GOAL

    while queue:
        col, row = queue.popleft()
        distance = distances[(col, row)]
        if col % 2 == 1 and row % 2 == 1 and distance > distances[farthest]:
            farthest = (col, row)

        for dc, dr in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            next_col = col + dc
            next_row = row + dr
            if not (0 <= next_col < MAZE_COLS and 0 <= next_row < MAZE_ROWS):
                continue
            if grid[next_row][next_col] == "#":
                continue
            if (next_col, next_row) in distances:
                continue

            distances[(next_col, next_row)] = distance + 1
            queue.append((next_col, next_row))

    return farthest


def show_labyrinth_game() -> None:
    clear_screen()
    root.configure(bg=WHITE, padx=20, pady=20)

    canvas = tk.Canvas(
        root,
        width=GAME_WIDTH,
        height=GAME_HEIGHT,
        bg=WHITE,
        highlightthickness=1,
        highlightbackground=BORDER,
    )
    canvas.pack(expand=True)

    grid = make_maze()
    start = find_hard_maze_start(grid)
    player_x = start[0] * MAZE_CELL + MAZE_CELL / 2
    player_y = start[1] * MAZE_CELL + MAZE_CELL / 2
    maze_game.update(
        {
            "canvas": canvas,
            "grid": grid,
            "position": start,
            "player_x": player_x,
            "player_y": player_y,
            "camera_x": 0.0,
            "camera_y": 0.0,
        }
    )

    draw_maze_scene()

    root.bind("<KeyPress>", maze_key_down)
    root.bind("<KeyRelease>", key_up)
    root.focus_set()
    maze_tick()


def maze_key_down(event: tk.Event) -> None:
    if event.keysym in {"Left", "Right", "Up", "Down"}:
        pressed_keys.add(event.keysym)


def maze_tick() -> None:
    global active_after_id
    active_after_id = None
    canvas = maze_game["canvas"]
    if canvas is None:
        return

    dx = 0.0
    dy = 0.0
    if "Left" in pressed_keys:
        dx += MAZE_SPEED
    if "Right" in pressed_keys:
        dx -= MAZE_SPEED
    if "Up" in pressed_keys:
        dy += MAZE_SPEED
    if "Down" in pressed_keys:
        dy -= MAZE_SPEED

    if dx and dy:
        dx *= 0.707
        dy *= 0.707

    try_move_maze_player(dx, 0)
    try_move_maze_player(0, dy)
    update_maze_cell_position()
    draw_maze_scene()

    if maze_reached_goal():
        show_win_screen()
        return

    active_after_id = root.after(16, maze_tick)


def try_move_maze_player(dx: float, dy: float) -> None:
    if not dx and not dy:
        return

    next_x = maze_game["player_x"] + dx
    next_y = maze_game["player_y"] + dy
    if maze_player_can_stand_at(next_x, next_y):
        maze_game["player_x"] = next_x
        maze_game["player_y"] = next_y


def maze_player_can_stand_at(x: float, y: float) -> bool:
    half = MAZE_PLAYER_SIZE / 2
    points = (
        (x - half, y - half),
        (x + half, y - half),
        (x - half, y + half),
        (x + half, y + half),
    )
    grid = maze_game["grid"]

    for point_x, point_y in points:
        col = int(point_x // MAZE_CELL)
        row = int(point_y // MAZE_CELL)
        if not (0 <= col < MAZE_COLS and 0 <= row < MAZE_ROWS):
            return False
        if grid[row][col] == "#":
            return False

    return True


def update_maze_cell_position() -> None:
    maze_game["position"] = (
        int(maze_game["player_x"] // MAZE_CELL),
        int(maze_game["player_y"] // MAZE_CELL),
    )


def maze_reached_goal() -> bool:
    goal_x = MAZE_GOAL[0] * MAZE_CELL + MAZE_CELL / 2
    goal_y = MAZE_GOAL[1] * MAZE_CELL + MAZE_CELL / 2
    return (
        abs(maze_game["player_x"] - goal_x) < MAZE_CELL / 2
        and abs(maze_game["player_y"] - goal_y) < MAZE_CELL / 2
    )


def draw_maze_scene() -> None:
    canvas = maze_game["canvas"]
    if canvas is None:
        return

    canvas.delete("maze")
    world_width = MAZE_COLS * MAZE_CELL
    world_height = MAZE_ROWS * MAZE_CELL
    player_center_x = maze_game["player_x"]
    player_center_y = maze_game["player_y"]

    camera_x = max(0, min(world_width - GAME_WIDTH, player_center_x - GAME_WIDTH / 2))
    camera_y = max(0, min(world_height - GAME_HEIGHT, player_center_y - GAME_HEIGHT / 2))
    maze_game["camera_x"] = camera_x
    maze_game["camera_y"] = camera_y

    first_col = max(0, int(camera_x // MAZE_CELL) - 1)
    last_col = min(MAZE_COLS, int((camera_x + GAME_WIDTH) // MAZE_CELL) + 2)
    first_row = max(0, int(camera_y // MAZE_CELL) - 1)
    last_row = min(MAZE_ROWS, int((camera_y + GAME_HEIGHT) // MAZE_CELL) + 2)
    grid = maze_game["grid"]

    for draw_row in range(first_row, last_row):
        for draw_col in range(first_col, last_col):
            screen_x = draw_col * MAZE_CELL - camera_x
            screen_y = draw_row * MAZE_CELL - camera_y
            if grid[draw_row][draw_col] == "#":
                canvas.create_rectangle(
                    screen_x,
                    screen_y,
                    screen_x + MAZE_CELL,
                    screen_y + MAZE_CELL,
                    fill=INK,
                    outline=INK,
                    tags="maze",
                )

    goal_x = MAZE_GOAL[0] * MAZE_CELL - camera_x
    goal_y = MAZE_GOAL[1] * MAZE_CELL - camera_y
    if -MAZE_CELL <= goal_x <= GAME_WIDTH and -MAZE_CELL <= goal_y <= GAME_HEIGHT:
        canvas.create_text(
            goal_x + MAZE_CELL / 2,
            goal_y + MAZE_CELL / 2,
            text="🍔",
            fill=GREEN,
            font=("Segoe UI Emoji", 15),
            tags="maze",
        )

    player_x = maze_game["player_x"] - camera_x
    player_y = maze_game["player_y"] - camera_y
    canvas.create_text(
        player_x,
        player_y,
        text="🐋",
        fill=BLUE,
        font=("Segoe UI Emoji", 15),
        tags="maze",
    )


def show_win_screen() -> None:
    clear_screen()
    root.configure(bg=WHITE, padx=34, pady=34)

    frame = tk.Frame(root, bg=WHITE)
    frame.pack(expand=True)

    tk.Label(
        frame,
        text="👑",
        bg=BLUE,
        fg=INK,
        font=("Segoe UI Emoji", 72),
    ).pack(pady=(0, 8))

    tk.Label(
        frame,
        text="YOU WIN",
        bg=WHITE,
        fg=INK,
        font=("Segoe UI", 36, "bold"),
    ).pack()

    tk.Label(
        frame,
        text="Crowned labyrinth champion",
        bg=WHITE,
        fg=MUTED,
        font=("Segoe UI", 14),
    ).pack(pady=(10, 0))


show_menu()
root.mainloop()
