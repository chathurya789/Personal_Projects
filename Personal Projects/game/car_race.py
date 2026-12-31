
import pygame
import random
import sys

# Configuration
WIDTH, HEIGHT = 900, 500
LANE_COUNT = 5
LANE_HEIGHT = HEIGHT // LANE_COUNT
FPS = 60

FINISH_LINE_X = WIDTH - 80
TRACK_START_X = 80

CAR_COLORS = [
    (231, 76, 60),
    (52, 152, 219),
    (46, 204, 113),
    (241, 196, 15),
    (155, 89, 182),
]

CAR_NAMES = ["Red", "Blue", "Green", "Yellow", "Purple"]

BG_COLOR = (34, 34, 34)
TRACK_COLOR = (60, 60, 60)
LINE_COLOR = (200, 200, 200)
TEXT_COLOR = (240, 240, 240)
GOLD = (255, 215, 0)


class Car:
    def __init__(self, lane_index, color, name):
        self.lane_index = lane_index
        self.color = color
        self.name = name
        self.x = float(TRACK_START_X)
        self.y = lane_index * LANE_HEIGHT + LANE_HEIGHT // 2

        # Speed is measured in pixels per second
        self.base_speed = random.uniform(105, 190)
        self.finished = False
        self.finish_time = None

    def update(self, dt, elapsed):
        if self.finished:
            return

        # Small speed variation, independent of frame rate
        variation = random.uniform(-25, 35)
        speed = max(60, self.base_speed + variation)

        self.x += speed * dt

        if self.x >= FINISH_LINE_X:
            self.x = FINISH_LINE_X
            self.finished = True
            self.finish_time = elapsed

    def draw(self, surface, font):
        car_width, car_height = 50, 26

        left = int(self.x - car_width / 2)
        top = int(self.y - car_height / 2)

        # Car body
        body = pygame.Rect(left, top, car_width, car_height)
        pygame.draw.rect(
            surface, self.color, body, border_radius=6
        )

        # Windshield
        windshield = pygame.Rect(
            left + car_width - 16,
            top + 4,
            12,
            car_height - 8
        )
        pygame.draw.rect(
            surface, (20, 20, 20),
            windshield, border_radius=3
        )

        # Wheels
        pygame.draw.circle(
            surface, (10, 10, 10),
            (left + 10, top + car_height), 5
        )
        pygame.draw.circle(
            surface, (10, 10, 10),
            (left + car_width - 10, top + car_height), 5
        )

        # Name label
        label = font.render(self.name, True, TEXT_COLOR)
        surface.blit(
            label,
            (TRACK_START_X - 70,
             self.y - label.get_height() / 2)
        )


def draw_track(surface):
    surface.fill(BG_COLOR)
    surface.fill(TRACK_COLOR)

    # Lane dividers
    for i in range(1, LANE_COUNT):
        y = i * LANE_HEIGHT
        pygame.draw.line(
            surface, LINE_COLOR, (0, y), (WIDTH, y), 2
        )

    # Start line
    pygame.draw.line(
        surface, LINE_COLOR,
        (TRACK_START_X, 0),
        (TRACK_START_X, HEIGHT), 3
    )

    # Checkered finish line
    checker_size = 10

    for row in range(HEIGHT // checker_size):
        for col in range(2):
            color = (
                (255, 255, 255)
                if (row + col) % 2 == 0
                else (0, 0, 0)
            )

            pygame.draw.rect(
                surface,
                color,
                (
                    FINISH_LINE_X + col * checker_size,
                    row * checker_size,
                    checker_size,
                    checker_size
                )
            )


def create_cars():
    return [
        Car(i, CAR_COLORS[i], CAR_NAMES[i])
        for i in range(LANE_COUNT)
    ]


def draw_center_text(surface, text, font, color, y):
    rendered = font.render(text, True, color)
    surface.blit(
        rendered,
        (WIDTH // 2 - rendered.get_width() // 2, y)
    )


def main():
    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("🏁 Car Racing Championship")

    clock = pygame.time.Clock()

    font = pygame.font.SysFont("arial", 20)
    big_font = pygame.font.SysFont("arial", 38, bold=True)
    winner_font = pygame.font.SysFont("arial", 44, bold=True)

    cars = create_cars()

    race_started = False
    race_finished = False
    countdown_active = False

    countdown_start = 0
    race_start = 0
    results = []

    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE:
                    cars = create_cars()
                    results = []

                    race_started = False
                    race_finished = False
                    countdown_active = True

                    countdown_start = pygame.time.get_ticks()

        draw_track(screen)

        now = pygame.time.get_ticks()

        # Countdown
        if countdown_active:
            countdown_elapsed = (now - countdown_start) / 1000

            if countdown_elapsed >= 3:
                countdown_active = False
                race_started = True
                race_start = now

            for car in cars:
                car.draw(screen, font)

            if countdown_active:
                number = 3 - int(countdown_elapsed)
                draw_center_text(
                    screen,
                    str(number),
                    winner_font,
                    GOLD,
                    HEIGHT // 2 - 55
                )
                draw_center_text(
                    screen,
                    "GET READY!",
                    big_font,
                    TEXT_COLOR,
                    HEIGHT // 2 + 10
                )

        # Race
        elif race_started:
            elapsed = (now - race_start) / 1000.0

            for car in cars:
                car.update(dt, elapsed)

                if car.finished and not any(
                    result[0] == car.name for result in results
                ):
                    results.append(
                        (car.name, car.finish_time)
                    )

                car.draw(screen, font)

            timer_text = font.render(
                f"Time: {elapsed:.2f}s",
                True,
                TEXT_COLOR
            )
            screen.blit(timer_text, (WIDTH - 160, 10))

            if all(car.finished for car in cars):
                race_started = False
                race_finished = True

        # Waiting screen
        else:
            for car in cars:
                car.draw(screen, font)

            if not race_finished and not countdown_active:
                draw_center_text(
                    screen,
                    "CAR RACING CHAMPIONSHIP",
                    big_font,
                    GOLD,
                    140
                )
                draw_center_text(
                    screen,
                    "Press SPACE to start!",
                    font,
                    TEXT_COLOR,
                    205
                )

        # Winner and results screen
        if race_finished and results:
            winner_name = results[0][0]

            # Dark transparent overlay
            overlay = pygame.Surface(
                (WIDTH, HEIGHT), pygame.SRCALPHA
            )
            overlay.fill((0, 0, 0, 190))
            screen.blit(overlay, (0, 0))

            # Winner panel
            panel = pygame.Rect(180, 35, 540, 430)
            pygame.draw.rect(
                screen, (45, 45, 45),
                panel, border_radius=20
            )
            pygame.draw.rect(
                screen, GOLD,
                panel, width=3, border_radius=20
            )

            draw_center_text(
                screen,
                "🏆 RACE FINISHED!",
                big_font,
                GOLD,
                55
            )

            draw_center_text(
                screen,
                f"{winner_name.upper()} CAR WINS!",
                winner_font,
                GOLD,
                115
            )

            draw_center_text(
                screen,
                f"Winning time: {results[0][1]:.2f} seconds",
                font,
                TEXT_COLOR,
                170
            )

            draw_center_text(
                screen,
                "FINAL RESULTS",
                big_font,
                TEXT_COLOR,
                220
            )

            for idx, (name, time) in enumerate(results):
                medal = ["🥇", "🥈", "🥉"]
                prefix = (
                    medal[idx] if idx < 3
                    else f"{idx + 1}."
                )

                result_text = (
                    f"{prefix}  {name:<8}  {time:.2f}s"
                )

                color = GOLD if idx == 0 else TEXT_COLOR

                rendered = font.render(
                    result_text, True, color
                )

                screen.blit(
                    rendered,
                    (WIDTH // 2 - 100, 265 + idx * 30)
                )

            draw_center_text(
                screen,
                "Press SPACE to race again",
                font,
                TEXT_COLOR,
                420
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
