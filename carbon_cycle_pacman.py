import pygame
import random

pygame.init()

# Window settings
WIDTH = 800
HEIGHT = 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Carbon Quest - Pac-Man")

clock = pygame.time.Clock()

# Colours
BLACK = (10, 15, 25)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
GREEN = (50, 220, 100)
BLUE = (40, 120, 240)
RED = (255, 70, 70)
PURPLE = (180, 80, 255)
ORANGE = (255, 150, 40)

font = pygame.font.SysFont("arial", 22)
title_font = pygame.font.SysFont("arial", 36, bold=True)

TILE = 40

# Maze: # = wall, . = carbon particle
maze = [
    "####################",
    "#..................#",
    "#.###.###..###.###.#",
    "#..................#",
    "#.###.#.####.#.###.#",
    "#.....#......#.....#",
    "###.#.##.##.##.#.###",
    "#...#..........#...#",
    "#.#.###.####.###.#.#",
    "#..................#",
    "#.###.#.####.#.###.#",
    "#.....#......#.....#",
    "#.###.###..###.###.#",
    "#..................#",
    "####################"
]

walls = set()
particles = set()

for y, row in enumerate(maze):
    for x, cell in enumerate(row):
        if cell == "#":
            walls.add((x, y))
        elif cell == ".":
            particles.add((x, y))

# Science questions
questions = [
    (
        "Which sphere contains carbon dioxide in the air?",
        ["Atmosphere", "Geosphere", "Biosphere"],
        0
    ),
    (
        "Which process removes CO2 from the atmosphere?",
        ["Combustion", "Photosynthesis", "Respiration"],
        1
    ),
    (
        "Which sphere includes oceans and rivers?",
        ["Biosphere", "Atmosphere", "Hydrosphere"],
        2
    ),
    (
        "Where is carbon stored in rocks and fossil fuels?",
        ["Geosphere", "Hydrosphere", "Atmosphere"],
        0
    ),
    (
        "What releases carbon when fossil fuels are burned?",
        ["Photosynthesis", "Combustion", "Condensation"],
        1
    ),
    (
        "How do oceans absorb atmospheric carbon?",
        ["By dissolving CO2", "By burning coal", "By melting rocks"],
        0
    ),
    (
        "Which process releases carbon when organisms decay?",
        ["Evaporation", "Photosynthesis", "Decomposition"],
        2
    ),
    (
        "What can excess atmospheric CO2 cause?",
        ["Global cooling", "Global warming", "Less sunlight"],
        1
    ),
    (
        "Which sphere includes plants and animals?",
        ["Geosphere", "Hydrosphere", "Biosphere"],
        2
    ),
    (
        "How can climate change affect humans?",
        ["More extreme heat", "No weather changes", "Less flooding everywhere"],
        0
    )
]

random.shuffle(questions)

player = (1, 1)
direction = (0, 0)

enemies = [
    (18, 13),
    (1, 13),
    (18, 1)
]

enemy_colours = [RED, PURPLE, ORANGE]

score = 0
lives = 3
collected = 0
question_index = 0
quiz_active = False
game_over = False
won = False
feedback = ""
running = True

particles.discard(player)


def draw_text(text, x, y, colour=WHITE, large=False):
    selected_font = title_font if large else font
    screen.blit(selected_font.render(text, True, colour), (x, y))


def valid_position(position):
    x, y = position
    return (
        0 <= x < 20
        and 0 <= y < 15
        and position not in walls
    )


def draw_game():
    screen.fill(BLACK)

    # Draw maze walls
    for x, y in walls:
        pygame.draw.rect(
            screen,
            BLUE,
            (x * TILE, y * TILE, TILE, TILE),
            border_radius=5
        )

    # Draw carbon particles
    for x, y in particles:
        pygame.draw.circle(
            screen,
            GREEN,
            (x * TILE + 20, y * TILE + 20),
            5
        )

    # Draw Pac-Man
    px = player[0] * TILE + 20
    py = player[1] * TILE + 20

    pygame.draw.circle(screen, YELLOW, (px, py), 16)

    pygame.draw.polygon(
        screen,
        BLACK,
        [(px, py), (px + 17, py - 9), (px + 17, py + 9)]
    )

    # Draw enemies
    for i, (x, y) in enumerate(enemies):
        cx = x * TILE + 20
        cy = y * TILE + 20

        pygame.draw.circle(
            screen, enemy_colours[i], (cx, cy), 16
        )

        pygame.draw.rect(
            screen, enemy_colours[i],
            (cx - 16, cy, 32, 15)
        )

        pygame.draw.circle(screen, WHITE, (cx - 6, cy - 3), 5)
        pygame.draw.circle(screen, WHITE, (cx + 6, cy - 3), 5)
        pygame.draw.circle(screen, BLACK, (cx - 5, cy - 3), 2)
        pygame.draw.circle(screen, BLACK, (cx + 7, cy - 3), 2)

    # Scoreboard
    draw_text(f"Score: {score}", 15, 610, GREEN)
    draw_text(f"Lives: {lives}", 180, 610, RED)
    draw_text("Carbon Quest", 310, 610, YELLOW)
    draw_text(f"Quiz: {question_index}/10", 620, 610)


def draw_quiz():
    pygame.draw.rect(
        screen, BLACK, (25, 145, 750, 350),
        border_radius=15
    )

    pygame.draw.rect(
        screen, GREEN, (25, 145, 750, 350),
        3, border_radius=15
    )

    question, answers, correct = questions[question_index]

    draw_text("CARBON CHALLENGE!", 200, 165, GREEN, True)
    draw_text(question, 45, 230)

    for i, answer in enumerate(answers):
        draw_text(f"{i + 1}. {answer}", 65, 280 + i * 45)

    draw_text("Press 1, 2 or 3 to answer.", 65, 440, YELLOW)


move_timer = 0
enemy_timer = 0

while running:

    dt = clock.tick(60)
    move_timer += dt
    enemy_timer += dt

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            if quiz_active:

                keys = [
                    pygame.K_1,
                    pygame.K_2,
                    pygame.K_3
                ]

                if event.key in keys:

                    answer = keys.index(event.key)
                    correct = questions[question_index][2]

                    if answer == correct:
                        score += 100
                        feedback = "Correct! +100 points"
                    else:
                        lives -= 1
                        feedback = (
                            "Correct answer: "
                            + questions[question_index][1][correct]
                        )

                    question_index += 1
                    quiz_active = False

            elif not game_over and not won:

                if event.key == pygame.K_UP:
                    direction = (0, -1)

                elif event.key == pygame.K_DOWN:
                    direction = (0, 1)

                elif event.key == pygame.K_LEFT:
                    direction = (-1, 0)

                elif event.key == pygame.K_RIGHT:
                    direction = (1, 0)

    if not quiz_active and not game_over and not won:

        # Move player
        if move_timer >= 150:

            move_timer = 0

            new_position = (
                player[0] + direction[0],
                player[1] + direction[1]
            )

            if valid_position(new_position):
                player = new_position

            # Collect carbon particles
            if player in particles:

                particles.remove(player)
                score += 10
                collected += 1

                # Science question every 10 particles
                if collected % 10 == 0:
                    if question_index < len(questions):
                        quiz_active = True

        # Move enemies
        if enemy_timer >= 350 and not quiz_active:

            enemy_timer = 0

            for i, enemy in enumerate(enemies):

                possible_moves = [
                    (enemy[0] + 1, enemy[1]),
                    (enemy[0] - 1, enemy[1]),
                    (enemy[0], enemy[1] + 1),
                    (enemy[0], enemy[1] - 1)
                ]

                possible_moves = [
                    p for p in possible_moves
                    if valid_position(p)
                ]

                if possible_moves:

                    if random.random() < 0.45:
                        enemies[i] = min(
                            possible_moves,
                            key=lambda p:
                            abs(p[0] - player[0])
                            + abs(p[1] - player[1])
                        )
                    else:
                        enemies[i] = random.choice(possible_moves)

        # Enemy collision
        if player in enemies:

            lives -= 1
            player = (1, 1)
            direction = (0, 0)

            enemies = [
                (18, 13),
                (1, 13),
                (18, 1)
            ]

            feedback = "Watch out! You lost a life."

        if not particles:
            won = True

    if lives <= 0:
        game_over = True

    draw_game()

    if feedback and not quiz_active:
        pygame.draw.rect(screen, BLACK, (40, 5, 720, 30))
        draw_text(feedback, 50, 5, YELLOW)

    if quiz_active and not game_over:
        draw_quiz()

    if game_over or won:

        pygame.draw.rect(screen, BLACK, (100, 180, 600, 250))

        if won:
            draw_text("YOU SAVED THE PLANET!", 160, 210, GREEN, True)
        else:
            draw_text("GAME OVER", 290, 210, RED, True)

        draw_text(f"Final score: {score}", 310, 280)
        draw_text("Keep learning about the carbon cycle!", 205, 330)
        draw_text("Press ESC to exit.", 310, 380, YELLOW)

    pygame.display.flip()

pygame.quit()
