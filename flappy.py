import pygame
import requests
import sys
import random

# -----------------------------
# WEATHER
# -----------------------------
LAT = 25.7617
LON = -80.1918

def get_miami_weather():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": LAT,
        "longitude": LON,
        "current_weather": True
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get("current_weather", {})
    except Exception as e:
        print("Weather fetch failed:", e)
        return {}

def weather_code_to_theme(code):
    # Open-Meteo weather codes simplified
    # Clear
    if code in [0]:
        return {
            "name": "Clear",
            "bg": (135, 206, 235)  # sky blue
        }
    # Partly cloudy / cloudy
    elif code in [1, 2, 3]:
        return {
            "name": "Cloudy",
            "bg": (180, 200, 220)
        }
    # Fog
    elif code in [45, 48]:
        return {
            "name": "Fog",
            "bg": (190, 190, 190)
        }
    # Drizzle / rain
    elif code in [51, 53, 55, 61, 63, 65, 80, 81, 82]:
        return {
            "name": "Rain",
            "bg": (100, 120, 160)
        }
    # Thunderstorm
    elif code in [95, 96, 99]:
        return {
            "name": "Storm",
            "bg": (70, 70, 90)
        }
    # Default
    else:
        return {
            "name": "Default",
            "bg": (150, 200, 255)
        }

# -----------------------------
# GAME SETUP
# -----------------------------
pygame.init()

WIDTH = 400
HEIGHT = 600
GROUND_HEIGHT = 100

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Weather Flappy Bird")

clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 48)

# Bird
bird_x = 80
bird_y = HEIGHT // 2
bird_radius = 20
bird_velocity = 0
gravity = 0.5
jump_strength = -8

# Pipes
pipe_width = 60
pipe_gap = 160
pipe_speed = 3
pipes = []
pipe_spawn_timer = 0
pipe_spawn_delay = 1500  # ms

score = 0
game_over = False

# Weather theme
weather = get_miami_weather()
weather_code = weather.get("weathercode", -1)
theme = weather_code_to_theme(weather_code)
bg_color = theme["bg"]
weather_name = theme["name"]

def reset_game():
    global bird_y, bird_velocity, pipes, score, game_over, pipe_spawn_timer
    bird_y = HEIGHT // 2
    bird_velocity = 0
    pipes = []
    score = 0
    game_over = False
    pipe_spawn_timer = pygame.time.get_ticks()

def create_pipe():
    gap_y = random.randint(120, HEIGHT - GROUND_HEIGHT - 120)
    top_pipe = pygame.Rect(WIDTH, 0, pipe_width, gap_y - pipe_gap // 2)
    bottom_pipe = pygame.Rect(
        WIDTH,
        gap_y + pipe_gap // 2,
        pipe_width,
        HEIGHT - GROUND_HEIGHT - (gap_y + pipe_gap // 2)
    )
    return top_pipe, bottom_pipe

def draw_bird():
    pygame.draw.circle(screen, (255, 255, 0), (bird_x, int(bird_y)), bird_radius)
    pygame.draw.circle(screen, (0, 0, 0), (bird_x + 8, int(bird_y - 5)), 3)

def draw_pipes():
    for top_pipe, bottom_pipe, passed in pipes:
        pygame.draw.rect(screen, (34, 177, 76), top_pipe)
        pygame.draw.rect(screen, (34, 177, 76), bottom_pipe)

def move_pipes():
    global score
    for pipe in pipes:
        pipe[0].x -= pipe_speed
        pipe[1].x -= pipe_speed

    # Remove off-screen pipes
    pipes[:] = [pipe for pipe in pipes if pipe[0].x + pipe_width > 0]

    # Score when bird passes pipe
    for pipe in pipes:
        if not pipe[2] and pipe[0].x + pipe_width < bird_x:
            pipe[2] = True
            score += 1

def check_collision():
    bird_rect = pygame.Rect(
        bird_x - bird_radius,
        int(bird_y) - bird_radius,
        bird_radius * 2,
        bird_radius * 2
    )

    # Ground / ceiling
    if bird_y + bird_radius >= HEIGHT - GROUND_HEIGHT or bird_y - bird_radius <= 0:
        return True

    # Pipes
    for top_pipe, bottom_pipe, passed in pipes:
        if bird_rect.colliderect(top_pipe) or bird_rect.colliderect(bottom_pipe):
            return True

    return False

def draw_ground():
    pygame.draw.rect(screen, (222, 184, 135), (0, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT))

def draw_text():
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))
    weather_text = font.render(f"Miami: {weather_name}", True, (255, 255, 255))
    screen.blit(score_text, (20, 20))
    screen.blit(weather_text, (20, 55))

def draw_game_over():
    text1 = big_font.render("Game Over", True, (255, 255, 255))
    text2 = font.render("Press SPACE to restart", True, (255, 255, 255))
    screen.blit(text1, (WIDTH // 2 - text1.get_width() // 2, HEIGHT // 2 - 50))
    screen.blit(text2, (WIDTH // 2 - text2.get_width() // 2, HEIGHT // 2 + 10))

reset_game()

# -----------------------------
# MAIN LOOP
# -----------------------------
while True:
    dt = clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if game_over:
                    reset_game()
                else:
                    bird_velocity = jump_strength

    if not game_over:
        bird_velocity += gravity
        bird_y += bird_velocity

        now = pygame.time.get_ticks()
        if now - pipe_spawn_timer > pipe_spawn_delay:
            top, bottom = create_pipe()
            pipes.append([top, bottom, False])
            pipe_spawn_timer = now

        move_pipes()

        if check_collision():
            game_over = True

    # Draw
    screen.fill(bg_color)
    draw_pipes()
    draw_ground()
    draw_bird()
    draw_text()

    if game_over:
        draw_game_over()

    pygame.display.flip()
