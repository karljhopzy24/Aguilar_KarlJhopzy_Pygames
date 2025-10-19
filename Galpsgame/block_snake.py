import pygame
import random
import math
import colorsys
import numpy

pygame.init()

def play_death_beep():
    sample_rate = 44100
    duration = 0.18
    freq = 180
    t = numpy.linspace(0, duration, int(sample_rate * duration), False)
    wave = 0.5 * numpy.sin(2 * numpy.pi * freq * t) * (1 - t/duration)
    arr = numpy.array(wave * 32767, dtype=numpy.int16)
    stereo_arr = numpy.column_stack((arr, arr))
    sound = pygame.sndarray.make_sound(stereo_arr)
    sound.play()

def play_eat_beep():
    sample_rate = 44100
    duration = 0.08
    freq = 660
    t = numpy.linspace(0, duration, int(sample_rate * duration), False)
    wave = 0.5 * numpy.sin(2 * numpy.pi * freq * t)
    arr = numpy.array(wave * 32767, dtype=numpy.int16)
    stereo_arr = numpy.column_stack((arr, arr))
    sound = pygame.sndarray.make_sound(stereo_arr)
    sound.play()

def play_powerup_beep():
    sample_rate = 44100
    duration = 0.09
    freq = 900
    t = numpy.linspace(0, duration, int(sample_rate * duration), False)
    wave = 0.5 * numpy.sin(2 * numpy.pi * freq * t)
    arr = numpy.array(wave * 32767, dtype=numpy.int16)
    stereo_arr = numpy.column_stack((arr, arr))
    sound = pygame.sndarray.make_sound(stereo_arr)
    sound.play()

def draw_traveling_background(surface, WIDTH, HEIGHT, tick, biome="space", scroll_offset=0):
    if biome == "space":
        # Deep space gradient
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = int(5 * (1 - ratio) + 25 * ratio)
            g = int(5 * (1 - ratio) + 15 * ratio)
            b = int(30 * (1 - ratio) + 60 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))
        # Moving stars
        for i in range(20):
            star_x = (i * 50 + scroll_offset) % WIDTH
            star_y = (i * 37 + tick//3) % HEIGHT
            pygame.draw.circle(surface, (255, 255, 255), (star_x, star_y), 2)
        # Nebula clouds
        for i in range(3):
            cloud_x = (i * 200 + scroll_offset//2) % (WIDTH + 100) - 50
            cloud_y = 100 + i * 150
            pygame.draw.circle(surface, (80, 0, 120, 50), (cloud_x, cloud_y), 80)
    elif biome == "ocean":
        # Ocean gradient
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = int(0 * (1 - ratio) + 30 * ratio)
            g = int(50 * (1 - ratio) + 100 * ratio)
            b = int(150 * (1 - ratio) + 200 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))
        # Moving waves
        for i in range(0, WIDTH + 60, 60):
            wave_x = (i + scroll_offset) % (WIDTH + 60)
            wave_height = 20 + int(10 * math.sin(tick/20 + i/30))
            pygame.draw.ellipse(surface, (0, 80, 150), (wave_x-30, HEIGHT-wave_height-50, 60, wave_height))
    elif biome == "forest":
        # Forest gradient
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = int(20 * (1 - ratio) + 40 * ratio)
            g = int(60 * (1 - ratio) + 120 * ratio)
            b = int(20 * (1 - ratio) + 40 * ratio)
            pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))
        # Moving trees
        for i in range(0, WIDTH + 80, 80):
            tree_x = (i + scroll_offset//2) % (WIDTH + 80)
            pygame.draw.rect(surface, (101, 67, 33), (tree_x-5, HEIGHT-80, 10, 40))
            pygame.draw.circle(surface, (34, 139, 34), (tree_x, HEIGHT-60), 25)

def draw_cosmic_snake_segment(surface, x, y, cell, tick, is_head=False, biome="space", segment_index=0):
    # Biome-adaptive colors with better contrast
    if biome == "space":
        base_color = (0, 100, 255)     # Bright cosmic blue
        glow_color = (100, 200, 255)
        accent_color = (255, 255, 255)
    elif biome == "ocean":
        base_color = (0, 120, 180)     # Deep ocean blue
        glow_color = (50, 180, 255)
        accent_color = (255, 255, 255)
    elif biome == "forest":
        base_color = (50, 150, 50)     # Forest green
        glow_color = (100, 255, 100)
        accent_color = (255, 255, 255)
    
    # Enhanced body with clear borders
    pygame.draw.rect(surface, (0, 0, 0), (x-3, y-3, cell+6, cell+6), border_radius=10)  # Black outline
    pygame.draw.rect(surface, glow_color, (x-1, y-1, cell+2, cell+2), border_radius=8)  # Glow
    pygame.draw.rect(surface, base_color, (x+1, y+1, cell-2, cell-2), border_radius=6)  # Main body
    
    # Add segment pattern for better visibility
    pygame.draw.rect(surface, accent_color, (x+3, y+3, cell-6, 2))  # Top stripe
    pygame.draw.rect(surface, accent_color, (x+3, y+cell-5, cell-6, 2))  # Bottom stripe
    
    if is_head:
        # Larger, more visible eyes
        eye_size = 6
        pygame.draw.circle(surface, (255, 255, 255), (x + 7, y + 7), eye_size)
        pygame.draw.circle(surface, (255, 255, 255), (x + cell - 7, y + 7), eye_size)
        pygame.draw.circle(surface, (0, 0, 0), (x + 7, y + 7), 3)
        pygame.draw.circle(surface, (0, 0, 0), (x + cell - 7, y + 7), 3)
        
        # Mouth
        pygame.draw.arc(surface, (255, 100, 100), (x+5, y+10, cell-10, 8), 0, 3.14, 2)
        
        # Enhanced cosmic glow around head
        pygame.draw.circle(surface, (*glow_color, 150), (x + cell//2, y + cell//2), cell//2 + 8, 4)

def draw_cosmic_energy_orb(surface, x, y, cell, tick):
    # Enhanced pulsing energy orb with clear visibility
    pulse = 1 + 0.4 * math.sin(tick / 8)
    
    # Black outline for better visibility
    pygame.draw.circle(surface, (0, 0, 0), (x + cell//2, y + cell//2), int(cell//2 * pulse) + 3)
    
    # Outer glow
    pygame.draw.circle(surface, (255, 255, 100), (x + cell//2, y + cell//2), int(cell//2 * pulse) + 1)
    
    # Core orb with gradient effect
    core_color = (255, 220, 0)  # Bright yellow
    pygame.draw.circle(surface, core_color, (x + cell//2, y + cell//2), int(cell//3 * pulse))
    pygame.draw.circle(surface, (255, 255, 255), (x + cell//2, y + cell//2), int(cell//5 * pulse))
    
    # Enhanced rotating orbital particles
    for i in range(6):
        angle = tick/12 + i * math.pi/3
        orbit_x = x + cell//2 + int(cell//2 * math.cos(angle) * pulse)
        orbit_y = y + cell//2 + int(cell//2 * math.sin(angle) * pulse)
        pygame.draw.circle(surface, (255, 255, 255), (orbit_x, orbit_y), 4)
        pygame.draw.circle(surface, (255, 200, 0), (orbit_x, orbit_y), 2)

def get_cycled_color(t, offset=0):
    h = (t + offset) % 1.0
    r, g, b = [int(x*255) for x in colorsys.hsv_to_rgb(h, 1, 1)]
    return (r, g, b)

def show_achievement(surface, text, tick):
    font = pygame.font.SysFont("comicsans", 28, bold=True)
    color = get_cycled_color(tick/60, 0.5)
    surf = font.render(text, True, color)
    pygame.draw.rect(surface, (0,0,0,180), (60, 120, 280, 60), border_radius=16)
    surface.blit(surf, (200-surf.get_width()//2, 150-surf.get_height()//2))

def run(SCREEN, CLOCK):
    WIDTH, HEIGHT = SCREEN.get_size()
    pygame.mixer.music.stop()
    try:
        pygame.mixer.music.load("assets/sounds/snakesnake.mp3")
        pygame.mixer.music.play(-1)
    except:
        pass  # Continue without music if file not found
    font = pygame.font.SysFont("comicsans", 32, bold=True)

    grid_size = 25
    cell = 20  # Larger cells for better visibility
    snake = [(grid_size//2, grid_size//2)]
    direction = (1, 0)
    food_pos = (random.randint(2, grid_size-3), random.randint(2, grid_size-3))
    
    # Traveling system
    biomes = ["space", "ocean", "forest"]
    current_biome = 0
    biome_progress = 0
    scroll_offset = 0
    distance_traveled = 0
    visited_biomes = set(["space"])  # Track visited biomes
    
    # Enhanced game state
    particles = []
    grow = 0
    tick = 0
    level = 1
    combo_count = 0
    combo_timer = 0
    achievements = {"travel_1000":False, "visit_all_biomes":False, "cosmic_length":False}
    achievement_tick = 0
    achievement_text = ""
    shake_timer = 0
    
    # Enhanced gameplay elements
    obstacles = []
    powerups = []
    cosmic_portals = []
    energy_trails = []
    invincible_timer = 0
    speed_boost = 0
    portal_cooldown = 0

    running = True
    while running:
        tick += 1
        if shake_timer > 0:
            offset_x = random.randint(-5,5)
            offset_y = random.randint(-5,5)
            shake_timer -= 1
        else:
            offset_x = offset_y = 0

        # Update traveling mechanics
        scroll_offset += 2 + len(snake) // 10  # Faster as snake grows
        distance_traveled += 1
        
        # Biome transitions every 500 distance units
        if distance_traveled % 500 == 0 and distance_traveled > 0:
            current_biome = (current_biome + 1) % len(biomes)
            visited_biomes.add(biomes[current_biome])  # Track visited biomes
            shake_timer = 30  # Transition effect
            
        bg = pygame.Surface((WIDTH, HEIGHT))
        draw_traveling_background(bg, WIDTH, HEIGHT, tick, biomes[current_biome], scroll_offset)
        SCREEN.blit(bg, (0, 0))

        # Input
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return "menu"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP and direction!=(0,1):
                    direction = (0,-1)
                elif event.key == pygame.K_DOWN and direction!=(0,-1):
                    direction = (0,1)
                elif event.key == pygame.K_LEFT and direction!=(1,0):
                    direction = (-1,0)
                elif event.key == pygame.K_RIGHT and direction!=(-1,0):
                    direction = (1,0)
                elif event.key == pygame.K_TAB:
                    skin = (skin+1)%3

        # Spawn obstacles periodically
        if len(snake) > 10 and random.randint(0, 200) == 0 and len(obstacles) < 5:
            while True:
                ox, oy = random.randint(2, grid_size-3), random.randint(2, grid_size-3)
                if (ox, oy) not in snake and (ox, oy) != food_pos:
                    obstacles.append((ox, oy))
                    break
                    
        # Spawn power-ups
        if random.randint(0, 300) == 0 and len(powerups) < 2:
            while True:
                px, py = random.randint(1, grid_size-2), random.randint(1, grid_size-2)
                if (px, py) not in snake and (px, py) != food_pos and (px, py) not in obstacles:
                    ptype = random.choice(["invincible", "speed", "multiplier", "shrink"])
                    powerups.append([px, py, ptype, 300])  # x, y, type, duration
                    break
                    
        # Spawn boss every 20 length
        if len(snake) % 20 == 0 and len(snake) > 0 and boss is None and len(snake) != boss_timer:
            boss_timer = len(snake)
            boss_hp = 15 + len(snake) // 5
            boss_max_hp = boss_hp
            while True:
                bx, by = random.randint(3, grid_size-4), random.randint(3, grid_size-4)
                if (bx, by) not in snake and (bx, by) != food_pos:
                    boss = [bx, by, 0]  # x, y, move_timer
                    break

        # Move snake
        head_x, head_y = snake[0]
        new_head = (head_x+direction[0], head_y+direction[1])

        # Warning if near edge
        warning = (new_head[0] < 2 or new_head[0] > grid_size-3 or new_head[1] < 2 or new_head[1] > grid_size-3)

        # Die if hit edge (unless invincible)
        if not (0<=new_head[0]<grid_size) or not (0<=new_head[1]<grid_size):
            if invincible_timer > 0:
                # Wrap around when invincible
                new_head = (new_head[0] % grid_size, new_head[1] % grid_size)
            else:
                pygame.mixer.stop()
                play_death_beep()
                show_achievement(SCREEN, "You hit the wall!", tick)
                pygame.display.update()
                pygame.time.wait(1200)
                return "menu"

        snake.insert(0, new_head)
        
        # Check collision with self (unless invincible)
        if new_head in snake[1:] and invincible_timer == 0:
            pygame.mixer.stop()
            play_death_beep()
            show_achievement(SCREEN, "You hit yourself!", tick)
            pygame.display.update()
            pygame.time.wait(1200)
            return "menu"
            
        # Check collision with obstacles (unless invincible)
        if new_head in obstacles and invincible_timer == 0:
            pygame.mixer.stop()
            play_death_beep()
            show_achievement(SCREEN, "You hit an obstacle!", tick)
            pygame.display.update()
            pygame.time.wait(1200)
            return "menu"

        # Eat food
        if new_head == food_pos:
            play_eat_beep()
            while True:
                new_food = (random.randint(0,grid_size-1), random.randint(0,grid_size-1))
                if new_food not in snake and new_food not in obstacles:
                    food_pos = new_food
                    break
            for _ in range(16):
                angle = random.uniform(0, 2*math.pi)
                speed = random.uniform(2, 4)
                particles.append([
                    new_head[0]*cell+cell//2,
                    new_head[1]*cell+cell//2,
                    math.cos(angle)*speed,
                    math.sin(angle)*speed,
                    random.randint(10,18)
                ])
            grow += 1
            combo_count += score_multiplier
            combo_timer = 60
        else:
            if grow > 0:
                grow -= 1
            else:
                snake.pop()
                
        # Check power-up collection
        for p in powerups[:]:
            if new_head == (p[0], p[1]):
                play_powerup_beep()
                if p[2] == "invincible":
                    invincible_timer = 180  # 3 seconds
                elif p[2] == "speed":
                    speed_boost = 120  # 2 seconds
                elif p[2] == "multiplier":
                    score_multiplier = 2
                    multiplier_timer = 300  # 5 seconds
                elif p[2] == "shrink" and len(snake) > 3:
                    # Remove 3 segments
                    for _ in range(min(3, len(snake)-1)):
                        if snake:
                            snake.pop()
                powerups.remove(p)
                
        # Boss collision
        if boss and new_head == (boss[0], boss[1]) and invincible_timer == 0:
            pygame.mixer.stop()
            play_death_beep()
            show_achievement(SCREEN, "Boss defeated you!", tick)
            pygame.display.update()
            pygame.time.wait(1200)
            return "menu"

        # Food movement (starts stationary, moves faster as snake grows)
        if len(snake) > 5:
            food_speed = max(2, 12 - len(snake)//5)
            food_move_timer += 1
            if food_move_timer >= food_speed:
                food_move_timer = 0
                possible_dirs = [(1,0),(-1,0),(0,1),(0,-1)]
                random.shuffle(possible_dirs)
                for d in possible_dirs:
                    fx, fy = food_pos[0]+d[0], food_pos[1]+d[1]
                    if 0<=fx<grid_size and 0<=fy<grid_size and (fx,fy) not in snake and (fx,fy) not in obstacles:
                        food_pos = (fx, fy)
                        break
                        
        # Boss movement
        if boss:
            boss[2] += 1
            if boss[2] >= 30:  # Move every 30 ticks
                boss[2] = 0
                possible_dirs = [(1,0),(-1,0),(0,1),(0,-1)]
                random.shuffle(possible_dirs)
                for d in possible_dirs:
                    bx, by = boss[0]+d[0], boss[1]+d[1]
                    if 2<=bx<grid_size-2 and 2<=by<grid_size-2 and (bx,by) not in snake and (bx,by) != food_pos:
                        boss[0], boss[1] = bx, by
                        break
                        
        # Update timers
        if invincible_timer > 0:
            invincible_timer -= 1
        if speed_boost > 0:
            speed_boost -= 1
        if multiplier_timer > 0:
            multiplier_timer -= 1
        else:
            score_multiplier = 1
            
        # Update power-up durations
        for p in powerups[:]:
            p[3] -= 1
            if p[3] <= 0:
                powerups.remove(p)

        # Particles
        for p in particles:
            p[0] += random.uniform(-2,2)
            p[1] += random.uniform(-2,2)
            p[4] -= 1
        particles = [p for p in particles if p[4] > 0]
        for p in particles:
            pygame.draw.circle(SCREEN, (255,255,0), (int(p[0]+offset_x), int(p[1]+offset_y)), max(1,p[4]//3))
            pygame.draw.circle(SCREEN, (255,255,255), (int(p[0]+offset_x), int(p[1]+offset_y)), max(1,p[4]//6))

        # Draw obstacles
        for ox, oy in obstacles:
            pygame.draw.rect(SCREEN, (100, 50, 50), (ox*cell+offset_x, oy*cell+offset_y, cell, cell))
            pygame.draw.rect(SCREEN, (150, 100, 100), (ox*cell+offset_x+2, oy*cell+offset_y+2, cell-4, cell-4), 2)
            
        # Draw power-ups
        for p in powerups:
            colors = {"invincible": (255, 255, 0), "speed": (0, 255, 0), "multiplier": (255, 0, 255), "shrink": (0, 255, 255)}
            color = colors.get(p[2], (255, 255, 255))
            pygame.draw.circle(SCREEN, color, (p[0]*cell+cell//2+offset_x, p[1]*cell+cell//2+offset_y), cell//2)
            pygame.draw.circle(SCREEN, (255, 255, 255), (p[0]*cell+cell//2+offset_x, p[1]*cell+cell//2+offset_y), cell//4)
            
        # Draw boss
        if boss:
            boss_color = (200, 0, 0)
            pygame.draw.rect(SCREEN, boss_color, (boss[0]*cell+offset_x, boss[1]*cell+offset_y, cell*2, cell*2))
            pygame.draw.rect(SCREEN, (255, 100, 100), (boss[0]*cell+offset_x+2, boss[1]*cell+offset_y+2, cell*2-4, cell*2-4), 3)
            
            # Boss HP bar
            bar_width = 100
            bar_height = 10
            bar_x = WIDTH//2 - bar_width//2
            bar_y = 50
            pygame.draw.rect(SCREEN, (100, 0, 0), (bar_x, bar_y, bar_width, bar_height))
            hp_ratio = boss_hp / boss_max_hp
            pygame.draw.rect(SCREEN, (255, 0, 0), (bar_x, bar_y, bar_width * hp_ratio, bar_height))
            pygame.draw.rect(SCREEN, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)
            
            boss_text = font.render(f"BOSS HP: {boss_hp}", True, (255, 255, 255))
            SCREEN.blit(boss_text, (WIDTH//2 - boss_text.get_width()//2, 25))

        # Draw energy trails
        for trail in energy_trails:
            trail[2] -= 1  # Fade
            if trail[2] > 0:
                alpha = trail[2] * 5
                pygame.draw.circle(SCREEN, (*trail[3], min(255, alpha)), (trail[0]+offset_x, trail[1]+offset_y), trail[2]//3)
        energy_trails = [t for t in energy_trails if t[2] > 0]
        
        # Add energy trail from snake head
        if len(snake) > 0:
            head_x, head_y = snake[0]
            energy_trails.append([head_x*cell+cell//2, head_y*cell+cell//2, 20, (100, 200, 255)])
        
        # Draw cosmic portals
        for portal in cosmic_portals:
            portal_x, portal_y, portal_timer = portal
            portal_size = 15 + int(5 * math.sin(tick/10))
            pygame.draw.circle(SCREEN, (255, 100, 255), (portal_x*cell+cell//2+offset_x, portal_y*cell+cell//2+offset_y), portal_size)
            pygame.draw.circle(SCREEN, (255, 255, 255), (portal_x*cell+cell//2+offset_x, portal_y*cell+cell//2+offset_y), portal_size-5, 2)
        
        # Draw snake with cosmic effects
        for i, s in enumerate(snake):
            if invincible_timer > 0 and tick % 8 < 4:  # Flashing when invincible
                continue
            is_head = (i == 0)
            draw_cosmic_snake_segment(SCREEN, s[0]*cell+offset_x, s[1]*cell+offset_y, cell, tick, is_head, biomes[current_biome], i)
        
        # Draw cosmic energy orb (food)
        draw_cosmic_energy_orb(SCREEN, food_pos[0]*cell+offset_x, food_pos[1]*cell+offset_y, cell, tick)

        # Draw warning border and text
        if warning:
            border_color = (255,0,0) if tick%10<5 else (255,128,0)
            pygame.draw.rect(SCREEN, border_color, (0,0,grid_size*cell,grid_size*cell), 6)
            warn_font = pygame.font.SysFont("comicsans", 28, bold=True)
            warn_text = warn_font.render("WARNING: Edge! Don't touch!", True, border_color)
            SCREEN.blit(warn_text, (WIDTH//2-warn_text.get_width()//2, 10))

        # Clear UI with better contrast and instructions
        # Background for UI elements
        pygame.draw.rect(SCREEN, (0, 0, 0, 180), (5, 5, 300, 120), border_radius=10)
        
        distance_text = font.render(f"🚀 Distance: {distance_traveled}", True, (255, 255, 255))
        SCREEN.blit(distance_text, (10, 10))
        
        current_biome_name = biomes[current_biome]
        biome_color = (100, 200, 255) if current_biome_name == "space" else (50, 180, 255) if current_biome_name == "ocean" else (100, 255, 100)
        biome_text = font.render(f"🌍 Biome: {current_biome_name.title()}", True, biome_color)
        SCREEN.blit(biome_text, (10, 35))
        
        level_text = font.render(f"⭐ Length: {len(snake)} segments", True, (255, 255, 100))
        SCREEN.blit(level_text, (10, 60))
        
        # Victory condition display
        victory_text = font.render(f"🎯 Goal: Reach 75 length OR 2000 distance", True, (255, 200, 100))
        SCREEN.blit(victory_text, (10, 85))
        
        # Controls reminder
        controls_bg = pygame.Rect(WIDTH//2 - 200, HEIGHT - 60, 400, 50)
        pygame.draw.rect(SCREEN, (0, 0, 0, 200), controls_bg, border_radius=8)
        controls_text = font.render("🎮 Use ARROW KEYS to move • Collect ENERGY ORBS • Travel through biomes!", True, (255, 255, 255))
        SCREEN.blit(controls_text, (WIDTH//2 - controls_text.get_width()//2, HEIGHT - 45))
        
        # Power-up status display
        if invincible_timer > 0:
            inv_bg = pygame.Rect(WIDTH - 250, 10, 240, 25)
            pygame.draw.rect(SCREEN, (0, 0, 0, 180), inv_bg, border_radius=5)
            inv_text = font.render(f"⚡ COSMIC SHIELD: {invincible_timer//60+1}s", True, (255, 255, 0))
            SCREEN.blit(inv_text, (WIDTH - 245, 15))
            
        if speed_boost > 0:
            speed_bg = pygame.Rect(WIDTH - 250, 40, 240, 25)
            pygame.draw.rect(SCREEN, (0, 0, 0, 180), speed_bg, border_radius=5)
            speed_text = font.render(f"🚀 WARP SPEED: {speed_boost//60+1}s", True, (0, 255, 255))
            SCREEN.blit(speed_text, (WIDTH - 245, 45))
            
        if combo_timer > 0:
            combo_text = font.render(f"Combo: {combo_count}x", True, (255,255,0))
            SCREEN.blit(combo_text, (WIDTH-180, 110))
            combo_timer -= 1
            
        # Cosmic achievements
        if not achievements["travel_1000"] and distance_traveled >= 1000:
            achievements["travel_1000"] = True
            achievement_text = "🌟 Cosmic Traveler - 1000 Distance!"
            achievement_tick = 180
        if not achievements["visit_all_biomes"] and current_biome >= 2:
            achievements["visit_all_biomes"] = True
            achievement_text = "🌍 Dimension Walker - All Biomes Visited!"
            achievement_tick = 180
        if not achievements["cosmic_length"] and len(snake) >= 50:
            achievements["cosmic_length"] = True
            achievement_text = "🐍 Cosmic Serpent - Length 50!"
            achievement_tick = 180
            
        if achievement_tick > 0:
            show_achievement(SCREEN, achievement_text, tick)
            achievement_tick -= 1

        pygame.display.update()
        game_speed = 10 + level*2
        if speed_boost > 0:
            game_speed += 5
        CLOCK.tick(game_speed)
        
        # Victory condition check
        if len(snake) >= 75 or distance_traveled >= 2000:
            pygame.mixer.music.stop()
            
            # Victory screen with clear background
            victory_bg = pygame.Rect(50, HEIGHT//2 - 100, WIDTH - 100, 200)
            pygame.draw.rect(SCREEN, (0, 0, 0, 220), victory_bg, border_radius=15)
            pygame.draw.rect(SCREEN, (255, 215, 0), victory_bg, 5, border_radius=15)
            
            victory_font = pygame.font.SysFont("comicsans", 48, bold=True)
            victory_text = victory_font.render("🌟 COSMIC MASTERY ACHIEVED! 🌟", True, (255, 255, 0))
            SCREEN.blit(victory_text, (WIDTH//2 - victory_text.get_width()//2, HEIGHT//2 - 70))
            
            reason = "Maximum Length!" if len(snake) >= 75 else "Ultimate Distance!"
            reason_text = font.render(f"Victory Condition: {reason}", True, (100, 255, 100))
            SCREEN.blit(reason_text, (WIDTH//2 - reason_text.get_width()//2, HEIGHT//2 - 30))
            
            stats_text = font.render(f"Final Stats - Length: {len(snake)} | Distance: {distance_traveled} | Biomes Visited: {len(visited_biomes)}", True, (255, 255, 255))
            SCREEN.blit(stats_text, (WIDTH//2 - stats_text.get_width()//2, HEIGHT//2))
            
            continue_text = font.render("Press ESC to return to menu", True, (255, 200, 100))
            SCREEN.blit(continue_text, (WIDTH//2 - continue_text.get_width()//2, HEIGHT//2 + 40))
            
            pygame.display.update()
            
            # Wait for ESC key
            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        return "menu"
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            waiting = False
                CLOCK.tick(60)
            return "menu"