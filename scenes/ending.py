import pygame
import json
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PALETTE
from engine.ui import Button

class EndingScene:
    def __init__(self, scene_manager, game_state, audio_manager):  # AÑADIDO audio_manager
        self.scene_manager = scene_manager
        self.game_state = game_state
        self.audio_manager = audio_manager  # AÑADIDO: guardar referencia
        self.load_ending_data()
        
        # Fuentes
        self.font_large = pygame.font.Font(None, 64)
        self.font_medium = pygame.font.Font(None, 32)
        self.font_small = pygame.font.Font(None, 24)
        
        # Cargar imagen de final
        self.ending_image = None
        self.load_ending_image()
        
        # Botones
        self.setup_buttons()
        
        # Texto del final
        self.ending_title = ""
        self.ending_description = ""
        self.stats_summary = []
        self.determine_ending()
    def load_ending_data(self):
        """Carga los datos de finales"""
        try:
            with open('narrative/level3.json', 'r', encoding='utf-8') as f:
                self.ending_data = json.load(f)
        except Exception as e:
            print(f"Error cargando datos de finales: {e}")
            self.ending_data = {}

    def load_ending_image(self):
        """Carga la imagen correspondiente al final"""
        try:
            if self.game_state.check_flag("final_clara"):
                image_path = "assets/images/clara-con-tobi.png"
            else:
                image_path = "assets/images/emesto-con-tobi.png"
            
            self.ending_image = pygame.image.load(image_path).convert_alpha()
            self.ending_image = pygame.transform.smoothscale(self.ending_image, (400, 300))
        except Exception as e:
            print(f"Error cargando imagen de final: {e}")
            self.ending_image = None

    def setup_buttons(self):
        """Configura los botones del final"""
        button_width, button_height = 200, 50
        center_x = SCREEN_WIDTH // 2 - button_width // 2
        
        self.restart_button = Button(
            (center_x, 500, button_width, button_height),
            "Jugar de nuevo",
            self.font_medium,
            self.restart_game
        )
        
        self.quit_button = Button(
            (center_x, 570, button_width, button_height),
            "Salir",
            self.font_medium,
            self.quit_game
        )

    def determine_ending(self):
        """Determina qué final mostrar"""
        if self.game_state.check_flag("final_clara"):
            self.ending_title = "Reencuentro"
            self.ending_description = "Después de la tormenta, el amor encuentra su camino a casa."
        elif self.game_state.check_flag("final_ernesto"):
            self.ending_title = "Nuevo Hogar"
            self.ending_description = "A veces, los caminos inesperados nos llevan donde necesitamos estar."
        else:
            self.ending_title = "Viaje Incompleto"
            self.ending_description = "Tu aventura aún tiene caminos por explorar..."
        
        self.generate_stats_summary()

    def generate_stats_summary(self):
        """Genera un resumen de las estadísticas del jugador"""
        stats = self.game_state.stats
        total_points = sum(stats.values())
        
        self.stats_summary = [
            f"Bondad: {stats.get('bondad', 0)}",
            f"Determinación: {stats.get('determinacion', 0)}",
            f"Curiosidad: {stats.get('curiosidad', 0)}",
            f"Confianza: {stats.get('confianza', 0)}",
            f"Puntos totales: {total_points}"
        ]

    def restart_game(self):
        """Reinicia el juego"""
        self.game_state.reset()
        self.scene_manager.switch_to("title")

    def quit_game(self):
        """Sale del juego"""
        pygame.quit()
        import sys
        sys.exit()

    def startup(self):
        """Inicia la escena de final"""
        print("Mostrando pantalla de final")

    def cleanup(self):
        """Limpia la escena de final"""
        pass

    def handle_event(self, event):
        """Maneja eventos del final"""
        self.restart_button.handle_event(event, audio=self.audio_manager)
        self.quit_button.handle_event(event, audio=self.audio_manager)


    def update(self, dt):
        """Actualiza la escena de final"""
        pass

    def draw(self, surf):
        """Dibuja la pantalla de final"""
        surf.fill(PALETTE["background"])
        
        title_surface = self.font_large.render(self.ending_title, True, PALETTE["text"])
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH//2, 80))
        surf.blit(title_surface, title_rect)
        
        desc_surface = self.font_medium.render(self.ending_description, True, PALETTE["accent"])
        desc_rect = desc_surface.get_rect(center=(SCREEN_WIDTH//2, 140))
        surf.blit(desc_surface, desc_rect)
        
        if self.ending_image:
            img_rect = self.ending_image.get_rect(center=(SCREEN_WIDTH//2, 300))
            surf.blit(self.ending_image, img_rect)
        
        stats_y = 380
        for stat_line in self.stats_summary:
            stat_surface = self.font_small.render(stat_line, True, PALETTE["text"])
            stat_rect = stat_surface.get_rect(center=(SCREEN_WIDTH//2, stats_y))
            surf.blit(stat_surface, stat_rect)
            stats_y += 30
        
        self.restart_button.draw(surf)
        self.quit_button.draw(surf)