
import pygame
import random
import math
import json
import os
import sys

pygame.init()

try:
    pygame.mixer.init()
except pygame.error:
    pass

# --------------------------------------------------
# SETTINGS
# --------------------------------------------------
WIDTH, HEIGHT = 500, 700
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Car Racing - Advanced")

clock = pygame.time.Clock()

# --------------------------------------------------
# COLORS
# --------------------------------------------------
GREEN = (0, 150, 0)
DARK_GREEN = (0, 110, 0)
GRAY = (70, 70, 70)
DARK_GRAY = (45, 45, 45)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 20, 60)
BLUE = (30, 144, 255)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)
PURPLE = (150, 60, 220)
CYAN = (0, 220, 220)

# --------------------------------------------------
# ROAD
# --------------------------------------------------
ROAD_WIDTH = 320
ROAD_X = (WIDTH - ROAD_WIDTH) // 2
LANE_COUNT = 3
LANE_WIDTH = ROAD_WIDTH // LANE_COUNT

HIGHSCORE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "highscore.json"
)

font_small = pygame.font.SysFont("Arial", 19)
font_med = pygame.font.SysFont("Arial", 27, bold=True)
font_big = pygame.font.SysFont("Arial", 46, bold=True)
font_huge = pygame.font.SysFont("Arial", 54, bold=True)


def lane_center(lane):
    return ROAD_X + LANE_WIDTH * lane + LANE_WIDTH // 2


# --------------------------------------------------
# HIGH SCORE
# --------------------------------------------------
def load_highscore():
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return json.load(f).get("highscore", 0)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return 0


def save_highscore(value):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            json.dump({"highscore": value}, f)
    except OSError:
        pass


# --------------------------------------------------
# PARTICLES
# --------------------------------------------------
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color

        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(2, 6)

        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

        self.life = random.randint(20, 40)
        self.size = random.randint(2, 5)

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 0.1 * dt
        self.life -= dt

    def draw(self, surface):
        if self.life > 0:
            size = max(1, int(self.size * self.life / 40))
            pygame.draw.circle(
                surface,
                self.color,
                (int(self.x), int(self.y)),
                size
            )


def spawn_particles(particles, x, y, color, count=25):
    for _ in range(count):
        particles.append(Particle(x, y, color))


# --------------------------------------------------
# PLAYER
# --------------------------------------------------
class PlayerCar:
    def __init__(self):
        self.width = 42
        self.height = 78

        self.rect = pygame.Rect(
            0, 0, self.width, self.height
        )

        self.rect.centerx = lane_center(1)
        self.rect.bottom = HEIGHT - 40

        self.shield = 0
        self.lives = 3
        self.invincible_timer = 0

    def move(self, keys, dt):
        speed = 480 * dt

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= int(speed)

        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += int(speed)

        self.rect.left = max(
            ROAD_X + 8,
            self.rect.left
        )

        self.rect.right = min(
            ROAD_X + ROAD_WIDTH - 8,
            self.rect.right
        )

        self.shield = max(0, self.shield - dt)
        self.invincible_timer = max(
            0, self.invincible_timer - dt
        )

    def draw(self, surface):
        flashing = (
            self.invincible_timer > 0
            and int(self.invincible_timer * 12) % 2 == 0
        )

        if not flashing:
            body_color = CYAN if self.shield > 0 else BLUE

            pygame.draw.rect(
                surface,
                body_color,
                self.rect,
                border_radius=8
            )

            pygame.draw.rect(
                surface,
                WHITE,
                (
                    self.rect.x + 8,
                    self.rect.y + 10,
                    self.rect.width - 16,
                    20
                ),
                border_radius=4
            )

            pygame.draw.rect(
                surface,
                WHITE,
                (
                    self.rect.x + 8,
                    self.rect.bottom - 30,
                    self.rect.width - 16,
                    16
                ),
                border_radius=4
            )

            pygame.draw.circle(
                surface, YELLOW,
                (self.rect.x + 8, self.rect.y + 6), 3
            )

            pygame.draw.circle(
                surface, YELLOW,
                (self.rect.right - 8, self.rect.y + 6), 3
            )

        if self.shield > 0:
            pygame.draw.circle(
                surface,
                CYAN,
                self.rect.center,
                self.rect.width,
                3
            )


# --------------------------------------------------
# ENEMY
# --------------------------------------------------
class EnemyCar:
    COLORS = [RED, ORANGE, PURPLE, (200, 200, 40)]

    def __init__(self, speed, occupied_lanes):
        self.width = 42
        self.height = 78

        available = [
            lane for lane in range(LANE_COUNT)
            if lane not in occupied_lanes
        ]

        self.lane = (
            random.choice(available)
            if available
            else random.randint(0, LANE_COUNT - 1)
        )

        self.rect = pygame.Rect(
            0, 0, self.width, self.height
        )

        self.rect.centerx = lane_center(self.lane)
        self.rect.bottom = -20

        self.speed = speed
        self.color = random.choice(self.COLORS)

    def update(self, dt):
        self.rect.y += int(self.speed * dt)

    def off_screen(self):
        return self.rect.top > HEIGHT

    def draw(self, surface):
        pygame.draw.rect(
            surface,
            self.color,
            self.rect,
            border_radius=8
        )

        pygame.draw.rect(
            surface,
            WHITE,
            (
                self.rect.x + 8,
                self.rect.bottom - 28,
                self.rect.width - 16,
                18
            ),
            border_radius=4
        )

        pygame.draw.rect(
            surface,
            WHITE,
            (
                self.rect.x + 8,
                self.rect.y + 10,
                self.rect.width - 16,
                18
            ),
            border_radius=4
        )


# --------------------------------------------------
# POWER UPS
# --------------------------------------------------
class PowerUp:
    TYPES = ["shield", "slow", "multiplier", "life"]

    TYPE_COLORS = {
        "shield": CYAN,
        "slow": (100, 200, 255),
        "multiplier": YELLOW,
        "life": (255, 80, 150)
    }

    def __init__(self, speed, occupied_lanes):
        available = [
            lane for lane in range(LANE_COUNT)
            if lane not in occupied_lanes
        ]

        self.lane = (
            random.choice(available)
            if available
            else random.randint(0, LANE_COUNT - 1)
        )

        self.kind = random.choice(self.TYPES)
        self.radius = 16
        self.x = lane_center(self.lane)
        self.y = -30
        self.speed = speed

    def update(self, dt):
        self.y += self.speed * dt

    @property
    def rect(self):
        return pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2
        )

    def off_screen(self):
        return self.y - self.radius > HEIGHT

    def draw(self, surface):
        color = self.TYPE_COLORS[self.kind]

        pygame.draw.circle(
            surface,
            color,
            (int(self.x), int(self.y)),
            self.radius
        )

        pygame.draw.circle(
            surface,
            WHITE,
            (int(self.x), int(self.y)),
            self.radius,
            2
        )

        labels = {
            "shield": "S",
            "slow": "T",
            "multiplier": "x2",
            "life": "+1"
        }

        text = font_small.render(
            labels[self.kind],
            True,
            BLACK if self.kind != "life" else WHITE
        )

        surface.blit(
            text,
            text.get_rect(center=(self.x, self.y))
        )


# --------------------------------------------------
# DRAW ROAD
# --------------------------------------------------
def draw_road(surface, lane_y):
    surface.fill(GREEN)

    for y in range(-40, HEIGHT, 40):
        pos = (y + lane_y // 2) % (HEIGHT + 40) - 40

        pygame.draw.rect(
            surface, DARK_GREEN,
            (10, pos, 20, 20)
        )

        pygame.draw.rect(
            surface, DARK_GREEN,
            (WIDTH - 30, pos, 20, 20)
        )

    pygame.draw.rect(
        surface,
        GRAY,
        (ROAD_X, 0, ROAD_WIDTH, HEIGHT)
    )

    pygame.draw.line(
        surface, WHITE,
        (ROAD_X, 0), (ROAD_X, HEIGHT), 5
    )

    pygame.draw.line(
        surface, WHITE,
        (ROAD_X + ROAD_WIDTH, 0),
        (ROAD_X + ROAD_WIDTH, HEIGHT), 5
    )

    for lane in range(1, LANE_COUNT):
        x = ROAD_X + lane * LANE_WIDTH

        for y in range(-40, HEIGHT, 60):
            pygame.draw.rect(
                surface,
                DARK_GRAY,
                (x - 3, y + lane_y, 6, 30)
            )


# --------------------------------------------------
# HUD
# --------------------------------------------------
def draw_hud(surface, game, high_score):
    score = game["score"]
    lives = game["player"].lives

    score_text = font_med.render(
        f"Score: {score}", True, YELLOW
    )
    surface.blit(score_text, (16, 12))

    hs_text = font_small.render(
        f"Best: {high_score}", True, WHITE
    )
    surface.blit(hs_text, (16, 48))

    lives_text = font_small.render(
        f"Lives: {'❤ ' * lives}".strip(),
        True,
        RED
    )
    surface.blit(lives_text, (WIDTH - 145, 12))

    elapsed = game.get("elapsed_time", 0)

    timer_text = font_small.render(
        f"Time: {elapsed:.1f}s",
        True,
        WHITE
    )
    surface.blit(timer_text, (WIDTH - 145, 43))

    if game["multiplier"] > 1:
        mult_text = font_small.render(
            "x2 SCORE!",
            True,
            YELLOW
        )
        surface.blit(mult_text, (WIDTH - 145, 70))

    speed_text = font_small.render(
        f"Speed: {game['base_speed']:.1f}",
        True,
        WHITE
    )
    surface.blit(speed_text, (16, 76))


# --------------------------------------------------
# TEXT HELPERS
# --------------------------------------------------
def draw_center_text(surface, text, y, font, color):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=(WIDTH // 2, y))
    surface.blit(rendered, rect)


def draw_overlay(surface, alpha=175):
    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )
    overlay.fill((0, 0, 0, alpha))
    surface.blit(overlay, (0, 0))


# --------------------------------------------------
# GAME STATES
# --------------------------------------------------
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"


def reset_game():
    return {
        "player": PlayerCar(),
        "enemies": [],
        "powerups": [],
        "particles": [],
        "score": 0,
        "distance_since_spawn": 0,
        "powerup_timer": 0,
        "base_speed": 360.0,
        "slow_mo_timer": 0,
        "multiplier": 1,
        "multiplier_timer": 0,
        "lane_y": 0,
        "elapsed_time": 0.0,
        "new_record": False
    }


# --------------------------------------------------
# MAIN GAME
# --------------------------------------------------
def main():
    high_score = load_highscore()
    state = STATE_MENU
    game = reset_game()

    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif state == STATE_MENU and event.key in (
                    pygame.K_RETURN, pygame.K_SPACE
                ):
                    game = reset_game()
                    state = STATE_PLAYING

                elif state == STATE_PLAYING and event.key == pygame.K_p:
                    state = STATE_PAUSED

                elif state == STATE_PAUSED and event.key == pygame.K_p:
                    state = STATE_PLAYING

                elif state == STATE_GAME_OVER and event.key in (
                    pygame.K_RETURN, pygame.K_SPACE
                ):
                    game = reset_game()
                    state = STATE_PLAYING

        # --------------------------------------------------
        # UPDATE
        # --------------------------------------------------
        if state == STATE_PLAYING:

            game["elapsed_time"] += dt

            player = game["player"]
            keys = pygame.key.get_pressed()

            player.move(keys, dt)

            # Difficulty
            game["base_speed"] = 360 + game["score"] * 4

            effective_speed = game["base_speed"]

            if game["slow_mo_timer"] > 0:
                effective_speed *= 0.5
                game["slow_mo_timer"] = max(
                    0, game["slow_mo_timer"] - dt
                )

            # Spawn enemies
            game["distance_since_spawn"] += effective_speed * dt

            spawn_gap = max(
                70,
                170 - game["score"] * 2
            )

            if game["distance_since_spawn"] > spawn_gap:
                game["distance_since_spawn"] = 0

                occupied = [
                    e.lane for e in game["enemies"]
                    if e.rect.top < 120
                ]

                game["enemies"].append(
                    EnemyCar(effective_speed, occupied)
                )

            # Spawn powerups
            game["powerup_timer"] += dt

            if game["powerup_timer"] > 5 and random.random() < 0.02:
                occupied = [
                    e.lane for e in game["enemies"]
                    if e.rect.top < 120
                ]

                game["powerups"].append(
                    PowerUp(effective_speed, occupied)
                )

                game["powerup_timer"] = 0

            # Enemies
            for enemy in game["enemies"]:
                enemy.speed = effective_speed
                enemy.update(dt)

            passed = [
                e for e in game["enemies"]
                if e.off_screen()
            ]

            for enemy in passed:
                game["score"] += game["multiplier"]

            game["enemies"] = [
                e for e in game["enemies"]
                if not e.off_screen()
            ]

            # Powerups
            for powerup in game["powerups"]:
                powerup.speed = effective_speed
                powerup.update(dt)

            game["powerups"] = [
                p for p in game["powerups"]
                if not p.off_screen()
            ]

            # Multiplier
            if game["multiplier_timer"] > 0:
                game["multiplier_timer"] -= dt

                if game["multiplier_timer"] <= 0:
                    game["multiplier"] = 1
                    game["multiplier_timer"] = 0

            # Powerup collisions
            for powerup in game["powerups"][:]:

                if player.rect.colliderect(powerup.rect):

                    if powerup.kind == "shield":
                        player.shield = 6.0

                    elif powerup.kind == "slow":
                        game["slow_mo_timer"] = 4.0

                    elif powerup.kind == "multiplier":
                        game["multiplier"] = 2
                        game["multiplier_timer"] = 8.0

                    elif powerup.kind == "life":
                        player.lives = min(
                            player.lives + 1, 5
                        )

                    spawn_particles(
                        game["particles"],
                        powerup.x,
                        powerup.y,
                        PowerUp.TYPE_COLORS[powerup.kind],
                        18
                    )

                    game["powerups"].remove(powerup)

            # Enemy collisions
            if player.invincible_timer <= 0:

                for enemy in game["enemies"]:

                    if player.rect.colliderect(enemy.rect):

                        if player.shield > 0:

                            player.shield = 0
                            player.invincible_timer = 1.0

                            spawn_particles(
                                game["particles"],
                                enemy.rect.centerx,
                                enemy.rect.centery,
                                CYAN,
                                20
                            )

                        else:

                            player.lives -= 1
                            player.invincible_timer = 2.0

                            spawn_particles(
                                game["particles"],
                                player.rect.centerx,
                                player.rect.centery,
                                RED,
                                30
                            )

                        game["enemies"].remove(enemy)
                        break

            # Game over
            if player.lives <= 0:

                state = STATE_GAME_OVER

                if game["score"] > high_score:
                    high_score = game["score"]
                    game["new_record"] = True
                    save_highscore(high_score)

            # Particles
            for particle in game["particles"]:
                particle.update(dt * FPS)

            game["particles"] = [
                p for p in game["particles"]
                if p.life > 0
            ]

            # Road animation
            game["lane_y"] += effective_speed * dt

            if game["lane_y"] > 60:
                game["lane_y"] %= 60

        # --------------------------------------------------
        # DRAW
        # --------------------------------------------------
        draw_road(screen, int(game["lane_y"]))

        for powerup in game["powerups"]:
            powerup.draw(screen)

        for enemy in game["enemies"]:
            enemy.draw(screen)

        for particle in game["particles"]:
            particle.draw(screen)

        game["player"].draw(screen)

        draw_hud(screen, game, high_score)

        # --------------------------------------------------
        # MENU
        # --------------------------------------------------
        if state == STATE_MENU:

            draw_overlay(screen)

            draw_center_text(
                screen, "CAR RACING",
                220, font_big, YELLOW
            )

            draw_center_text(
                screen, "Press ENTER or SPACE to start",
                290, font_med, WHITE
            )

            draw_center_text(
                screen, "Arrow keys / A-D to steer",
                345, font_small, WHITE
            )

            draw_center_text(
                screen, "P to pause",
                385, font_small, WHITE
            )

            draw_center_text(
                screen, f"High Score: {high_score}",
                445, font_med, CYAN
            )

        # --------------------------------------------------
        # PAUSE
        # --------------------------------------------------
        elif state == STATE_PAUSED:

            draw_overlay(screen)

            draw_center_text(
                screen, "PAUSED",
                290, font_big, YELLOW
            )

            draw_center_text(
                screen, "Press P to resume",
                360, font_med, WHITE
            )

        # --------------------------------------------------
        # GAME OVER
        # --------------------------------------------------
        elif state == STATE_GAME_OVER:

            draw_overlay(screen, 210)

            # Animated glow
            pulse = abs(math.sin(pygame.time.get_ticks() / 350))

            glow_color = (
                255,
                int(150 + pulse * 105),
                0
            )

            panel = pygame.Rect(30, 175, 440, 350)

            pygame.draw.rect(
                screen,
                (25, 25, 25),
                panel,
                border_radius=22
            )

            pygame.draw.rect(
                screen,
                YELLOW if game["new_record"] else RED,
                panel,
                4,
                border_radius=22
            )

            if game["new_record"]:

                draw_center_text(
                    screen,
                    "NEW HIGH SCORE!",
                    230,
                    font_big,
                    glow_color
                )

                draw_center_text(
                    screen,
                    "YOU ARE THE CHAMPION!",
                    290,
                    font_small,
                    YELLOW
                )

            else:

                draw_center_text(
                    screen,
                    "GAME OVER",
                    245,
                    font_big,
                    RED
                )

            draw_center_text(
                screen,
                f"Final Score: {game['score']}",
                350,
                font_med,
                WHITE
            )

            draw_center_text(
                screen,
                f"Survival Time: {game['elapsed_time']:.2f}s",
                395,
                font_med,
                CYAN
            )

            draw_center_text(
                screen,
                f"Best Score: {high_score}",
                440,
                font_med,
                YELLOW
            )

            draw_center_text(
                screen,
                "Press ENTER to play again",
                490,
                font_small,
                WHITE
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
