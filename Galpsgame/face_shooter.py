import pygame
import random
import math
import colorsys
import numpy

pygame.init()

def crop_circle(img):
    size = img.get_width()
    mask = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(mask, (255,255,255,255), (size//2, size//2), size//2)
    img = img.copy()
    img.blit(mask, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    return img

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

def draw_bird_face(surface, x, y, skin=0, tick=0):
    # Enhanced bird/face character with better graphics
    if skin == 0:  # Original bird
        # Body with outline
        pygame.draw.circle(surface, (0, 0, 0), (x+20, y+20), 22)  # Black outline
        pygame.draw.circle(surface, (255, 255, 0), (x+20, y+20), 20)  # Yellow body
        
        # Eyes with animation
        eye_offset = int(2 * math.sin(tick/30))
        pygame.draw.circle(surface, (255, 255, 255), (x+15, y+15+eye_offset), 6)
        pygame.draw.circle(surface, (255, 255, 255), (x+25, y+15+eye_offset), 6)
        pygame.draw.circle(surface, (0, 0, 0), (x+15, y+15+eye_offset), 3)
        pygame.draw.circle(surface, (0, 0, 0), (x+25, y+15+eye_offset), 3)
        
        # Beak
        pygame.draw.polygon(surface, (255, 165, 0), [(x+20, y+25), (x+15, y+30), (x+25, y+30)])
        
        # Wings with flapping animation
        wing_flap = int(5 * math.sin(tick/8))
        pygame.draw.ellipse(surface, (255, 200, 0), (x+5, y+18+wing_flap, 12, 8))
        pygame.draw.ellipse(surface, (255, 200, 0), (x+23, y+18+wing_flap, 12, 8))
        
    elif skin == 1:  # Red bird
        pygame.draw.circle(surface, (0, 0, 0), (x+20, y+20), 22)
        pygame.draw.circle(surface, (255, 100, 100), (x+20, y+20), 20)
        # Eyes
        pygame.draw.circle(surface, (255, 255, 255), (x+15, y+15), 6)
        pygame.draw.circle(surface, (255, 255, 255), (x+25, y+15), 6)
        pygame.draw.circle(surface, (0, 0, 0), (x+15, y+15), 3)
        pygame.draw.circle(surface, (0, 0, 0), (x+25, y+15), 3)
        # Angry eyebrows
        pygame.draw.line(surface, (0, 0, 0), (x+12, y+12), (x+18, y+15), 3)
        pygame.draw.line(surface, (0, 0, 0), (x+22, y+15), (x+28, y+12), 3)
        pygame.draw.polygon(surface, (255, 100, 0), [(x+20, y+25), (x+15, y+30), (x+25, y+30)])
        
    elif skin == 2:  # Blue bird
        pygame.draw.circle(surface, (0, 0, 0), (x+20, y+20), 22)
        pygame.draw.circle(surface, (100, 150, 255), (x+20, y+20), 20)
        # Eyes
        pygame.draw.circle(surface, (255, 255, 255), (x+15, y+15), 6)
        pygame.draw.circle(surface, (255, 255, 255), (x+25, y+15), 6)
        pygame.draw.circle(surface, (0, 0, 0), (x+15, y+15), 3)
        pygame.draw.circle(surface, (0, 0, 0), (x+25, y+15), 3)
        pygame.draw.polygon(surface, (0, 100, 255), [(x+20, y+25), (x+15, y+30), (x+25, y+30)])

def draw_enemy(surface, x, y, color, is_boss=False, boss_hp=0, skin=0, enemy_type="normal", tick=0):
    if is_boss:
        # Enhanced boss with clear visual distinction
        radius = 45
        pygame.draw.circle(surface, (0, 0, 0), (x, y), radius + 3)  # Black outline
        pygame.draw.circle(surface, color, (x, y), radius)
        
        if skin == 0:  # Standard boss
            pygame.draw.circle(surface, (150, 0, 150), (x, y), radius - 8)
            pygame.draw.circle(surface, (200, 50, 200), (x, y), radius - 16)
            # Boss eyes
            pygame.draw.circle(surface, (255, 0, 0), (x-12, y-8), 8)
            pygame.draw.circle(surface, (255, 0, 0), (x+12, y-8), 8)
            pygame.draw.circle(surface, (0, 0, 0), (x-12, y-8), 4)
            pygame.draw.circle(surface, (0, 0, 0), (x+12, y-8), 4)
        elif skin == 1:  # Spike boss
            for i in range(8):
                angle = math.radians(i * 45 + tick * 2)
                spike_x = x + int((radius + 12) * math.cos(angle))
                spike_y = y + int((radius + 12) * math.sin(angle))
                pygame.draw.line(surface, (255, 0, 0), (x, y), (spike_x, spike_y), 5)
            pygame.draw.circle(surface, (255, 100, 100), (x, y), radius - 12)
        elif skin == 2:  # Shield boss
            pygame.draw.circle(surface, (0, 0, 150), (x, y), radius - 3)
            pygame.draw.circle(surface, (100, 100, 255), (x, y), radius - 10)
            pygame.draw.circle(surface, (200, 200, 255), (x, y), radius - 18)
    else:
        # Enhanced regular enemies
        if enemy_type == "fast":
            pygame.draw.circle(surface, (0, 0, 0), (x, y), 18)
            pygame.draw.circle(surface, (255, 0, 0), (x, y), 15)
            pygame.draw.circle(surface, (255, 150, 150), (x, y), 8)
            # Speed trails
            for i in range(3):
                trail_x = x - (i+1) * 8
                pygame.draw.circle(surface, (255, 100, 100, 150-i*50), (trail_x, y), 12-i*3)
        elif enemy_type == "tank":
            pygame.draw.rect(surface, (0, 0, 0), (x-18, y-12, 36, 24))
            pygame.draw.rect(surface, (100, 100, 100), (x-16, y-10, 32, 20))
            pygame.draw.rect(surface, (150, 150, 150), (x-12, y-6, 24, 12))
        elif enemy_type == "shooter":
            pygame.draw.circle(surface, (0, 0, 0), (x, y), 16)
            pygame.draw.circle(surface, (255, 150, 0), (x, y), 13)
            pygame.draw.circle(surface, (255, 200, 100), (x, y), 7)
            # Weapon
            pygame.draw.rect(surface, (100, 100, 100), (x-2, y-18, 4, 12))
        else:  # normal
            pygame.draw.circle(surface, (0, 0, 0), (x, y), 16)
            pygame.draw.circle(surface, (200, 0, 0), (x, y), 13)
            pygame.draw.circle(surface, (255, 100, 100), (x, y), 7)

def draw_powerup(surface, x, y, kind):
    colors = {"multi":(255,255,0), "shield":(0,255,255), "slow":(255,80,255), "speed":(80,255,80), "armor":(255,120,0)}
    pygame.draw.circle(surface, colors[kind], (x, y), 18)
    pygame.draw.circle(surface, (255,255,255), (x, y), 10, 2)
    font = pygame.font.SysFont("comicsans", 18, bold=True)
    txt = font.render(kind[0].upper(), True, (0,0,0))
    surface.blit(txt, (x-txt.get_width()//2, y-txt.get_height()//2))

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

def show_intro_screen(SCREEN, CLOCK):
    WIDTH, HEIGHT = SCREEN.get_size()
    
    # Responsive font sizes based on screen size
    title_size = min(36, WIDTH // 15)
    font_size = min(24, WIDTH // 20)
    small_font_size = min(18, WIDTH // 25)
    
    font = pygame.font.SysFont("comicsans", font_size, bold=True)
    title_font = pygame.font.SysFont("comicsans", title_size, bold=True)
    small_font = pygame.font.SysFont("comicsans", small_font_size, bold=True)
    
    waiting = True
    tick = 0
    
    while waiting:
        tick += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                waiting = False
                
        # Background gradient
        for y in range(HEIGHT):
            ratio = y / HEIGHT
            r = int(20 * (1 - ratio) + 60 * ratio)
            g = int(30 * (1 - ratio) + 80 * ratio)
            b = int(80 * (1 - ratio) + 120 * ratio)
            pygame.draw.line(SCREEN, (r, g, b), (0, y), (WIDTH, y))
            
        # Animated background elements (fewer for smaller screens)
        num_elements = min(15, WIDTH // 40)
        for i in range(num_elements):
            x = (i * 80 + tick) % (WIDTH + 80)
            y = 30 + i * (HEIGHT // num_elements)
            pygame.draw.circle(SCREEN, (255, 255, 255, 30), (x, y), 15)
            
        # Title (responsive positioning)
        title_y = HEIGHT // 8
        title_text = title_font.render("🐦 FACE SHOOTER 🐦", True, (255, 255, 100))
        SCREEN.blit(title_text, (WIDTH//2 - title_text.get_width()//2, title_y))
        
        # Demo bird (responsive positioning)
        demo_bird_x = WIDTH//2 - 20
        demo_bird_y = title_y + 60
        draw_bird_face(SCREEN, demo_bird_x, demo_bird_y, 0, tick)
        
        # Controls section (responsive sizing and positioning)
        controls_y = demo_bird_y + 70
        controls_height = HEIGHT - controls_y - 80
        controls_bg = pygame.Rect(10, controls_y, WIDTH-20, controls_height)
        pygame.draw.rect(SCREEN, (0, 0, 0, 180), controls_bg, border_radius=10)
        pygame.draw.rect(SCREEN, (255, 255, 100), controls_bg, 2, border_radius=10)
        
        controls_title = font.render("🎮 CONTROLS", True, (255, 255, 100))
        SCREEN.blit(controls_title, (WIDTH//2 - controls_title.get_width()//2, controls_y + 10))
        
        # Shorter, more concise controls text
        controls = [
            "←→ Move | SPACE Shoot | TAB Change Skin",
            "🎯 Survive waves and defeat bosses!",
            "💎 Collect power-ups for abilities"
        ]
        
        text_y = controls_y + 45
        line_height = min(25, (controls_height - 80) // len(controls))
        
        for i, control in enumerate(controls):
            control_text = small_font.render(control, True, (255, 255, 255))
            text_x = WIDTH//2 - control_text.get_width()//2
            SCREEN.blit(control_text, (text_x, text_y + i * line_height))
            
        # Start instruction (responsive positioning)
        start_y = HEIGHT - 50
        start_text = small_font.render("Press ANY KEY to start!", True, (255, 200, 100))
        start_bg = pygame.Rect(WIDTH//2 - start_text.get_width()//2 - 10, start_y - 10, start_text.get_width() + 20, 30)
        pygame.draw.rect(SCREEN, (0, 0, 0, 200), start_bg, border_radius=8)
        
        # Pulsing effect
        pulse = int(50 + 30 * math.sin(tick/15))
        start_color = (255, pulse, pulse)
        start_text = small_font.render("Press ANY KEY to start!", True, start_color)
        SCREEN.blit(start_text, (WIDTH//2 - start_text.get_width()//2, start_y))
        
        pygame.display.update()
        CLOCK.tick(60)
        
    return "start"

def run(SCREEN, CLOCK):
    # Show intro screen first
    intro_result = show_intro_screen(SCREEN, CLOCK)
    if intro_result == "quit":
        return "quit"
    WIDTH, HEIGHT = SCREEN.get_size()
    pygame.mixer.music.stop()
    try:
        pygame.mixer.music.load("assets/sounds/flappy_music.mp3")
        pygame.mixer.music.play(-1)
    except:
        pass  # Continue without music if file not found
    font = pygame.font.SysFont("comicsans", 20, bold=True)  # Smaller font for cleaner UI

    bg_rects = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(40, 100), random.choice([(200,230,255),(180,200,255),(160,180,255)])] for _ in range(8)]
    bubbles = [[random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(10, 30), random.randint(1, 3)] for _ in range(10)]

    player_x = WIDTH//2 - 20  # Center the bird properly
    player_y = HEIGHT-120
    player_speed = 7
    bullets = []
    score = 0
    shield = 0
    multi_shot = 0
    slow_timer = 0
    speed_timer = 0
    armor = 0

    enemies = []
    enemy_timer = 0
    boss = None
    boss_hp = 20

    powerups = []

    particles = []

    enemy_bullets = []

    level = 1
    level_timer = 0
    combo_count = 0
    combo_timer = 0
    achievements = {"survive_60":False, "defeat_3_bosses":False}
    achievement_tick = 0
    achievement_text = ""
    skin = 0
    shake_timer = 0
    
    # Unique weather system
    weather = "clear"  # clear, storm, meteor_shower
    weather_timer = 0
    lightning_strikes = []
    meteors = []

    running = True
    tick = 0
    boss_defeated = 0
    stage = 1
    enemies_killed_this_stage = 0
    enemies_needed_for_boss = 10 + stage * 2  # Faster progression
    boss_max_hp = 100
    while running:
        tick += 1
        if shake_timer > 0:
            offset_x = random.randint(-5,5)
            offset_y = random.randint(-5,5)
            shake_timer -= 1
        else:
            offset_x = offset_y = 0
        SCREEN.fill((120, 180, 255))

        for rect in bg_rects:
            pygame.draw.rect(SCREEN, rect[3], (rect[0]+offset_x, rect[1]+offset_y, rect[2], 20))
            rect[0] -= 1
            if rect[0] < -rect[2]:
                rect[0] = WIDTH
                rect[1] = random.randint(0, HEIGHT)
                rect[2] = random.randint(40, 100)
                rect[3] = random.choice([(200,230,255),(180,200,255),(160,180,255)])

        # Weather system updates
        weather_timer += 1
        if weather_timer > 600:  # Change weather every 10 seconds
            weather = random.choice(["clear", "storm", "meteor_shower"])
            weather_timer = 0
            
        if weather == "storm":
            # Lightning strikes
            if random.randint(0, 30) == 0:
                lightning_strikes.append([random.randint(0, WIDTH), 0, 60])  # x, y, duration
            for lightning in lightning_strikes[:]:
                lightning[2] -= 1
                if lightning[2] <= 0:
                    lightning_strikes.remove(lightning)
                else:
                    pygame.draw.line(SCREEN, (255, 255, 255), (lightning[0], 0), (lightning[0], HEIGHT), 8)
                    pygame.draw.line(SCREEN, (200, 200, 255), (lightning[0], 0), (lightning[0], HEIGHT), 4)
        elif weather == "meteor_shower":
            # Meteor shower
            if random.randint(0, 15) == 0:
                meteors.append([random.randint(0, WIDTH), -20, random.uniform(3, 6), random.uniform(2, 4)])
            for meteor in meteors[:]:
                meteor[0] += meteor[2]
                meteor[1] += meteor[3]
                if meteor[1] > HEIGHT:
                    meteors.remove(meteor)
                else:
                    pygame.draw.circle(SCREEN, (255, 100, 0), (int(meteor[0]), int(meteor[1])), 8)
                    pygame.draw.circle(SCREEN, (255, 200, 100), (int(meteor[0]), int(meteor[1])), 4)
                    
        for bubble in bubbles:
            bubble_speed = bubble[3] * (2 if weather == "storm" else 1)
            pygame.draw.circle(SCREEN, (255,255,255,80), (bubble[0]+offset_x, bubble[1]+offset_y), bubble[2])
            bubble[1] -= bubble_speed
            if bubble[1] < -bubble[2]:
                bubble[0] = random.randint(0, WIDTH)
                bubble[1] = HEIGHT + bubble[2]
                bubble[2] = random.randint(10, 30)
                bubble[3] = random.randint(1, 3)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    player_x -= player_speed*2 if speed_timer == 0 else player_speed*3
                if event.key == pygame.K_RIGHT:
                    player_x += player_speed*2 if speed_timer == 0 else player_speed*3
                if event.key == pygame.K_UP:
                    player_y -= player_speed*2 if speed_timer == 0 else player_speed*3
                if event.key == pygame.K_DOWN:
                    player_y += player_speed*2 if speed_timer == 0 else player_speed*3
                if event.key == pygame.K_SPACE:
                    if multi_shot > 0:
                        for angle in [-0.3, 0, 0.3]:
                            bullets.append([player_x+20, player_y, angle])  # Centered on bird
                    else:
                        bullets.append([player_x+20, player_y, 0])  # Centered on bird
                    for _ in range(8):
                        particles.append([player_x+20, player_y, random.uniform(-2,2), random.uniform(-4,-1), random.randint(8,12)])
                if event.key == pygame.K_TAB:
                    skin = (skin+1)%3

        keys = pygame.key.get_pressed()
        move_speed = player_speed if speed_timer == 0 else player_speed*1.5
        if keys[pygame.K_LEFT]:
            player_x -= move_speed
        if keys[pygame.K_RIGHT]:
            player_x += move_speed
        if keys[pygame.K_UP]:
            player_y -= move_speed
        if keys[pygame.K_DOWN]:
            player_y += move_speed

        player_x = max(0, min(WIDTH-60, player_x))
        player_y = max(0, min(HEIGHT-60, player_y))

        for b in bullets:
            b[1] -= 10 if slow_timer == 0 else 5
            b[0] += int(10 * b[2])
        bullets = [b for b in bullets if b[1] > -10 and 0 <= b[0] <= WIDTH]

        enemy_timer += 1
        
        if level < 3:
            spawn_rate = 50
            enemy_speed = 3
            max_enemies = 2
            enemy_types = ["normal"]
        elif level < 6:
            spawn_rate = 35
            enemy_speed = 4
            max_enemies = 4
            enemy_types = ["normal", "fast"]
        elif level < 10:
            spawn_rate = 25
            enemy_speed = 5
            max_enemies = 6
            enemy_types = ["normal", "fast", "tank"]
        else:
            spawn_rate = 15
            enemy_speed = 6
            max_enemies = 8
            enemy_types = ["normal", "fast", "tank", "shooter"]
            
        if slow_timer > 0:
            spawn_rate *= 2
            enemy_speed = max(2, enemy_speed // 2)
            
        if enemy_timer > spawn_rate and len(enemies) < max_enemies:
            enemy_timer = 0
            x = random.randint(0, WIDTH-60)
            enemy_type = random.choice(enemy_types)
            
            if enemy_type == "fast":
                color = (255,150,0)
                hp = 1
            elif enemy_type == "tank":
                color = (100,100,100)
                hp = 3
            elif enemy_type == "shooter":
                color = (200,0,200)
                hp = 2
            else:  
                color = random.choice([(255,80,80),(80,255,80),(80,80,255)])
                hp = 1
                
            speed = random.uniform(-1,1)
            can_shoot = enemy_type == "shooter" or (enemy_type == "tank" and random.random() < 0.3)
            enemies.append([x, -40, color, speed, can_shoot, enemy_type, hp])
        for e in enemies:
            type_speed = enemy_speed
            if e[5] == "fast":
                type_speed *= 1.5
            elif e[5] == "tank":
                type_speed *= 0.7
                
            e[1] += type_speed + level//3 if slow_timer == 0 else max(2, type_speed//2 + level//6)
            e[0] += e[3]
            
            if e[4] and random.randint(0, max(20, 80 - level*3)) == 0:
                if e[5] == "shooter":
                    for angle in [-0.5, 0, 0.5]:
                        enemy_bullets.append([e[0]+20, e[1]+40, angle])
                else:
                    enemy_bullets.append([e[0]+20, e[1]+40, random.uniform(-1,1)])
        enemies = [e for e in enemies if e[1] < HEIGHT]

        if score > 0 and score % (15*level) == 0 and boss is None:
            boss_type = random.randint(0, 2)  
            boss = [random.randint(0, WIDTH-60), -60, (200,0,0), 2, boss_type]
            boss_hp = 40 + stage * 10  # More reasonable boss HP

        if boss:
            boss[1] += 2 + level//2 if slow_timer == 0 else 1 + level//4
            boss[0] += boss[3]
            if boss[0] < 0 or boss[0] > WIDTH-60:
                boss[3] *= -1
            if boss[1] > HEIGHT:
                boss = None
                
            boss_type = boss[4] if len(boss) > 4 else 0
            attack_chance = max(10, 40 - level*2)
            
            if random.randint(0, attack_chance) == 0:
                if boss_type == 0:  
                    enemy_bullets.append([boss[0]+30, boss[1]+60, random.uniform(-0.5,0.5)])
                elif boss_type == 1:  
                    for angle in [-1, -0.5, 0, 0.5, 1]:
                        enemy_bullets.append([boss[0]+30, boss[1]+60, angle])
                elif boss_type == 2:  
                    for i in range(3):
                        dx = (player_x - boss[0]) / 100
                        enemy_bullets.append([boss[0]+30, boss[1]+60, dx + random.uniform(-0.3, 0.3)])

        if random.randint(0, 120) == 0:
            kind = random.choice(["multi", "shield", "slow", "speed", "armor"])
            powerups.append([random.randint(30, WIDTH-30), -30, kind])
        for p in powerups:
            p[1] += 4
        powerups = [p for p in powerups if p[1] < HEIGHT]

        for eb in enemy_bullets:
            eb[1] += 7 + level
            eb[0] += eb[2]*4
        enemy_bullets = [eb for eb in enemy_bullets if eb[1] < HEIGHT and 0 <= eb[0] <= WIDTH]

        player_rect = pygame.Rect(player_x, player_y, 40, 40)  # Collision box matches bird position
        for e in enemies:
            enemy_size = 50 if e[5] == "tank" else 30 if e[5] == "fast" else 35 if e[5] == "shooter" else 40
            enemy_rect = pygame.Rect(e[0], e[1], enemy_size, enemy_size)
            if player_rect.colliderect(enemy_rect):
                if shield > 0:
                    shield -= 1
                    enemies.remove(e)
                elif armor > 0:
                    armor -= 1
                    enemies.remove(e)
                else:
                    pygame.mixer.stop()
                    play_death_beep()
                    return "menu"
        if boss:
            boss_rect = pygame.Rect(boss[0], boss[1], 60, 60)
            if player_rect.colliderect(boss_rect):
                if shield > 0:
                    shield -= 1
                    boss_hp -= 5
                elif armor > 0:
                    armor -= 1
                    boss_hp -= 5
                else:
                    pygame.mixer.stop()
                    play_death_beep()
                    return "dead"
        for b in bullets:
            for e in enemies:
                enemy_size = 50 if e[5] == "tank" else 30 if e[5] == "fast" else 35 if e[5] == "shooter" else 40
                enemy_rect = pygame.Rect(e[0], e[1], enemy_size, enemy_size)
                if pygame.Rect(b[0], b[1], 8, 16).colliderect(enemy_rect):
                    e[6] -= 1  
                    if b in bullets: bullets.remove(b)
                    
                    if e[6] <= 0:  
                        enemies.remove(e)
                        if e[5] == "fast":
                            score += 2
                        elif e[5] == "tank":
                            score += 3
                        elif e[5] == "shooter":
                            score += 2
                        else:
                            score += 1
                        combo_count += 1
                        combo_timer = 60
                    break
            if boss:
                boss_rect = pygame.Rect(boss[0], boss[1], 60, 60)
                if pygame.Rect(b[0], b[1], 8, 16).colliderect(boss_rect):
                    boss_hp -= 1
                    if b in bullets: bullets.remove(b)
                    if boss_hp <= 0:
                        boss_type = boss[4] if len(boss) > 4 else 0
                        if boss_type == 0:
                            score += 15
                        elif boss_type == 1:
                            score += 20  
                        elif boss_type == 2:
                            score += 25  
                        
                        boss = None
                        boss_defeated += 1
                        shake_timer = 20
                        if boss_defeated >= 3 and not achievements["defeat_3_bosses"]:
                            achievements["defeat_3_bosses"] = True
                            achievement_text = "Defeat 3 Bosses!"
                            achievement_tick = 120
                    combo_count += 3
                    combo_timer = 60
                    break

        for p in powerups:
            powerup_rect = pygame.Rect(p[0]-18, p[1]-18, 36, 36)
            if player_rect.colliderect(powerup_rect):
                if p[2] == "multi":
                    multi_shot = 200
                elif p[2] == "shield":
                    shield = 3
                elif p[2] == "slow":
                    slow_timer = 200
                elif p[2] == "speed":
                    speed_timer = 200
                elif p[2] == "armor":
                    armor = 2
                powerups.remove(p)
                particles.append([p[0], p[1], 0, 0, 30])
                play_powerup_beep()

        if multi_shot > 0: multi_shot -= 1
        if slow_timer > 0: slow_timer -= 1
        if speed_timer > 0: speed_timer -= 1

        for eb in enemy_bullets:
            if player_rect.colliderect(pygame.Rect(eb[0]-6, eb[1]-6, 12, 12)):
                if shield > 0:
                    shield -= 1
                    enemy_bullets.remove(eb)
                elif armor > 0:
                    armor -= 1
                    enemy_bullets.remove(eb)
                else:
                    pygame.mixer.stop()
                    play_death_beep()
                    return "dead"

        for p in particles:
            p[0] += random.uniform(-2,2)
            p[1] += random.uniform(-2,2)
            p[4] -= 1
        particles = [p for p in particles if p[4] > 0]
        for p in particles:
            pygame.draw.circle(SCREEN, (255,255,0), (int(p[0]), int(p[1])), max(1,p[4]//2))

        for b in bullets:
            pygame.draw.rect(SCREEN, (255,255,0), (b[0]+offset_x, b[1]+offset_y, 8, 16))
        for e in enemies:
            draw_enemy(SCREEN, e[0]+offset_x, e[1]+offset_y, e[2], skin=skin, enemy_type=e[5], tick=tick)
        if boss:
            boss_skin = boss[4] if len(boss) > 4 else 0
            draw_enemy(SCREEN, boss[0]+offset_x, boss[1]+offset_y, boss[2], is_boss=True, boss_hp=boss_hp, skin=boss_skin, tick=tick)
        for p in powerups:
            draw_powerup(SCREEN, p[0]+offset_x, p[1]+offset_y, p[2])
        for eb in enemy_bullets:
            pygame.draw.circle(SCREEN, (255,80,80), (int(eb[0]+offset_x), int(eb[1]+offset_y)), 6)
            
        # Power-up effects - DRAWN BEFORE BIRD SO BIRD IS ON TOP
        bird_center_x = player_x + offset_x  # Bird center position (draw_bird_face adds +20)
        bird_center_y = player_y + offset_y  # Bird center position (draw_bird_face adds +20)
        
        if shield > 0:
            # Perfect shield circle around bird (bird radius is ~20)
            shield_radius = 32 + int(4*math.sin(tick/6))
            pygame.draw.circle(SCREEN, (0,255,255,200), (bird_center_x, bird_center_y), shield_radius, 4)
            pygame.draw.circle(SCREEN, (100,255,255,100), (bird_center_x, bird_center_y), shield_radius-2, 2)
        if armor > 0:
            # Perfect armor rings around bird
            for i in range(3):
                armor_radius = 36 + i*6 + int(2*math.sin(tick/8+i))
                pygame.draw.circle(SCREEN, (255,120,0,180), (bird_center_x, bird_center_y), armor_radius, 3)
        if multi_shot > 0:
            # Perfect multi-shot orbs around bird
            for i in range(8):
                angle = tick/8 + i*math.pi/4
                x = int(bird_center_x + 40*math.cos(angle))
                y = int(bird_center_y + 40*math.sin(angle))
                pygame.draw.circle(SCREEN, (255,255,0,200), (x, y), 8)
                pygame.draw.circle(SCREEN, (255,255,150,150), (x, y), 4)
        if speed_timer > 0:
            # Perfect speed lines from bird center
            for i in range(6):
                angle = tick/4 + i*math.pi/3
                x = int(bird_center_x + 50*math.cos(angle))
                y = int(bird_center_y + 50*math.sin(angle))
                pygame.draw.line(SCREEN, (80,255,80,200), (bird_center_x, bird_center_y), (x, y), 4)
                pygame.draw.circle(SCREEN, (150,255,150,150), (x, y), 3)
        if slow_timer > 0:
            # Perfect slow-mo effect around bird
            slow_radius = 45 + int(6*math.sin(tick/10))
            pygame.draw.circle(SCREEN, (255,80,255,120), (bird_center_x, bird_center_y), slow_radius, 6)
            pygame.draw.circle(SCREEN, (255,150,255,80), (bird_center_x, bird_center_y), slow_radius-3, 3)
            
        # Draw the bird/face character ON TOP of power-up effects
        draw_bird_face(SCREEN, player_x+offset_x-20, player_y+offset_y-20, skin, tick)
        score_text = font.render(f"Score: {score}", True, (255,255,255))
        SCREEN.blit(score_text, (10,10))
        level = 1 + score // 20
        level_text = font.render(f"Level: {level}", True, get_cycled_color(tick/60, 0.2))
        SCREEN.blit(level_text, (WIDTH-150,10))
        
        # Compact UI info
        small_font = pygame.font.SysFont("arial", 14, bold=True)
        stage_text = small_font.render(f"Stage {stage}", True, (255, 255, 100))
        SCREEN.blit(stage_text, (WIDTH-80, 10))
        
        progress_text = small_font.render(f"{enemies_killed_this_stage}/{enemies_needed_for_boss}", True, (100, 255, 100))
        SCREEN.blit(progress_text, (WIDTH-80, 25))
        
        # Compact weather indicator
        weather_color = (255,255,255) if weather == "clear" else (255,255,0) if weather == "storm" else (255,100,0)
        weather_text = small_font.render(weather.title(), True, weather_color)
        SCREEN.blit(weather_text, (10, HEIGHT-20))
        
        # Compact Boss HP bar
        if boss:
            bar_width = 200
            bar_height = 12
            bar_x = WIDTH//2 - bar_width//2
            bar_y = 10
            pygame.draw.rect(SCREEN, (100, 0, 0), (bar_x, bar_y, bar_width, bar_height))
            hp_ratio = boss_hp / boss_max_hp
            pygame.draw.rect(SCREEN, (255, 0, 0), (bar_x, bar_y, bar_width * hp_ratio, bar_height))
            pygame.draw.rect(SCREEN, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)
            
            small_font = pygame.font.SysFont("arial", 14, bold=True)
            boss_text = small_font.render(f"BOSS: {boss_hp}/{boss_max_hp}", True, (255, 255, 255))
            SCREEN.blit(boss_text, (WIDTH//2 - boss_text.get_width()//2, 25))
        # Simplified UI - no bottom instructions during gameplay
        pass
        # Compact power-up indicators
        small_font = pygame.font.SysFont("arial", 12, bold=True)
        power_y = 30
        if shield > 0:
            shield_text = small_font.render(f"Shield:{shield}", True, (0,255,255))
            SCREEN.blit(shield_text, (10, power_y))
            power_y += 15
        if armor > 0:
            armor_text = small_font.render(f"Armor:{armor}", True, (255,120,0))
            SCREEN.blit(armor_text, (10, power_y))
            power_y += 15
        if multi_shot > 0:
            multi_text = small_font.render("Multi!", True, (255,255,0))
            SCREEN.blit(multi_text, (10, power_y))
            power_y += 15
        if slow_timer > 0:
            slow_text = font.render("Slow-Mo!", True, (255,80,255))
            SCREEN.blit(slow_text, (10,130))
        if speed_timer > 0:
            speed_text = font.render("Speed!", True, (80,255,80))
            SCREEN.blit(speed_text, (10,160))
        if combo_timer > 0:
            combo_text = font.render(f"Combo: {combo_count}x", True, (255,255,0))
            SCREEN.blit(combo_text, (WIDTH-180, 50))
            combo_timer -= 1
        if not achievements["survive_60"] and tick//60 >= 60:
            achievements["survive_60"] = True
            achievement_text = "Survive 60 seconds!"
            achievement_tick = 120
        if achievement_tick > 0:
            show_achievement(SCREEN, achievement_text, tick)
            achievement_tick -= 1

        # Power-up effects now drawn before bird above

        pygame.display.update()
        CLOCK.tick(60)