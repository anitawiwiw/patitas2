import pygame
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PALETTE
from engine.ui import Button

class TitleScene:
    def __init__(self, scene_manager, game_state, audio_manager):
        self.scene_manager = scene_manager
        self.game_state = game_state
        self.audio_manager = audio_manager  # Guardar referencia al gestor de audio
        
        # Fuentes simples
        self.font_title = pygame.font.Font(None, 72)
        self.font_button = pygame.font.Font(None, 32)
        
        # Fondo
        self.background = self.load_background()
        
        # Botones simples
        self.setup_buttons()

    def load_background(self):
        """Carga el fondo de manera simple"""
        try:
            bg = pygame.image.load("assets/images/titulo.png").convert()
            return pygame.transform.smoothscale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            bg.fill(PALETTE["background"])
            return bg

    def setup_buttons(self):
        """Configura botones simples"""
        w, h = 250, 50
        x = SCREEN_WIDTH // 2 - w // 2
        
        self.start_button = Button(
            (x, 400, w, h), 
            "Comenzar", 
            self.font_button, 
            self.start_game,
            "Iniciar la aventura"
        )
        
        self.quit_button = Button(
            (x, 470, w, h), 
            "Salir", 
            self.font_button, 
            self.quit_game,
            "Salir del juego"
        )

    def start_game(self):
        print("🎮 Iniciando juego...")
        self.scene_manager.switch_to("park")

    def quit_game(self):
        print("👋 Saliendo del juego...")
        pygame.quit()
        import sys
        sys.exit()

    def startup(self):
        print("🏠 Pantalla de título lista")

    def cleanup(self):
        pass

    def handle_event(self, event):
        # Pasar audio_manager a los botones para sonidos de clic
        self.start_button.handle_event(event, audio=self.audio_manager)
        self.quit_button.handle_event(event, audio=self.audio_manager)

    def update(self, dt):
        pass

    def draw(self, surf):
        """Dibujo simple"""
        # Fondo
        surf.blit(self.background, (0, 0))
        
        # Título simple
        title = self.font_title.render("Patitas Perdidas", True, PALETTE["text"])
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 200))
        surf.blit(title, title_rect)
        
        # Subtítulo
        subtitle = pygame.font.Font(None, 28).render("Una historia de lealtad", True, PALETTE["accent"])
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH//2, 270))
        surf.blit(subtitle, subtitle_rect)
        
        # Botones
        self.start_button.draw(surf)
        self.quit_button.draw(surf)