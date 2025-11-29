import pygame
class SceneManager:
    """
    Gestiona las escenas del juego: transiciones, actualización y dibujo
    """
    def __init__(self):
        self.scenes = {}
        self.current_scene = None
        self.next_scene = None
        self.transition_time = 0.0
        self.transition_duration = 0.5  # segundos para transición

    def register(self, name, scene):
        """Registra una nueva escena en el manager"""
        self.scenes[name] = scene

    def switch_to(self, name):
        """Cambia a una escena registrada"""
        if name in self.scenes:
            self.next_scene = name
            self.transition_time = 0.0

    def handle_event(self, event):
        """Pasa los eventos a la escena actual"""
        if self.current_scene:
            self.current_scene.handle_event(event)

    def update(self, dt):
        """Actualiza la escena actual y maneja transiciones"""
        # Manejar transición entre escenas
        if self.next_scene and self.next_scene != self.current_scene:
            self.transition_time += dt
            
            if self.transition_time >= self.transition_duration:
                # Cambiar escena
                if self.current_scene:
                    self.current_scene.cleanup()
                
                self.current_scene = self.scenes[self.next_scene]
                self.current_scene.startup()
                self.next_scene = None
                self.transition_time = 0.0
            return  # Pausar actualización durante transición
        
        # Actualizar escena actual
        if self.current_scene:
            self.current_scene.update(dt)

    def draw(self, surf):
        """Dibuja la escena actual"""
        if self.current_scene:
            self.current_scene.draw(surf)
            
        # Dibujar efecto de transición (fundido)
        if self.next_scene and self.transition_time > 0:
            alpha = int(255 * (self.transition_time / self.transition_duration))
            if alpha > 255:
                alpha = 255
                
            fade_surface = pygame.Surface(surf.get_size())
            fade_surface.fill((0, 0, 0))
            fade_surface.set_alpha(alpha)
            surf.blit(fade_surface, (0, 0))

    def get_current_scene_name(self):
        """Devuelve el nombre de la escena actual"""
        for name, scene in self.scenes.items():
            if scene == self.current_scene:
                return name
        return None