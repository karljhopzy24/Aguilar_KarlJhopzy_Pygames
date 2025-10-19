import pygame
import sys
import face_shooter
import rocket_escape
import blade_guardians
import menu
import math

pygame.init()

WIDTH, HEIGHT = 480, 640  # Increased width for better gameplay
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
CLOCK = pygame.time.Clock()

def main():
    hard_mode_unlocked = False
    
    while True:
        selected_game = menu.run(SCREEN, CLOCK, hard_mode_unlocked)
        
        if selected_game == "face_shooter":
            result = face_shooter.run(SCREEN, CLOCK)
        elif selected_game == "rocket_escape":
            result = rocket_escape.run(SCREEN, CLOCK)
        elif selected_game == "blade_guardians":
            result = blade_guardians.run(SCREEN, CLOCK, hard_mode=False)
        elif selected_game == "blade_guardians_hard":
            result = blade_guardians.run(SCREEN, CLOCK, hard_mode=True)
        else:
            break  # Exit if menu returns something unexpected
            
        # Handle special results
        if result == "hard_mode_unlock":
            hard_mode_unlocked = True
            # Show unlock message
            font = pygame.font.SysFont("comicsans", 36, bold=True)
            SCREEN.fill((0, 0, 0))
            unlock_text = font.render("🔥 HARD MODE UNLOCKED! 🔥", True, (255, 100, 100))
            desc_text = font.render("You can now access Blade Guardians HARD MODE!", True, (255, 255, 255))
            continue_text = font.render("Press any key to continue...", True, (200, 200, 200))
            
            SCREEN.blit(unlock_text, (WIDTH//2 - unlock_text.get_width()//2, HEIGHT//2 - 60))
            SCREEN.blit(desc_text, (WIDTH//2 - desc_text.get_width()//2, HEIGHT//2))
            SCREEN.blit(continue_text, (WIDTH//2 - continue_text.get_width()//2, HEIGHT//2 + 60))
            
            pygame.display.update()
            
            # Wait for key press
            waiting = True
            while waiting:
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit()
                    if event.type == pygame.KEYDOWN:
                        waiting = False
                        break

if __name__ == "__main__":
    main()
