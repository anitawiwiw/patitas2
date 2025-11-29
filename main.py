import pygame
import sys
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, PALETTE
from scenes.title import TitleScene
from scenes.park import ParkScene
from scenes.market import MarketScene
from scenes.country_road import CountryRoadScene
from scenes.ending import EndingScene
from engine.scene_manager import SceneManager
from game.state import GameState

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("En busca de Clara")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Crear UNA SOLA instancia de GameState para todo el juego
        self.game_state = GameState()
        
        # Manager de escenas
        self.scene_manager = SceneManager()
        
        # Registrar TODAS las escenas pasando la misma instancia de GameState
        self.scene_manager.register("title", TitleScene(self.scene_manager, self.game_state))
        self.scene_manager.register("park", ParkScene(self.scene_manager, self.game_state))
        self.scene_manager.register("market", MarketScene(self.scene_manager, self.game_state))
        self.scene_manager.register("country_road", CountryRoadScene(self.scene_manager, self.game_state))
        self.scene_manager.register("ending", EndingScene(self.scene_manager, self.game_state))
        
        # Empezar con la escena título
        self.scene_manager.switch_to("title")

    def run(self):
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            
            # Manejar eventos
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                self.scene_manager.handle_event(event)
            
            # Actualizar
            self.scene_manager.update(dt)
            
            # Dibujar
            self.screen.fill(PALETTE["background"])
            self.scene_manager.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()