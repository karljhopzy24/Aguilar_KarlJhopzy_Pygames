import pygame
import random
import time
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

def draw_gradient(surface, color1, color2, WIDTH, HEIGHT):
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))

def draw_rocket(surface, x, y, tick, skin=0):
    if skin == 1:
        pygame.draw.rect(surface, (200,200,220), (x+10, y+10, 20, 40), border_radius=8)
        for i in range(5):
            pygame.draw.line(surface, (255,80,80), (x+10, y+10+i*8), (x+30, y+10+i*8), 2)
    elif skin == 2:
        pygame.draw.polygon(surface, (255,255,80), [(x+20, y), (x+40, y+60), (x, y+60)])
    else:
        pygame.draw.rect(surface, (200,200,220), (x+10, y+10, 20, 40), border_radius=8)
        pygame.draw.polygon(surface, (255,80,80), [(x+10, y+10), (x+30, y+10), (x+20, y)])
        pygame.draw.polygon(surface, (80,200,255), [(x+10, y+50), (x, y+60), (x+10, y+60)])
        pygame.draw.polygon(surface, (80,200,255), [(x+30, y+50), (x+40, y+60), (x+30, y+60)])
        pygame.draw.circle(surface, (255,255,255), (x+20, y+25), 6)
    flame_len = 10 + int(6*math.sin(tick/5))
    pygame.draw.polygon(surface, (255,180,0), [(x+15, y+50), (x+25, y+50), (x+20, y+50+flame_len)])

def draw_food(surface, x, y, tick):
    pygame.draw.circle(surface, (255,255,80), (x+15, y+15), 15)
    pygame.draw.circle(surface, (255,180,80), (x+15, y+15), 8)
    pygame.draw.circle(surface, (255,255,255), (x+15, y+15), 4)

def draw_pipe(surface, x, y, tick):
    pygame.draw.rect(surface, (80,200,80), (x, y, 40, 40), border_radius=8)
    pygame.draw.rect(surface, (0,120,0), (x+8, y+8, 24, 24), border_radius=6)

def draw_wreckingball(surface, x, y, tick):
    pygame.draw.circle(surface, (80,80,80), (x+20, y+20), 20)
    pygame.draw.circle(surface, (200,200,200), (x+20, y+20), 8)
    pygame.draw.line(surface, (120,120,120), (x+20, y), (x+20, y-20), 4)

def draw_boss(surface, x, y, hp, boss_type=0, tick=0):
    if boss_type == 0:  # Standard boss
        pygame.draw.rect(surface, (200,0,0), (x, y, 60, 60), border_radius=12)
        pygame.draw.rect(surface, (255,255,255), (x+10, y+10, 40, 40), 4, border_radius=8)
    elif boss_type == 1:  # Armored boss
        pygame.draw.rect(surface, (100,100,100), (x, y, 80, 80), border_radius=8)
        pygame.draw.rect(surface, (200,0,0), (x+10, y+10, 60, 60), border_radius=6)
        # Armor plates
        for i in range(4):
            angle = tick/20 + i * math.pi/2
            ax = x + 40 + math.cos(angle) * 35
            ay = y + 40 + math.sin(angle) * 35
            pygame.draw.rect(surface, (150,150,150), (ax-8, ay-8, 16, 16))
    elif boss_type == 2:  # Speed boss
        pygame.draw.polygon(surface, (255,100,0), [(x+30, y), (x+60, y+30), (x+30, y+60), (x, y+30)])
        pygame.draw.circle(surface, (255,200,0), (x+30, y+30), 20)
        # Speed trails
        for i in range(5):
            trail_y = y + 30 + i * 15
            pygame.draw.circle(surface, (255,150,0,100-i*20), (x+30, trail_y), 15-i*2)
    
    font = pygame.font.SysFont("comicsans", 20, bold=True)
    hp_text = font.render(f"HP:{hp}", True, (255,255,255))
    surface.blit(hp_text, (x+30-hp_text.get_width()//2, y+30-hp_text.get_height()//2))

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
    pygame.mixer.music.load("assets/sounds/runner_music.mp3")
    pygame.mixer.music.play(-1)
    nitro_sound = pygame.mixer.Sound("assets/sounds/nitro.mp3")
    font = pygame.font.SysFont("comicsans", 20, bold=True)  # Smaller font for cleaner UI

    stars = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(1, 3), random.randint(1, 3)] for _ in range(40)]

    player_x, player_y = WIDTH//2, HEIGHT-100
    speed = 6
    nitro = 0
    shield = 0
    slow_timer = 0
    obstacles = []
    foods = []
    start_time = time.time()
    flames = []
    boss = None
    boss_hp = 30
    tick = 0
    level = 1
    level_timer = 0
    powerups = []
    combo_count = 0
    combo_timer = 0
    achievements = {"survive_60":False, "defeat_3_bosses":False}
    achievement_tick = 0
    achievement_text = ""
    skin = 0
    shake_timer = 0
    boss_defeated = 0
    
    # Unique gravity and magnetic field system
    gravity_wells = []  # [x, y, strength, radius]
    magnetic_fields = []  # [x, y, polarity, strength]
    space_anomalies = []  # [x, y, type, timer]
    gravity_timer = 0

    running = True
    while running:
        tick += 1
        if shake_timer > 0:
            offset_x = random.randint(-5,5)
            offset_y = random.randint(-5,5)
            shake_timer -= 1
        else:
            offset_x = offset_y = 0

        background = pygame.Surface((WIDTH, HEIGHT))
        draw_gradient(background, (10, 10, 30), (40, 80, 160), WIDTH, HEIGHT)
        SCREEN.blit(background, (0, 0))

        for star in stars:
            pygame.draw.circle(SCREEN, (255,255,255), (star[0]+offset_x, star[1]+offset_y), star[2])
            star[1] += star[3]
            if star[1] > HEIGHT:
                star[0] = random.randint(0, WIDTH)
                star[1] = 0
                star[2] = random.randint(1, 3)
                star[3] = random.randint(1, 3)
        # Gravity wells and magnetic fields
        gravity_timer += 1
        if gravity_timer > 120 and len(gravity_wells) < 2:  # More frequent gravity wells
            gravity_wells.append([random.randint(50, WIDTH-50), random.randint(50, HEIGHT-200), random.uniform(0.8, 1.2), 40])
            gravity_timer = 0
            
        if random.randint(0, 240) == 0 and len(magnetic_fields) < 1:  # More frequent magnetic fields
            magnetic_fields.append([random.randint(80, WIDTH-80), random.randint(80, HEIGHT-150), random.choice([-1, 1]), 1.8])
            
        # Draw and update gravity wells
        for well in gravity_wells[:]:
            well[1] += 2  # Move down
            if well[1] > HEIGHT + 50:
                gravity_wells.remove(well)
                continue
            # Draw gravity well effect
            for ring in range(3):
                ring_radius = well[3] + ring * 15
                ring_alpha = 100 - ring * 30
                pygame.draw.circle(SCREEN, (100, 0, 200, ring_alpha), (int(well[0]+offset_x), int(well[1]+offset_y)), ring_radius, 3)
            # Core
            pygame.draw.circle(SCREEN, (150, 50, 255), (int(well[0]+offset_x), int(well[1]+offset_y)), 8)
            
        # Draw magnetic fields
        for field in magnetic_fields[:]:
            field[1] += 1.5
            if field[1] > HEIGHT + 50:
                magnetic_fields.remove(field)
                continue
            # Draw magnetic field lines
            field_color = (255, 100, 100) if field[2] > 0 else (100, 100, 255)
            for angle in range(0, 360, 30):
                rad = math.radians(angle + tick * 2)
                line_end_x = field[0] + math.cos(rad) * 60
                line_end_y = field[1] + math.sin(rad) * 30
                pygame.draw.line(SCREEN, field_color, (field[0]+offset_x, field[1]+offset_y), (line_end_x+offset_x, line_end_y+offset_y), 2)
            pygame.draw.circle(SCREEN, field_color, (int(field[0]+offset_x), int(field[1]+offset_y)), 12)
            
        for i in range(3):
            nebula_x = int(WIDTH/2 + math.sin(time.time()*0.5+i)*120)
            nebula_y = int(HEIGHT/3 + math.cos(time.time()*0.7+i)*80)
            pygame.draw.circle(SCREEN, (80,80,160,40), (nebula_x+offset_x, nebula_y+offset_y), 60)

        move_speed = 6 + level
        if slow_timer > 0:
            move_speed = 3 + level//2

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return "menu"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    player_x -= move_speed * 3
                if event.key == pygame.K_RIGHT:
                    player_x += move_speed * 3
                if event.key == pygame.K_UP:
                    player_y -= move_speed * 3
                if event.key == pygame.K_DOWN:
                    player_y += move_speed * 3
                if event.key == pygame.K_n and nitro > 0:
                    nitro -= 1
                    speed = 12
                    nitro_sound.play()
                    for _ in range(10):
                        flames.append([player_x+20, player_y+60, random.uniform(-2,2), random.uniform(2,6), random.randint(8,12)])
                if event.key == pygame.K_TAB:
                    skin = (skin+1)%3

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player_x -= move_speed
        if keys[pygame.K_RIGHT]:
            player_x += move_speed
        if keys[pygame.K_UP]:
            player_y -= move_speed
        if keys[pygame.K_DOWN]:
            player_y += move_speed
        # Apply gravity wells and magnetic fields to player
        for well in gravity_wells:
            distance = math.hypot(player_x + 20 - well[0], player_y + 30 - well[1])
            if distance < well[3] * 2:  # Within influence range
                force = well[2] / max(distance, 10)  # Avoid division by zero
                angle_to_well = math.atan2(well[1] - (player_y + 30), well[0] - (player_x + 20))
                player_x += math.cos(angle_to_well) * force
                player_y += math.sin(angle_to_well) * force
                
        for field in magnetic_fields:
            distance = math.hypot(player_x + 20 - field[0], player_y + 30 - field[1])
            if distance < 80:  # Within magnetic influence
                force = field[3] * field[2] / max(distance, 20)
                # Perpendicular force (magnetic)
                angle_perp = math.atan2(field[1] - (player_y + 30), field[0] - (player_x + 20)) + math.pi/2
                player_x += math.cos(angle_perp) * force
                player_y += math.sin(angle_perp) * force
                
        player_x = max(0, min(WIDTH-40, player_x))
        player_y = max(0, min(HEIGHT-60, player_y))

        if random.randint(0, max(8, 30-level)) == 0:  # More frequent obstacles
            obstacle_types = ["pipe", "wreck", "laser", "mine"]
            kind = random.choice(obstacle_types)
            if kind == "pipe":
                obstacles.append(["pipe", random.randint(0, WIDTH-40), -40, random.uniform(-1,1)])
            elif kind == "wreck":
                obstacles.append(["wreck", random.randint(0, WIDTH-40), -40, random.uniform(-1,1)])
            elif kind == "laser":
                obstacles.append(["laser", random.randint(0, WIDTH-20), -20, 0, 60])  # x, y, dx, dy, duration
            else:  # mine
                obstacles.append(["mine", random.randint(0, WIDTH-30), -30, random.uniform(-0.5,0.5), 0])  # x, y, dx, timer
        for o in obstacles:
            if o[0] == "laser":
                o[2] += (speed + level) * 0.8
                o[4] -= 1  # Reduce duration
                if o[4] <= 0:
                    obstacles.remove(o)
                    continue
            elif o[0] == "mine":
                o[2] += (speed + level) * 0.5
                o[1] += o[3]
                o[4] += 1  # Timer for explosion
                if o[4] > 120:  # Explode after 2 seconds
                    obstacles.remove(o)
                    continue
            else:
                o[2] += (speed + level) * 0.7
                o[1] += o[3] * 0.7
        obstacles = [o for o in obstacles if o[2] < HEIGHT and o not in [obs for obs in obstacles if obs[0] in ["laser", "mine"] and (obs[4] <= 0 if obs[0] == "laser" else obs[4] > 120)]]

        if random.randint(0, 60) == 0:
            kind = random.choice(["shield", "nitro", "slow"])
            powerups.append([random.randint(30, WIDTH-30), -30, kind])
        for p in powerups:
            p[1] += 4
        powerups = [p for p in powerups if p[1] < HEIGHT]

        # Enhanced Boss spawning
        if int(time.time() - start_time) > 20 + level*8 and boss is None:
            boss_type = random.randint(0, 2)
            boss_size = 60 if boss_type == 0 else 80 if boss_type == 1 else 60
            boss = [random.randint(0, WIDTH-boss_size), -boss_size, 1+level//3, boss_type]  # x, y, speed, type
            if boss_type == 0:
                boss_hp = 20 + level*6
            elif boss_type == 1:  # Armored - more HP
                boss_hp = 35 + level*8
            else:  # Speed - less HP but faster
                boss_hp = 15 + level*4

        if boss:
            boss_type = boss[3] if len(boss) > 3 else 0
            boss_size = 60 if boss_type == 0 else 80 if boss_type == 1 else 60
            
            # Different movement patterns
            if boss_type == 0:  # Standard
                boss[1] += 2 + level//2
                boss[0] += boss[2]
            elif boss_type == 1:  # Armored - slow but steady
                boss[1] += 1 + level//3
                boss[0] += boss[2] * 0.5
            else:  # Speed - fast and erratic
                boss[1] += 4 + level
                boss[0] += boss[2] * 2 + math.sin(tick/10) * 3
                
            if boss[0] < 0 or boss[0] > WIDTH-boss_size:
                boss[2] *= -1
            if boss[1] > HEIGHT:
                boss = None

        player_rect = pygame.Rect(player_x, player_y, 40, 60)
        for o in obstacles:
            if o[0] == "pipe":
                if player_rect.colliderect(pygame.Rect(o[1], o[2], 40, 40)):
                    if shield > 0:
                        shield -= 1
                        obstacles.remove(o)
                    else:
                        pygame.mixer.stop()
                        play_death_beep()
                        return "menu"
            elif o[0] == "wreck":
                if player_rect.colliderect(pygame.Rect(o[1], o[2], 40, 40)):
                    if shield > 0:
                        shield -= 1
                        obstacles.remove(o)
                    else:
                        pygame.mixer.stop()
                        play_death_beep()
                        return "menu"
            elif o[0] == "laser":
                if player_rect.colliderect(pygame.Rect(o[1], o[2], 20, 200)):
                    if shield > 0:
                        shield -= 1
                        obstacles.remove(o)
                    else:
                        pygame.mixer.stop()
                        play_death_beep()
                        return "menu"
            else:  # mine
                if player_rect.colliderect(pygame.Rect(o[1], o[2], 30, 30)):
                    if shield > 0:
                        shield -= 1
                        obstacles.remove(o)
                    else:
                        pygame.mixer.stop()
                        play_death_beep()
                        return "menu"
        for f in foods:
            if player_rect.colliderect(pygame.Rect(f[0], f[1], 30, 30)):
                foods.remove(f)
                nitro += 2
                combo_count += 1
                combo_timer = 60
                play_powerup_beep()
        for p in powerups:
            powerup_rect = pygame.Rect(p[0]-18, p[1]-18, 36, 36)
            if player_rect.colliderect(powerup_rect):
                if p[2] == "shield":
                    shield = 2
                elif p[2] == "nitro":
                    nitro += 3
                elif p[2] == "slow":
                    slow_timer = 120
                powerups.remove(p)
                combo_count += 1
                combo_timer = 60
                play_powerup_beep()
        if boss:
            boss_rect = pygame.Rect(boss[0], boss[1], boss_size, boss_size)
            if player_rect.colliderect(boss_rect):
                if shield > 0:
                    shield -= 1
                    boss_hp -= 5
                else:
                    pygame.mixer.stop()
                    play_death_beep()
                    return "menu"

        for o in obstacles:
            if boss:
                boss_rect = pygame.Rect(boss[0], boss[1], boss_size, boss_size)
                if pygame.Rect(o[1], o[2], 40, 40).colliderect(boss_rect):
                    boss_hp -= 1
                    obstacles.remove(o)
                    if boss_hp <= 0:
                        boss = None
                        boss_defeated += 1
                        shake_timer = 15
                        if boss_defeated >= 3 and not achievements["defeat_3_bosses"]:
                            achievements["defeat_3_bosses"] = True
                            achievement_text = "Defeat 3 Bosses!"
                            achievement_tick = 120
                    combo_count += 2
                    combo_timer = 60

        flames.append([player_x+20, player_y+60, random.uniform(-1,1), random.uniform(2,4), random.randint(6,10)])
        for flame in flames:
            flame[0] += flame[2]
            flame[1] += flame[3]
            flame[4] -= 1
        flames = [f for f in flames if f[4] > 0]
        for flame in flames:
            pygame.draw.circle(SCREEN, (255,180,0), (int(flame[0]+offset_x), int(flame[1]+offset_y)), flame[4]//2)

        draw_rocket(SCREEN, player_x+offset_x, player_y+offset_y, tick, skin=skin)
        for o in obstacles:
            if o[0] == "pipe":
                draw_pipe(SCREEN, o[1]+offset_x, o[2]+offset_y, tick)
            elif o[0] == "wreck":
                draw_wreckingball(SCREEN, o[1]+offset_x, o[2]+offset_y, tick)
            elif o[0] == "laser":
                # Draw laser beam
                pygame.draw.rect(SCREEN, (255,0,0), (o[1]+offset_x, o[2]+offset_y, 20, 200))
                pygame.draw.rect(SCREEN, (255,100,100), (o[1]+offset_x+5, o[2]+offset_y, 10, 200))
            else:  # mine
                mine_color = (255,255,0) if o[4] % 20 < 10 else (255,0,0)  # Blinking
                pygame.draw.circle(SCREEN, mine_color, (o[1]+15+offset_x, o[2]+15+offset_y), 15)
                pygame.draw.circle(SCREEN, (100,100,100), (o[1]+15+offset_x, o[2]+15+offset_y), 8)
        for f in foods:
            draw_food(SCREEN, f[0]+offset_x, f[1]+offset_y, tick)
        for p in powerups:
            color = (0,255,255) if p[2]=="shield" else (255,255,0) if p[2]=="nitro" else (255,80,255)
            pygame.draw.circle(SCREEN, color, (p[0]+offset_x, p[1]+offset_y), 16)
            font_small = pygame.font.SysFont("comicsans", 18, bold=True)
            txt = font_small.render(p[2][0].upper(), True, (0,0,0))
            SCREEN.blit(txt, (p[0]+offset_x-txt.get_width()//2, p[1]+offset_x-txt.get_height()//2))
        if boss:
            boss_type = boss[3] if len(boss) > 3 else 0
            draw_boss(SCREEN, boss[0]+offset_x, boss[1]+offset_y, boss_hp, boss_type, tick)
        # Compact UI display
        small_font = pygame.font.SysFont("arial", 14, bold=True)
        nitro_text = small_font.render(f"Nitro: {nitro}", True, (0,255,255))
        SCREEN.blit(nitro_text, (10,10))
        shield_text = small_font.render(f"Shield: {shield}", True, (0,255,255))
        SCREEN.blit(shield_text, (10,25))
        timer = int(30 + level*10 - (time.time() - start_time))
        timer_text = small_font.render(f"Time: {timer}s", True, (255,255,255))
        SCREEN.blit(timer_text, (10,40))
        level = 1 + int((time.time() - start_time)//20)
        level_text = small_font.render(f"Lv: {level}", True, get_cycled_color(tick/60, 0.2))
        SCREEN.blit(level_text, (WIDTH-60,10))
        # Minimal UI - just essential info
        small_font = pygame.font.SysFont("arial", 14, bold=True)
        instr_bg = pygame.Rect(10, HEIGHT-35, WIDTH-20, 25)
        pygame.draw.rect(SCREEN, (0, 0, 0, 180), instr_bg, border_radius=5)
        
        instr = f"Arrows: Move | N: Nitro | Survive: {timer}s | Avoid: Gravity Wells & Magnetic Fields"
        instr_surf = small_font.render(instr, True, (255, 255, 255))
        SCREEN.blit(instr_surf, (15, HEIGHT-30))
        # Compact power-up indicators
        power_y = 55
        if slow_timer > 0:
            slow_text = small_font.render("Slow-Mo!", True, (255,80,255))
            SCREEN.blit(slow_text, (10, power_y))
            slow_timer -= 1
            power_y += 15
        if combo_timer > 0:
            combo_text = small_font.render(f"Combo: {combo_count}x", True, (255,255,0))
            SCREEN.blit(combo_text, (WIDTH-100, 25))
            combo_timer -= 1
        if not achievements["survive_60"] and tick//60 >= 60:
            achievements["survive_60"] = True
            achievement_text = "Survive 60 seconds!"
            achievement_tick = 120
        if achievement_tick > 0:
            show_achievement(SCREEN, achievement_text, tick)
            achievement_tick -= 1
        # Power-up animations
        if shield > 0:
            pygame.draw.circle(SCREEN, (0,255,255,180), (player_x+20+offset_x, player_y+30+offset_y), 38+int(4*math.sin(tick/6)), 6)
        if nitro > 0:
            for i in range(6):
                angle = math.pi + (i-2.5)*0.2 + math.sin(tick/8+i)
                x = int(player_x+20+offset_x + 40*math.cos(angle))
                y = int(player_y+60+offset_y + 20*math.sin(angle))
                pygame.draw.circle(SCREEN, (255,180,0,180), (x, y), 8)
        if slow_timer > 0:
            pygame.draw.circle(SCREEN, (255,80,255,100), (player_x+20+offset_x, player_y+30+offset_y), 54+int(6*math.sin(tick/10)), 8)
        pygame.display.update()
        CLOCK.tick(60)
        if timer <= 0:
            pygame.mixer.music.stop()
            return "win"