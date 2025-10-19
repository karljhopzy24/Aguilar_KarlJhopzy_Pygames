import pygame
import sys
import random
import math

pygame.init()  # <-- Add this at the top

def draw_gradient(surface, color1, color2):
    WIDTH, HEIGHT = surface.get_size()
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))

def run(SCREEN, CLOCK, hard_mode_unlocked=False):
    WIDTH, HEIGHT = SCREEN.get_size()
    pygame.mixer.music.stop()
    pygame.mixer.music.load("assets/sounds/menu_music.mp3")
    pygame.mixer.music.play(-1)

    try:
        title_font = pygame.font.Font(pygame.font.match_font('impact'), 56)  # Reduced size for better fit
    except:
        title_font = pygame.font.SysFont("comicsans", 56, bold=True)
    small_font = pygame.font.SysFont("comicsans", 32)
    info_font = pygame.font.SysFont("arial", 24, bold=True)

    # Game selection menu
    games = [
        ("Face Shooter", "←/→ move, SPACE shoot, defeat bosses!"),
        ("Rocket Escape", "←/→ move, N nitro, survive the chaos!"),
        ("Blade Guardians", "Arrows/WASD move, TAB blade style, epic bosses!"),
    ]
    
    if hard_mode_unlocked:
        games.append(("Blade Guardians HARD", "EXTREME MODE - Double enemies, epic bosses!"))
    
    selected = 0

    background = pygame.Surface((WIDTH, HEIGHT))
    draw_gradient(background, (120, 180, 255), (40, 80, 160))

    sun = pygame.Surface((80, 80), pygame.SRCALPHA)
    pygame.draw.circle(sun, (255, 255, 80), (40, 40), 40)
    sun_angle = 0

    clouds = []
    for i in range(5):
        cloud = pygame.Surface((120, 60), pygame.SRCALPHA)
        pygame.draw.ellipse(cloud, (255, 255, 255, 180), (0, 0, 120, 60))
        clouds.append([cloud, random.randint(0, WIDTH), random.randint(50, 200), random.randint(1, 3)])

    sparkles = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(2, 5), random.randint(30, 60)] for _ in range(20)]

    title = "Galps Multiverse"
    title_colors = [(255, 255, 255), (255, 200, 80), (80, 200, 255), (255, 80, 180)]
    title_wave = 0

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(games)
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(games)
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    pygame.mixer.music.stop()
                    game_name = games[selected][0]
                    if game_name == "Blade Guardians HARD":
                        return "blade_guardians_hard"
                    return game_name.lower().replace(" ", "_")

        SCREEN.blit(background, (0, 0))

        sun_angle += 2
        for i in range(8):
            angle = math.radians(sun_angle + i * 45)
            x = WIDTH - 80 + int(60 * math.cos(angle))
            y = 80 + int(60 * math.sin(angle))
            pygame.draw.line(SCREEN, (255, 255, 180), (WIDTH - 80, 80), (x, y), 4)
        SCREEN.blit(sun, (WIDTH - 120, 40))

        for cloud in clouds:
            SCREEN.blit(cloud[0], (cloud[1], cloud[2]))
            cloud[1] -= cloud[3]
            if cloud[1] < -120:
                cloud[1] = WIDTH
                cloud[2] = random.randint(50, 200)

        for sparkle in sparkles:
            sparkle[3] -= 1
            if sparkle[3] <= 0:
                sparkle[0] = random.randint(0, WIDTH)
                sparkle[1] = random.randint(0, HEIGHT)
                sparkle[2] = random.randint(2, 5)
                sparkle[3] = random.randint(30, 60)
            pygame.draw.circle(SCREEN, (255, 255, 255), (sparkle[0], sparkle[1]), sparkle[2])

        # Animated title (fixed spacing)
        title_wave += 0.1
        x_cursor = WIDTH // 2 - sum([title_font.size(c)[0] for c in title]) // 2
        for i, char in enumerate(title):
            color = title_colors[i % len(title_colors)]
            offset = int(8 * math.sin(title_wave + i * 0.5))
            char_surf = title_font.render(char, True, color)
            SCREEN.blit(char_surf, (x_cursor, HEIGHT // 6 + offset))
            x_cursor += title_font.size(char)[0]

        # Game selection
        for idx, (gname, gdesc) in enumerate(games):
            if "HARD" in gname:
                color = (255,100,100) if idx == selected else (180,100,100)
            else:
                color = (255,255,0) if idx == selected else (200,200,200)
            surf = small_font.render(gname, True, color)
            SCREEN.blit(surf, (WIDTH//2 - surf.get_width()//2, HEIGHT//2 + idx*45))
            if idx == selected:
                desc = info_font.render(gdesc, True, (255,255,255))
                SCREEN.blit(desc, (WIDTH//2 - desc.get_width()//2, HEIGHT//2 + idx*45 + 32))
                
        # Hard mode unlock message
        if hard_mode_unlocked:
            unlock_text = info_font.render("🔥 HARD MODE UNLOCKED! 🔥", True, (255,100,100))
            SCREEN.blit(unlock_text, (WIDTH//2 - unlock_text.get_width()//2, HEIGHT//2 - 80))

        play_text = small_font.render("↑/↓ select, ENTER play", True, (200, 200, 200))
        SCREEN.blit(play_text, (WIDTH // 2 - play_text.get_width() // 2, HEIGHT - 80))
        
        if not hard_mode_unlocked:
            hint_text = info_font.render("Complete Stage 3 in Blade Guardians to unlock HARD MODE!", True, (150, 150, 255))
            SCREEN.blit(hint_text, (WIDTH // 2 - hint_text.get_width() // 2, HEIGHT - 50))

        pygame.display.update()
        CLOCK.tick(60)

