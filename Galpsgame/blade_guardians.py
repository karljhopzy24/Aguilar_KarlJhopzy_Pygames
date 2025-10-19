import pygame
import random
import math
import colorsys
import numpy

"""
Blade Guardians - Arena Survival

You are a magical Blade Guardian, summoned to defend the arena from endless waves of shadow enemies.
- Move with ARROWS or WASD.
- Collect floating swords to gain orbiting blade allies.
- Collect animated power-ups: Shield (cyan ring), Speed (green lines), Multi (extra swords), Slow (magenta aura).
- Your swords destroy enemies on contact.
- If an enemy touches you, you lose unless you have a shield.
- Complete stages to unlock HARD MODE with epic bosses!
- Survive as long as you can and get the highest score!

Features: Cool blade designs, boss battles, stage progression, and hard mode!
"""

pygame.init()

# --- Sound Effects (reuse from snake) ---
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

# --- Background Animation ---
def draw_animated_background(surface, tick):
    WIDTH, HEIGHT = surface.get_size()
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(40 * (1 - ratio) + 120 * ratio)
        g = int(80 * (1 - ratio) + 180 * ratio)
        b = int(160 * (1 - ratio) + 255 * ratio)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))
    # Animated orbs
    for i in range(8):
        angle = tick/60 + i*math.pi/4
        x = int(WIDTH//2 + math.cos(angle)*180 + math.sin(tick/80+i)*40)
        y = int(HEIGHT//2 + math.sin(angle)*120 + math.cos(tick/100+i)*30)
        color = [int(c*255) for c in colorsys.hsv_to_rgb((tick/200+i/8)%1, 0.7, 1)]
        pygame.draw.circle(surface, color, (x, y), 40+int(8*math.sin(tick/20+i)), 0)

# --- Power-up Animation ---
def draw_powerup_effects(surface, hero_pos, tick, effects):
    x, y = hero_pos
    if effects.get("shield", 0) > 0:
        pygame.draw.circle(surface, (0,255,255,180), (x, y), 48+int(4*math.sin(tick/6)), 8)
    if effects.get("speed", 0) > 0:
        for i in range(6):
            angle = tick/4 + i*math.pi/3
            px = int(x + 60*math.cos(angle))
            py = int(y + 60*math.sin(angle))
            pygame.draw.line(surface, (80,255,80,180), (x, y), (px, py), 4)
    if effects.get("multi", 0) > 0:
        for i in range(8):
            angle = tick/8 + i*math.pi/4
            px = int(x + 54*math.cos(angle))
            py = int(y + 54*math.sin(angle))
            pygame.draw.circle(surface, (255,255,0,180), (px, py), 8)
    if effects.get("slow", 0) > 0:
        pygame.draw.circle(surface, (255,80,255,100), (x, y), 60+int(6*math.sin(tick/10)), 10)

# --- Achievement/Death Message ---
def show_achievement(surface, text, tick):
    font = pygame.font.SysFont("comicsans", 36, bold=True)
    color = [int(c*255) for c in colorsys.hsv_to_rgb((tick/60)%1, 0.7, 1)]
    surf = font.render(text, True, color)
    WIDTH, HEIGHT = surface.get_size()
    pygame.draw.rect(surface, (0,0,0,180), (WIDTH//2-180, HEIGHT//2-40, 360, 80), border_radius=16)
    surface.blit(surf, (WIDTH//2-surf.get_width()//2, HEIGHT//2-surf.get_height()//2))

# --- Main Game ---
def run(SCREEN, CLOCK, hard_mode=False):
    WIDTH, HEIGHT = SCREEN.get_size()
    pygame.mixer.music.stop()
    pygame.mixer.music.load("assets/sounds/snake_music.mp3")
    pygame.mixer.music.play(-1)
    font = pygame.font.SysFont("comicsans", 20, bold=True)  # Smaller font for cleaner UI

    hero_x, hero_y = WIDTH//2, HEIGHT//2
    hero_speed = 7 if not hard_mode else 9  # Slightly faster for better feel
    swords = 2 if not hard_mode else 3  # More swords for better gameplay
    sword_angle = 0
    blade_style = 0  # 0=classic, 1=flame, 2=ice, 3=lightning

    tick = 0
    score = 0
    stage = 1
    stage_enemies_killed = 0
    stage_target = 8 if not hard_mode else 12  # Shorter stages for better pacing
    boss = None
    boss_hp = 0
    boss_max_hp = 0
    running = True
    effects = {"shield":0, "speed":0, "multi":0, "slow":0}
    particles = []
    enemies = []
    enemy_spawn_timer = 0
    powerups = []
    mode_text = "HARD MODE" if hard_mode else "NORMAL MODE"
    instr = f"{mode_text} - Arrows/WASD: Move  TAB: Blade Style  Complete stages!"
    death_message = None
    death_tick = 0
    stage_complete_timer = 0
    
    # Unique elemental mastery system
    elemental_energy = {"fire": 0, "ice": 0, "lightning": 0}  # Gained by defeating enemies with matching blade
    elemental_abilities = {"fire": False, "ice": False, "lightning": False}  # Unlocked at 10 energy each
    ability_cooldowns = {"fire": 0, "ice": 0, "lightning": 0}
    elemental_aura = None  # Current active aura
    aura_timer = 0

    while running:
        tick += 1
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return "menu"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_TAB:
                    blade_style = (blade_style + 1) % 4
                # Elemental abilities (1, 2, 3 keys)
                if event.key == pygame.K_1 and elemental_abilities["fire"] and ability_cooldowns["fire"] == 0:
                    elemental_aura = "fire"
                    aura_timer = 300  # 5 seconds
                    ability_cooldowns["fire"] = 600  # 10 second cooldown
                if event.key == pygame.K_2 and elemental_abilities["ice"] and ability_cooldowns["ice"] == 0:
                    elemental_aura = "ice"
                    aura_timer = 300
                    ability_cooldowns["ice"] = 600
                if event.key == pygame.K_3 and elemental_abilities["lightning"] and ability_cooldowns["lightning"] == 0:
                    elemental_aura = "lightning"
                    aura_timer = 300
                    ability_cooldowns["lightning"] = 600

        keys = pygame.key.get_pressed()
        move = [0,0]
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move[0] -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move[0] += 1
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move[1] -= 1
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move[1] += 1
        speed = hero_speed + (2 if effects["speed"]>0 else 0)
        if move[0] or move[1]:
            norm = math.hypot(move[0], move[1])
            hero_x += int(speed * move[0]/(norm if norm else 1))
            hero_y += int(speed * move[1]/(norm if norm else 1))
        hero_x = max(40, min(WIDTH-40, hero_x))
        hero_y = max(40, min(HEIGHT-40, hero_y))

        draw_animated_background(SCREEN, tick)
        draw_powerup_effects(SCREEN, (hero_x, hero_y), tick, effects)

        sword_count = swords + (2 if effects["multi"]>0 else 0)
        sword_angle += 0.05 + 0.03*sword_count
        sword_positions = []
        for i in range(sword_count):
            angle = sword_angle + i*2*math.pi/sword_count
            sx = int(hero_x + 48*math.cos(angle))
            sy = int(hero_y + 48*math.sin(angle))
            sword_positions.append((sx, sy))
            
            # Cool blade designs based on style
            if blade_style == 0:  # Classic
                pygame.draw.polygon(SCREEN, (220,220,255), [
                    (sx+int(18*math.cos(angle)), sy+int(6*math.sin(angle))),
                    (sx-int(18*math.cos(angle)), sy-int(6*math.sin(angle))),
                    (sx-int(8*math.cos(angle+math.pi/2)), sy-int(8*math.sin(angle+math.pi/2))),
                    (sx+int(8*math.cos(angle+math.pi/2)), sy+int(8*math.sin(angle+math.pi/2))),
                ])
                pygame.draw.circle(SCREEN, (255,255,255), (sx, sy), 6)
            elif blade_style == 1:  # Flame Blade
                flame_color = [int(c*255) for c in colorsys.hsv_to_rgb((tick/30)%1, 1, 1)]
                pygame.draw.polygon(SCREEN, flame_color, [
                    (sx+int(20*math.cos(angle)), sy+int(8*math.sin(angle))),
                    (sx-int(20*math.cos(angle)), sy-int(8*math.sin(angle))),
                    (sx-int(10*math.cos(angle+math.pi/2)), sy-int(10*math.sin(angle+math.pi/2))),
                    (sx+int(10*math.cos(angle+math.pi/2)), sy+int(10*math.sin(angle+math.pi/2))),
                ])
                # Flame particles
                for j in range(3):
                    fx = sx + random.randint(-8, 8)
                    fy = sy + random.randint(-8, 8)
                    pygame.draw.circle(SCREEN, (255, 180, 0, 150), (fx, fy), 3)
            elif blade_style == 2:  # Ice Blade
                pygame.draw.polygon(SCREEN, (150, 220, 255), [
                    (sx+int(22*math.cos(angle)), sy+int(4*math.sin(angle))),
                    (sx-int(22*math.cos(angle)), sy-int(4*math.sin(angle))),
                    (sx-int(6*math.cos(angle+math.pi/2)), sy-int(6*math.sin(angle+math.pi/2))),
                    (sx+int(6*math.cos(angle+math.pi/2)), sy+int(6*math.sin(angle+math.pi/2))),
                ])
                pygame.draw.circle(SCREEN, (200, 240, 255), (sx, sy), 8)
                # Ice crystals
                for j in range(4):
                    crystal_angle = angle + j * math.pi/2
                    cx = sx + int(12 * math.cos(crystal_angle))
                    cy = sy + int(12 * math.sin(crystal_angle))
                    pygame.draw.circle(SCREEN, (180, 230, 255), (cx, cy), 2)
            elif blade_style == 3:  # Lightning Blade
                pygame.draw.polygon(SCREEN, (255, 255, 100), [
                    (sx+int(16*math.cos(angle)), sy+int(10*math.sin(angle))),
                    (sx-int(16*math.cos(angle)), sy-int(10*math.sin(angle))),
                    (sx-int(12*math.cos(angle+math.pi/2)), sy-int(12*math.sin(angle+math.pi/2))),
                    (sx+int(12*math.cos(angle+math.pi/2)), sy+int(12*math.sin(angle+math.pi/2))),
                ])
                # Lightning effect
                if tick % 10 < 3:
                    for j in range(2):
                        lx = sx + random.randint(-15, 15)
                        ly = sy + random.randint(-15, 15)
                        pygame.draw.line(SCREEN, (255, 255, 200), (sx, sy), (lx, ly), 2)

        pygame.draw.circle(SCREEN, (80,180,255), (hero_x, hero_y), 28)
        pygame.draw.circle(SCREEN, (255,255,255), (hero_x, hero_y), 18)
        pygame.draw.circle(SCREEN, (0,0,0), (hero_x, hero_y), 8)

        # --- Enemy and Boss Logic ---
        # Check for stage completion
        if stage_enemies_killed >= stage_target and boss is None and stage_complete_timer == 0:
            stage_complete_timer = 180  # 3 seconds
            
        if stage_complete_timer > 0:
            stage_complete_timer -= 1
            if stage_complete_timer == 90:  # Halfway through
                # Spawn boss
                boss_hp = (30 + stage * 15) * (2 if hard_mode else 1)
                boss_max_hp = boss_hp
                spawn_choices = [
                    (random.randint(100, WIDTH-100), -80),
                    (random.randint(100, WIDTH-100), HEIGHT+80),
                    (-80, random.randint(100, HEIGHT-100)),
                    (WIDTH+80, random.randint(100, HEIGHT-100))
                ]
                bx, by = random.choice(spawn_choices)
                boss = [bx, by, random.uniform(0,2*math.pi), random.choice(["shadow", "flame", "ice"])]
            elif stage_complete_timer == 1:
                stage += 1
                stage_enemies_killed = 0
                stage_target = (8 + stage * 4) * (2 if hard_mode else 1)
                
        # Regular enemy spawning (only if no boss)
        if boss is None:
            if effects["slow"] > 0:
                enemy_speed = (1.2 + stage * 0.3) * (1.5 if hard_mode else 1)
            else:
                enemy_speed = (2.2 + stage * 0.5) * (1.5 if hard_mode else 1)
            enemy_spawn_timer += 1
            max_enemies = 4 + stage if not hard_mode else 6 + stage
            spawn_rate = max(25, 70 - stage*4) if not hard_mode else max(15, 50 - stage*4)
            if enemy_spawn_timer >= spawn_rate and len(enemies) < max_enemies and not boss:
                enemy_spawn_timer = 0
                spawn_choices = [
                    (random.randint(0, WIDTH), -60),
                    (random.randint(0, WIDTH), HEIGHT+60),
                    (-60, random.randint(0, HEIGHT)),
                    (WIDTH+60, random.randint(0, HEIGHT))
                ]
                ex, ey = random.choice(spawn_choices)
                enemy_type = "normal" if random.random() > 0.3 else "fast"
                enemy_speed = random.randint(2, 3+stage//2) if enemy_type == "normal" else random.randint(3, 4+stage//2)
                enemies.append([ex, ey, enemy_speed, enemy_type])

        # Move and draw enemies
        for e in enemies:
            dx, dy = hero_x - e[0], hero_y - e[1]
            dist = math.hypot(dx, dy)
            if dist != 0:
                speed_mult = 1.5 if e[3] == "fast" else 1.0
                e[0] += enemy_speed * speed_mult * dx/dist
                e[1] += enemy_speed * speed_mult * dy/dist
            
            # Draw different enemy types
            if e[3] == "fast":
                pygame.draw.circle(SCREEN, (255,150,80), (int(e[0]), int(e[1])), 20)
                pygame.draw.circle(SCREEN, (255,255,255), (int(e[0]), int(e[1])), 10, 2)
                # Speed trails
                for i in range(3):
                    trail_x = e[0] - dx/dist * i * 8
                    trail_y = e[1] - dy/dist * i * 8
                    pygame.draw.circle(SCREEN, (255,200,100,100), (int(trail_x), int(trail_y)), 8-i*2)
            else:
                pygame.draw.circle(SCREEN, (255,80,80), (int(e[0]), int(e[1])), 22)
                pygame.draw.circle(SCREEN, (255,255,255), (int(e[0]), int(e[1])), 12, 2)
                
        # Boss movement and drawing
        if boss:
            dx, dy = hero_x - boss[0], hero_y - boss[1]
            dist = math.hypot(dx, dy)
            if dist != 0:
                boss_speed = (1.5 + stage * 0.2) * (1.3 if hard_mode else 1)
                boss[0] += boss_speed * dx/dist
                boss[1] += boss_speed * dy/dist
            
            # Draw boss based on type
            boss_size = 45
            if boss[3] == "shadow":
                pygame.draw.circle(SCREEN, (80,0,80), (int(boss[0]), int(boss[1])), boss_size)
                pygame.draw.circle(SCREEN, (150,0,150), (int(boss[0]), int(boss[1])), boss_size-10, 3)
            elif boss[3] == "flame":
                pygame.draw.circle(SCREEN, (200,50,0), (int(boss[0]), int(boss[1])), boss_size)
                # Flame aura
                for i in range(8):
                    angle = tick/10 + i * math.pi/4
                    fx = boss[0] + math.cos(angle) * (boss_size + 10)
                    fy = boss[1] + math.sin(angle) * (boss_size + 10)
                    pygame.draw.circle(SCREEN, (255,100,0,150), (int(fx), int(fy)), 8)
            elif boss[3] == "ice":
                pygame.draw.circle(SCREEN, (0,100,200), (int(boss[0]), int(boss[1])), boss_size)
                pygame.draw.circle(SCREEN, (100,200,255), (int(boss[0]), int(boss[1])), boss_size-15, 4)
            
            # Boss HP bar
            bar_width = 200
            bar_height = 20
            bar_x = WIDTH//2 - bar_width//2
            bar_y = 20
            pygame.draw.rect(SCREEN, (100,0,0), (bar_x, bar_y, bar_width, bar_height))
            hp_ratio = boss_hp / boss_max_hp
            pygame.draw.rect(SCREEN, (255,0,0), (bar_x, bar_y, bar_width * hp_ratio, bar_height))
            pygame.draw.rect(SCREEN, (255,255,255), (bar_x, bar_y, bar_width, bar_height), 2)
            
            boss_text = font.render(f"BOSS: {boss[3].upper()} - HP: {boss_hp}/{boss_max_hp}", True, (255,255,255))
            SCREEN.blit(boss_text, (WIDTH//2 - boss_text.get_width()//2, 45))
        # Sword collision with enemies
        for e in enemies[:]:
            for sx, sy in sword_positions:
                if math.hypot(sx-e[0], sy-e[1]) < 25:
                    stage_enemies_killed += 1
                    
                    # Elemental energy gain based on blade style
                    if blade_style == 1:  # Flame blade
                        elemental_energy["fire"] += 1
                        if elemental_energy["fire"] >= 10 and not elemental_abilities["fire"]:
                            elemental_abilities["fire"] = True
                    elif blade_style == 2:  # Ice blade
                        elemental_energy["ice"] += 1
                        if elemental_energy["ice"] >= 10 and not elemental_abilities["ice"]:
                            elemental_abilities["ice"] = True
                    elif blade_style == 3:  # Lightning blade
                        elemental_energy["lightning"] += 1
                        if elemental_energy["lightning"] >= 10 and not elemental_abilities["lightning"]:
                            elemental_abilities["lightning"] = True
                    
                    if e[3] == "fast":
                        score += 3
                    else:
                        score += 2
                    enemies.remove(e)
                    for _ in range(8):
                        particles.append([e[0], e[1], random.uniform(-3,3), random.uniform(-3,3), random.randint(8,15)])
                    break
                    
        # Sword collision with boss
        if boss:
            for sx, sy in sword_positions:
                if math.hypot(sx-boss[0], sy-boss[1]) < 50:
                    boss_hp -= 1
                    score += 5
                    play_eat_beep()
                    for _ in range(8):
                        angle = random.uniform(0, 2*math.pi)
                        speed = random.uniform(2, 5)
                        color = (80,0,80) if boss[3] == "shadow" else (200,50,0) if boss[3] == "flame" else (0,100,200)
                        particles.append([boss[0], boss[1], math.cos(angle)*speed, math.sin(angle)*speed, random.randint(10,18), color])
                    
                    if boss_hp <= 0:
                        score += 50
                        boss = None
                        # Boss defeat effects
                        for _ in range(30):
                            angle = random.uniform(0, 2*math.pi)
                            speed = random.uniform(3, 8)
                            particles.append([boss[0] if boss else hero_x, boss[1] if boss else hero_y, math.cos(angle)*speed, math.sin(angle)*speed, random.randint(15,25), (255,255,0)])
                    break

        # Player collision with enemies
        for e in enemies:
            if math.hypot(e[0]-hero_x, e[1]-hero_y) < 32:
                if effects["shield"] > 0:
                    effects["shield"] = 0
                    play_powerup_beep()
                    for _ in range(16):
                        angle = random.uniform(0, 2*math.pi)
                        speed = random.uniform(2, 5)
                        particles.append([hero_x, hero_y, math.cos(angle)*speed, math.sin(angle)*speed, random.randint(10,18), (0,255,255)])
                    enemies.remove(e)
                else:
                    pygame.mixer.stop()
                    play_death_beep()
                    death_message = f"Stage {stage} - Score: {score} - {mode_text}"
                    death_tick = tick
                    show_achievement(SCREEN, death_message, tick)
                    pygame.display.update()
                    pygame.time.wait(1500)
                    if not hard_mode and stage >= 3:  # Unlock hard mode after stage 3
                        return "hard_mode_unlock"
                    return "menu"
                    
        # Player collision with boss
        if boss and math.hypot(boss[0]-hero_x, boss[1]-hero_y) < 50:
            if effects["shield"] > 0:
                effects["shield"] = 0
                play_powerup_beep()
                for _ in range(20):
                    angle = random.uniform(0, 2*math.pi)
                    speed = random.uniform(2, 5)
                    particles.append([hero_x, hero_y, math.cos(angle)*speed, math.sin(angle)*speed, random.randint(10,18), (0,255,255)])
            else:
                pygame.mixer.stop()
                play_death_beep()
                death_message = f"Defeated by {boss[3].upper()} Boss! Stage {stage} - Score: {score}"
                death_tick = tick
                show_achievement(SCREEN, death_message, tick)
                pygame.display.update()
                pygame.time.wait(1500)
                if not hard_mode and stage >= 3:
                    return "hard_mode_unlock"
                return "menu"

        if random.randint(0, 120) == 0:
            kind = random.choice(["shield", "speed", "multi", "slow", "sword"])
            px = random.randint(60, WIDTH-60)
            py = random.randint(60, HEIGHT-60)
            powerups.append([px, py, kind, 0])

        # Enhanced hero drawing with clear visibility
        hero_color = (0, 255, 0)  # Green for player
        
        # Power-up effects
        if effects["shield"] > 0:
            pygame.draw.circle(SCREEN, (0, 255, 255), (hero_x, hero_y), 38, 5)
            pygame.draw.circle(SCREEN, (100, 255, 255), (hero_x, hero_y), 35, 3)
        if effects["speed"] > 0:
            for i in range(8):
                angle = tick/3 + i*math.pi/4
                x = int(hero_x + 45*math.cos(angle))
                y = int(hero_y + 45*math.sin(angle))
                pygame.draw.line(SCREEN, (0, 255, 0), (hero_x, hero_y), (x, y), 3)
                
        # Enhanced elemental aura effects
        if elemental_aura == "fire":
            pygame.draw.circle(SCREEN, (255, 100, 0), (hero_x, hero_y), 45, 4)
            for i in range(12):
                angle = tick/5 + i*math.pi/6
                flame_x = hero_x + int(35*math.cos(angle))
                flame_y = hero_y + int(35*math.sin(angle))
                pygame.draw.circle(SCREEN, (255, 150, 0), (flame_x, flame_y), 8)
                pygame.draw.circle(SCREEN, (255, 200, 100), (flame_x, flame_y), 4)
        elif elemental_aura == "ice":
            pygame.draw.circle(SCREEN, (100, 200, 255), (hero_x, hero_y), 45, 5)
            for i in range(8):
                angle = tick/8 + i*math.pi/4
                ice_x = hero_x + int(40*math.cos(angle))
                ice_y = hero_y + int(40*math.sin(angle))
                pygame.draw.rect(SCREEN, (150, 220, 255), (ice_x-4, ice_y-4, 8, 8))
                pygame.draw.rect(SCREEN, (200, 240, 255), (ice_x-2, ice_y-2, 4, 4))
        elif elemental_aura == "lightning":
            pygame.draw.circle(SCREEN, (255, 255, 100), (hero_x, hero_y), 45, 4)
            if tick % 6 < 3:
                for i in range(6):
                    angle = random.uniform(0, 2*math.pi)
                    bolt_x = hero_x + int(30*math.cos(angle))
                    bolt_y = hero_y + int(30*math.sin(angle))
                    pygame.draw.line(SCREEN, (255, 255, 200), (hero_x, hero_y), (bolt_x, bolt_y), 4)
                    pygame.draw.line(SCREEN, (255, 255, 255), (hero_x, hero_y), (bolt_x, bolt_y), 2)
        
        # Black outline for hero
        pygame.draw.circle(SCREEN, (0, 0, 0), (hero_x, hero_y), 23)
        pygame.draw.circle(SCREEN, hero_color, (hero_x, hero_y), 20)
        pygame.draw.circle(SCREEN, (150, 255, 150), (hero_x, hero_y), 12)
        
        # Hero details
        pygame.draw.circle(SCREEN, (255, 255, 255), (hero_x-6, hero_y-6), 3)  # Left eye
        pygame.draw.circle(SCREEN, (255, 255, 255), (hero_x+6, hero_y-6), 3)  # Right eye
        pygame.draw.circle(SCREEN, (0, 0, 0), (hero_x-6, hero_y-6), 1)  # Left pupil
        pygame.draw.circle(SCREEN, (0, 0, 0), (hero_x+6, hero_y-6), 1)  # Right pupil
        
        # Player label
        player_font = pygame.font.SysFont("arial", 12, bold=True)
        player_text = player_font.render("YOU", True, (255, 255, 255))
        SCREEN.blit(player_text, (hero_x-player_text.get_width()//2, hero_y+25))

        for p in powerups[:]:
            p[3] += 1
            if p[2] == "shield":
                pygame.draw.circle(SCREEN, (0,255,255), (p[0], p[1]), 20+int(4*math.sin(tick/8)), 4)
            elif p[2] == "speed":
                for i in range(4):
                    angle = tick/8 + i*math.pi/2
                    x = int(p[0] + 24*math.cos(angle))
                    y = int(p[1] + 24*math.sin(angle))
                    pygame.draw.circle(SCREEN, (80,255,80), (x, y), 6)
                pygame.draw.circle(SCREEN, (80,255,80), (p[0], p[1]), 12, 2)
            elif p[2] == "multi":
                for i in range(6):
                    angle = tick/8 + i*math.pi/3
                    x = int(p[0] + 24*math.cos(angle))
                    y = int(p[1] + 24*math.sin(angle))
                    pygame.draw.circle(SCREEN, (255,255,0), (x, y), 6)
                pygame.draw.circle(SCREEN, (255,255,0), (p[0], p[1]), 12, 2)
            elif p[2] == "slow":
                pygame.draw.circle(SCREEN, (255,80,255), (p[0], p[1]), 20+int(4*math.sin(tick/8)), 4)
            elif p[2] == "sword":
                pygame.draw.polygon(SCREEN, (220,220,255), [
                    (p[0]+18, p[1]+6),
                    (p[0]-18, p[1]-6),
                    (p[0]-8, p[1]-8),
                    (p[0]+8, p[1]+8),
                ])
                pygame.draw.circle(SCREEN, (255,255,255), (p[0], p[1]), 8)
            if math.hypot(hero_x-p[0], hero_y-p[1]) < 32:
                if p[2] == "shield":
                    effects["shield"] = 400
                elif p[2] == "speed":
                    effects["speed"] = 400
                elif p[2] == "multi":
                    effects["multi"] = 400
                elif p[2] == "slow":
                    effects["slow"] = 400
                elif p[2] == "sword":
                    swords += 1
                play_powerup_beep()
                for _ in range(16):
                    angle = random.uniform(0, 2*math.pi)
                    speed = random.uniform(2, 5)
                    color = (0,255,255) if p[2]=="shield" else (80,255,80) if p[2]=="speed" else (255,255,0) if p[2]=="multi" else (255,80,255) if p[2]=="slow" else (220,220,255)
                    particles.append([p[0], p[1], math.cos(angle)*speed, math.sin(angle)*speed, random.randint(10,18), color])
                powerups.remove(p)

        for k in effects:
            if effects[k] > 0:
                effects[k] -= 1
                
        # Update elemental system timers
        if aura_timer > 0:
            aura_timer -= 1
        else:
            elemental_aura = None
            
        for element in ability_cooldowns:
            if ability_cooldowns[element] > 0:
                ability_cooldowns[element] -= 1

        for part in particles[:]:
            part[0] += part[2]
            part[1] += part[3]
            part[4] -= 1
            if part[4] <= 0:
                particles.remove(part)
            else:
                # Handle particles with or without color
                color = part[5] if len(part) > 5 else (255, 255, 255)
                pygame.draw.circle(SCREEN, color, (int(part[0]), int(part[1])), max(1,part[4]//3))

        # UI Display
        score_text = font.render(f"Score: {score}", True, (255,255,255))
        SCREEN.blit(score_text, (10,10))
        
        stage_text = font.render(f"Stage: {stage}", True, (255,255,100))
        SCREEN.blit(stage_text, (10,50))
        
        progress_text = font.render(f"Progress: {stage_enemies_killed}/{stage_target}", True, (100,255,100))
        SCREEN.blit(progress_text, (10,90))
        
        sword_text = font.render(f"Swords: {swords}", True, (220,220,255))
        SCREEN.blit(sword_text, (10,130))
        
        blade_styles = ["Classic", "Flame", "Ice", "Lightning"]
        style_text = font.render(f"Blade: {blade_styles[blade_style]}", True, (200,200,255))
        SCREEN.blit(style_text, (10,170))
        
        mode_display = font.render(mode_text, True, (255,100,100) if hard_mode else (100,255,100))
        SCREEN.blit(mode_display, (WIDTH-200, 10))
        
        # Compact elemental energy display
        small_font = pygame.font.SysFont("arial", 14, bold=True)
        energy_y = 200
        for i, (element, energy) in enumerate(elemental_energy.items()):
            color = (255,100,100) if element == "fire" else (100,200,255) if element == "ice" else (255,255,100)
            energy_text = small_font.render(f"{element[0].upper()}: {energy}/10", True, color)
            SCREEN.blit(energy_text, (10, energy_y + i*18))
            
            # Show ability availability (compact)
            if elemental_abilities[element]:
                key_num = str(i+1)
                if ability_cooldowns[element] == 0:
                    ability_text = small_font.render(f"[{key_num}] Ready", True, color)
                else:
                    cooldown_sec = ability_cooldowns[element] // 60 + 1
                    ability_text = small_font.render(f"[{key_num}] {cooldown_sec}s", True, (150,150,150))
                SCREEN.blit(ability_text, (80, energy_y + i*18))
                
        # Compact active aura indicator
        if elemental_aura:
            aura_color = (255,100,100) if elemental_aura == "fire" else (100,200,255) if elemental_aura == "ice" else (255,255,100)
            small_font = pygame.font.SysFont("arial", 16, bold=True)
            aura_text = small_font.render(f"{elemental_aura.upper()} AURA ({aura_timer//60+1}s)", True, aura_color)
            SCREEN.blit(aura_text, (WIDTH//2 - aura_text.get_width()//2, 30))
        
        if stage_complete_timer > 0:
            complete_text = font.render("STAGE COMPLETE! BOSS INCOMING!", True, (255,255,0))
            SCREEN.blit(complete_text, (WIDTH//2 - complete_text.get_width()//2, HEIGHT//2 - 50))
        
        # Minimal UI - just essential info
        small_font = pygame.font.SysFont("arial", 14, bold=True)
        instr_bg = pygame.Rect(10, HEIGHT-35, WIDTH-20, 25)
        pygame.draw.rect(SCREEN, (0, 0, 0, 180), instr_bg, border_radius=5)
        
        instr = f"WASD: Move | TAB: Blade | 1/2/3: Auras | {['Classic', 'Flame', 'Ice', 'Lightning'][blade_style]} Blade"
        instr_surf = small_font.render(instr, True, (255, 255, 255))
        SCREEN.blit(instr_surf, (15, HEIGHT-30))

        pygame.display.update()
        CLOCK.tick(60)