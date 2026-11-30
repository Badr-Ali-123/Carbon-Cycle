import random
import sys
import pygame

# --- Configuration ---
TILE_SIZE = 32
FPS = 60
HUD_HEIGHT = 76

# Colors
BLACK = (12, 16, 24)
NAVY_WALL = (24, 68, 128)
WALL_HIGHLIGHT = (66, 135, 245)
WHITE = (240, 245, 250)
YELLOW = (250, 204, 21)
GREEN_SINK = (34, 197, 94)
CYAN_STABILIZED = (56, 189, 248)
RED_FOSSIL = (239, 68, 68)
ORANGE_FIRE = (249, 115, 22)
PURPLE_DEFOREST = (168, 85, 247)
TEXT_MUTED = (165, 180, 203)
PANEL_BG = (20, 28, 44)
PANEL_BORDER = (96, 165, 250)

# Legend:
# '#' = Maze wall
# '.' = Atmospheric CO2 pellet
# 'o' = Carbon Sink power pellet (Photosynthesis / Ocean Absorption)
# ' ' = Empty path
# 'P' = Player start (Carbon Atom)
# 'H' = Hazard start
MAZE_LAYOUT = [
    "#####################",
    "#o........#........o#",
    "#.###.###.#.###.###.#",
    "#...................#",
    "#.###.#.#####.#.###.#",
    "#.....#...#...#.....#",
    "#####.### # ###.#####",
    "    #.#   H   #.#    ",
    "#####.# ## ## #.#####",
    "   ...  #   #  ...   ",
    "#####.# ##### #.#####",
    "    #.#   P   #.#    ",
    "#####.#.#####.#.#####",
    "#.........#.........#",
    "#.###.###.#.###.###.#",
    "#o..#.....#.....#..o#",
    "###.#.#.#####.#.#.###",
    "#.....#...#...#.....#",
    "#.#######.#.#######.#",
    "#...................#",
    "#####################",
]

ROWS = len(MAZE_LAYOUT)
COLS = len(MAZE_LAYOUT[0])
WIDTH = COLS * TILE_SIZE
HEIGHT = ROWS * TILE_SIZE + HUD_HEIGHT

SCIENCE_FACTS = [
    "Photosynthesis: Plants absorb CO2 and sunlight to make glucose.",
    "Respiration & Decomposition: Organisms and microbes return carbon to air and soil.",
    "Ocean Sink: Surface waters dissolve CO2; marine life uses carbon for shells.",
    "Fossil Fuels: Burning coal, oil, and gas releases long-stored carbon rapidly.",
    "Deforestation: Clearing forests reduces CO2 uptake and releases stored biomass carbon.",
]

QUIZ_QUESTIONS = [
    {
        "question": "Which process removes CO2 from the atmosphere using sunlight?",
        "options": ["Respiration", "Photosynthesis", "Combustion", "Decomposition"],
        "answer": 1,
    },
    {
        "question": "What gas is released when organisms respire or fossil fuels burn?",
        "options": ["Nitrogen", "Neon", "Carbon dioxide", "Hydrogen"],
        "answer": 2,
    },
    {
        "question": "How do oceans act as a major carbon sink?",
        "options": [
            "By turning CO2 into rock in seconds",
            "By dissolving CO2 and supporting shell-building life",
            "By blocking sunlight from land plants",
            "By trapping methane in clouds",
        ],
        "answer": 1,
    },
    {
        "question": "Why does large-scale deforestation affect the carbon cycle?",
        "options": [
            "It increases plant CO2 absorption",
            "It stops ocean currents",
            "It lowers CO2 uptake and releases stored carbon",
            "It creates new coal deposits quickly",
        ],
        "answer": 2,
    },
    {
        "question": "Where is carbon stored for millions of years before extraction?",
        "options": [
            "Fossil fuels (coal, oil, gas)",
            "Upper troposphere winds",
            "Surface dew drops",
            "Soil humus only",
        ],
        "answer": 0,
    },
]


class Hazard:
    def __init__(self, grid_x: int, grid_y: int, name: str, color: tuple[int, int, int], speed: float = 2.0):
        self.start_x = grid_x
        self.start_y = grid_y
        self.name = name
        self.color = color
        self.speed = speed
        self.reset()

    def reset(self) -> None:
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.dx = 0.0
        self.dy = 0.0
        self.stabilized = False

    def is_centered(self) -> bool:
        return abs(self.x - round(self.x)) < 0.08 and abs(self.y - round(self.y)) < 0.08

    def step(self, walls: set[tuple[int, int]], stabilized_timer: float) -> None:
        self.stabilized = stabilized_timer > 0
        move_speed = (self.speed * 0.65 if self.stabilized else self.speed) / FPS

        if self.is_centered():
            gx = round(self.x)
            gy = round(self.y)
            self.x = float(gx)
            self.y = float(gy)

            possible_dirs = []
            for dir_x, dir_y in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                nx = gx + dir_x
                ny = gy + dir_y
                if ny == 9 and (nx < 0 or nx >= COLS):
                    possible_dirs.append((dir_x, dir_y))
                elif 0 <= nx < COLS and 0 <= ny < ROWS and (nx, ny) not in walls:
                    possible_dirs.append((dir_x, dir_y))

            reverse = (-self.dx, -self.dy)
            non_reverse = [d for d in possible_dirs if d != reverse]
            choices = non_reverse if non_reverse else possible_dirs

            if choices:
                self.dx, self.dy = random.choice(choices)

        self.x += self.dx * move_speed
        self.y += self.dy * move_speed

        if self.x < -0.5:
            self.x = COLS - 0.5
        elif self.x > COLS - 0.5:
            self.x = -0.5

    def draw(self, surface: pygame.Surface) -> None:
        cx = int((self.x + 0.5) * TILE_SIZE)
        cy = int((self.y + 0.5) * TILE_SIZE) + HUD_HEIGHT
        radius = TILE_SIZE // 2 - 4
        body_color = CYAN_STABILIZED if self.stabilized else self.color

        pygame.draw.circle(surface, body_color, (cx, cy), radius)
        pygame.draw.rect(
            surface,
            body_color,
            pygame.Rect(cx - radius, cy, radius * 2, radius),
        )

        for eye_offset in (-4, 4):
            pygame.draw.circle(surface, WHITE, (cx + eye_offset, cy - 2), 3)
            pygame.draw.circle(surface, BLACK, (cx + eye_offset, cy - 2), 1)


def parse_level() -> tuple[
    set[tuple[int, int]],
    set[tuple[int, int]],
    set[tuple[int, int]],
    tuple[int, int],
    list[Hazard],
]:
    walls: set[tuple[int, int]] = set()
    pellets: set[tuple[int, int]] = set()
    power_pellets: set[tuple[int, int]] = set()
    player_start = (10, 11)
    hazard_spawns: list[tuple[int, int]] = []

    for r, row in enumerate(MAZE_LAYOUT):
        for c, ch in enumerate(row):
            if ch == "#":
                walls.add((c, r))
            elif ch == ".":
                pellets.add((c, r))
            elif ch == "o":
                power_pellets.add((c, r))
            elif ch == "P":
                player_start = (c, r)
            elif ch == "H":
                hazard_spawns.append((c, r))

    hazard_specs = [
        ("Fossil Fuel", RED_FOSSIL, 2.2),
        ("Deforestation", PURPLE_DEFOREST, 2.0),
        ("Wildfire", ORANGE_FIRE, 2.4),
    ]
    hazards: list[Hazard] = []
    for idx, (hx, hy) in enumerate(hazard_spawns):
        name, color, spd = hazard_specs[idx % len(hazard_specs)]
        hazards.append(Hazard(hx, hy, name, color, spd))

    return walls, pellets, power_pellets, player_start, hazards


def can_move(gx: int, gy: int, walls: set[tuple[int, int]]) -> bool:
    if gy == 9 and (gx < 0 or gx >= COLS):
        return True
    return 0 <= gx < COLS and 0 <= gy < ROWS and (gx, gy) not in walls


def draw_quiz_modal(
    surface: pygame.Surface,
    question_data: dict,
    option_rects: list[pygame.Rect],
    font_title: pygame.font.Font,
    font_q: pygame.font.Font,
    font_opt: pygame.font.Font,
    font_hint: pygame.font.Font,
) -> None:
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((8, 12, 20, 215))
    surface.blit(overlay, (0, 0))

    panel_w = min(580, WIDTH - 48)
    panel_h = 310
    panel_x = (WIDTH - panel_w) // 2
    panel_y = (HEIGHT - panel_h) // 2

    panel = pygame.Rect(panel_x, panel_y, panel_w, panel_h)
    pygame.draw.rect(surface, PANEL_BG, panel, border_radius=10)
    pygame.draw.rect(surface, PANEL_BORDER, panel, width=2, border_radius=10)

    title_surf = font_title.render("CARBON SINK CHECKPOINT", True, GREEN_SINK)
    surface.blit(title_surf, (panel_x + 20, panel_y + 16))

    words = question_data["question"].split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        if font_q.size(test)[0] <= panel_w - 40:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)

    q_y = panel_y + 48
    for line in lines[:2]:
        q_surf = font_q.render(line, True, WHITE)
        surface.blit(q_surf, (panel_x + 20, q_y))
        q_y += 24

    option_rects.clear()
    mouse_pos = pygame.mouse.get_pos()
    opt_y = q_y + 10
    opt_h = 34
    opt_gap = 8

    for idx, opt_text in enumerate(question_data["options"]):
        rect = pygame.Rect(panel_x + 20, opt_y, panel_w - 40, opt_h)
        option_rects.append(rect)
        hovered = rect.collidepoint(mouse_pos)
        bg = (36, 56, 86) if hovered else (28, 39, 58)
        border = YELLOW if hovered else WALL_HIGHLIGHT
        pygame.draw.rect(surface, bg, rect, border_radius=6)
        pygame.draw.rect(surface, border, rect, width=1, border_radius=6)

        label = font_opt.render(f"{idx + 1}. {opt_text}", True, WHITE)
        surface.blit(label, (rect.x + 12, rect.y + 8))
        opt_y += opt_h + opt_gap

    hint_surf = font_hint.render(
        "Click an option or press 1-4  |  Correct: +50 pts & 7.0s Sink",
        True,
        TEXT_MUTED,
    )
    surface.blit(hint_surf, (panel_x + 20, panel_y + panel_h - 24))


def run_game() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Carbon Cycle Pac-Man - Year 9 Science")
    clock = pygame.time.Clock()

    font_hud = pygame.font.SysFont("arial", 18, bold=True)
    font_fact = pygame.font.SysFont("arial", 14)
    font_big = pygame.font.SysFont("arial", 34, bold=True)
    font_sub = pygame.font.SysFont("arial", 18)
    font_quiz_title = pygame.font.SysFont("arial", 16, bold=True)
    font_quiz_q = pygame.font.SysFont("arial", 17, bold=True)
    font_quiz_opt = pygame.font.SysFont("arial", 15)
    font_quiz_hint = pygame.font.SysFont("arial", 13)

    quiz_order = list(range(len(QUIZ_QUESTIONS)))
    random.shuffle(quiz_order)

    def next_quiz_question(game_state: dict) -> dict:
        idx = quiz_order[game_state["quiz_cursor"] % len(quiz_order)]
        game_state["quiz_cursor"] += 1
        return QUIZ_QUESTIONS[idx]

    def resolve_quiz_answer(game_state: dict, choice_idx: int) -> None:
        q = game_state["active_quiz"]
        if q is None:
            return
        if choice_idx == q["answer"]:
            game_state["score"] += 50
            game_state["stabilized_timer"] = 7.0
            game_state["fact_index"] = 0
        else:
            game_state["fact_index"] = (game_state["fact_index"] + 1) % len(SCIENCE_FACTS)
        game_state["active_quiz"] = None
        game_state["state"] = "WON" if (not game_state["pellets"] and not game_state["power_pellets"]) else "PLAYING"

    def reset_game() -> dict:
        walls, pellets, power_pellets, player_start, hazards = parse_level()
        random.shuffle(quiz_order)
        return {
            "walls": walls,
            "pellets": pellets,
            "power_pellets": power_pellets,
            "hazards": hazards,
            "player_start": player_start,
            "px": float(player_start[0]),
            "py": float(player_start[1]),
            "pdx": 0.0,
            "pdy": 0.0,
            "queued_dir": (0.0, 0.0),
            "score": 0,
            "lives": 3,
            "stabilized_timer": 0.0,
            "fact_index": 0,
            "quiz_cursor": 0,
            "active_quiz": None,
            "state": "PLAYING",
        }

    game = reset_game()
    player_speed = 4.6
    option_rects: list[pygame.Rect] = []

    while True:
        dt = clock.tick(FPS) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if game["state"] == "QUIZ":
                if event.type == pygame.KEYDOWN:
                    key_map = {
                        pygame.K_1: 0,
                        pygame.K_KP1: 0,
                        pygame.K_2: 1,
                        pygame.K_KP2: 1,
                        pygame.K_3: 2,
                        pygame.K_KP3: 2,
                        pygame.K_4: 3,
                        pygame.K_KP4: 3,
                    }
                    if event.key in key_map:
                        resolve_quiz_answer(game, key_map[event.key])
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for idx, rect in enumerate(option_rects):
                        if rect.collidepoint(event.pos):
                            resolve_quiz_answer(game, idx)
                            break
                continue

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_LEFT, pygame.K_a):
                    game["queued_dir"] = (-1.0, 0.0)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    game["queued_dir"] = (1.0, 0.0)
                elif event.key in (pygame.K_UP, pygame.K_w):
                    game["queued_dir"] = (0.0, -1.0)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    game["queued_dir"] = (0.0, 1.0)
                elif event.key == pygame.K_r and game["state"] in ("WON", "GAMEOVER"):
                    game = reset_game()

        if game["state"] == "PLAYING":
            if game["stabilized_timer"] > 0:
                game["stabilized_timer"] = max(0.0, game["stabilized_timer"] - dt)

            walls = game["walls"]
            gx = round(game["px"])
            gy = round(game["py"])

            if abs(game["px"] - gx) < 0.14 and abs(game["py"] - gy) < 0.14:
                qdx, qdy = game["queued_dir"]
                if (qdx, qdy) != (0.0, 0.0) and can_move(gx + int(qdx), gy + int(qdy), walls):
                    game["px"] = float(gx)
                    game["py"] = float(gy)
                    game["pdx"] = qdx
                    game["pdy"] = qdy

                ndx = gx + int(game["pdx"])
                ndy = gy + int(game["pdy"])
                if not can_move(ndx, ndy, walls):
                    game["px"] = float(gx)
                    game["py"] = float(gy)
                    game["pdx"] = 0.0
                    game["pdy"] = 0.0

            game["px"] += game["pdx"] * player_speed * dt
            game["py"] += game["pdy"] * player_speed * dt

            if game["px"] < -0.5:
                game["px"] = COLS - 0.5
            elif game["px"] > COLS - 0.5:
                game["px"] = -0.5

            cur_tile = (round(game["px"]), round(game["py"]))
            if cur_tile in game["pellets"]:
                game["pellets"].remove(cur_tile)
                game["score"] += 10
                game["fact_index"] = (game["fact_index"] + 1) % len(SCIENCE_FACTS)

            if cur_tile in game["power_pellets"]:
                game["power_pellets"].remove(cur_tile)
                game["pdx"] = 0.0
                game["pdy"] = 0.0
                game["queued_dir"] = (0.0, 0.0)
                game["active_quiz"] = next_quiz_question(game)
                game["state"] = "QUIZ"

            if game["state"] == "PLAYING" and not game["pellets"] and not game["power_pellets"]:
                game["state"] = "WON"

            if game["state"] == "PLAYING":
                for hazard in game["hazards"]:
                    hazard.step(walls, game["stabilized_timer"])
                    dist = ((hazard.x - game["px"]) ** 2 + (hazard.y - game["py"]) ** 2) ** 0.5
                    if dist < 0.55:
                        if hazard.stabilized:
                            game["score"] += 100
                            hazard.reset()
                        else:
                            game["lives"] -= 1
                            if game["lives"] <= 0:
                                game["state"] = "GAMEOVER"
                            else:
                                game["px"] = float(game["player_start"][0])
                                game["py"] = float(game["player_start"][1])
                                game["pdx"] = 0.0
                                game["pdy"] = 0.0
                                game["queued_dir"] = (0.0, 0.0)
                                for h in game["hazards"]:
                                    h.reset()
                            break

        screen.fill(BLACK)

        pygame.draw.rect(screen, (18, 25, 38), pygame.Rect(0, 0, WIDTH, HUD_HEIGHT))
        pygame.draw.line(screen, WALL_HIGHLIGHT, (0, HUD_HEIGHT - 1), (WIDTH, HUD_HEIGHT - 1), 2)

        score_text = font_hud.render(f"Carbon Score: {game['score']}", True, YELLOW)
        lives_text = font_hud.render(f"Atom Stability (Lives): {game['lives']}", True, GREEN_SINK)
        sink_status = (
            f"Sink Active: {game['stabilized_timer']:.1f}s"
            if game["stabilized_timer"] > 0
            else "Sink Ready: Collect Green Orbs"
        )
        sink_color = CYAN_STABILIZED if game["stabilized_timer"] > 0 else TEXT_MUTED
        sink_text = font_hud.render(sink_status, True, sink_color)

        screen.blit(score_text, (16, 12))
        screen.blit(lives_text, (235, 12))
        screen.blit(sink_text, (465, 12))

        fact_text = font_fact.render(f"Fact: {SCIENCE_FACTS[game['fact_index']]}", True, WHITE)
        screen.blit(fact_text, (16, 44))

        for wx, wy in game["walls"]:
            rect = pygame.Rect(wx * TILE_SIZE + 2, wy * TILE_SIZE + 2 + HUD_HEIGHT, TILE_SIZE - 4, TILE_SIZE - 4)
            pygame.draw.rect(screen, NAVY_WALL, rect, border_radius=5)
            pygame.draw.rect(screen, WALL_HIGHLIGHT, rect, width=1, border_radius=5)

        for cx_tile, cy_tile in game["pellets"]:
            px = cx_tile * TILE_SIZE + TILE_SIZE // 2
            py = cy_tile * TILE_SIZE + TILE_SIZE // 2 + HUD_HEIGHT
            pygame.draw.circle(screen, WHITE, (px, py), 4)

        for cx_tile, cy_tile in game["power_pellets"]:
            px = cx_tile * TILE_SIZE + TILE_SIZE // 2
            py = cy_tile * TILE_SIZE + TILE_SIZE // 2 + HUD_HEIGHT
            pygame.draw.circle(screen, GREEN_SINK, (px, py), 9)
            pygame.draw.circle(screen, WHITE, (px, py), 9, width=2)

        p_center_x = int((game["px"] + 0.5) * TILE_SIZE)
        p_center_y = int((game["py"] + 0.5) * TILE_SIZE) + HUD_HEIGHT
        pygame.draw.circle(screen, YELLOW, (p_center_x, p_center_y), TILE_SIZE // 2 - 4)
        pygame.draw.circle(screen, BLACK, (p_center_x + 3, p_center_y - 4), 2)

        for hazard in game["hazards"]:
            hazard.draw(screen)

        if game["state"] == "QUIZ" and game["active_quiz"] is not None:
            draw_quiz_modal(
                screen,
                game["active_quiz"],
                option_rects,
                font_quiz_title,
                font_quiz_q,
                font_quiz_opt,
                font_quiz_hint,
            )
        elif game["state"] in ("WON", "GAMEOVER"):
            overlay = pygame.Surface((WIDTH, HEIGHT - HUD_HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 14, 22, 200))
            screen.blit(overlay, (0, HUD_HEIGHT))

            title = "Carbon Cycle Balanced!" if game["state"] == "WON" else "Carbon Imbalance!"
            title_color = GREEN_SINK if game["state"] == "WON" else RED_FOSSIL
            t_surf = font_big.render(title, True, title_color)
            s_surf = font_sub.render(f"Final Carbon Score: {game['score']}  |  Press R to Play Again", True, WHITE)

            screen.blit(t_surf, (WIDTH // 2 - t_surf.get_width() // 2, HEIGHT // 2 - 20))
            screen.blit(s_surf, (WIDTH // 2 - s_surf.get_width() // 2, HEIGHT // 2 + 26))

        pygame.display.flip()


if __name__ == "__main__":
    run_game()
