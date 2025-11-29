import pygame
from settings import PALETTE

class Narrator:
    """Narrador externo con subtítulos"""
    def __init__(self, font):
        self.font = font
        self.queue = []
        self.active = None
        self.timer = 0.0
        self.visible_time = 4.0  # Más tiempo para leer los diálogos

    def say(self, text):
        """Añade texto a la cola del narrador"""
        self.queue.append(text)
        print(f"Narrador: {text}")  # Debug en consola

    def clear(self):
        """Limpia todos los mensajes pendientes"""
        self.queue.clear()
        self.active = None
        self.timer = 0.0

    def update(self, dt):
        """Actualiza el estado del narrador"""
        if not self.active and self.queue:
            # Mostrar siguiente mensaje en la cola
            self.active = self.queue.pop(0)
            self.timer = 0.0
            print(f"Mostrando: {self.active}")  # Debug en consola
        
        if self.active:
            self.timer += dt
            # Ocultar mensaje después del tiempo visible
            if self.timer >= self.visible_time:
                self.active = None

    def draw(self, surf):
        """Dibuja el subtítulo activo en la pantalla"""
        if not self.active: 
            return
            
        margin = 30
        text = self.active
        w, h = surf.get_size()
        
        # Crear caja semi-transparente para mejor legibilidad
        box_height = 90
        box = pygame.Surface((w, box_height), pygame.SRCALPHA)
        box.fill((25, 20, 15, 220))  # Más opaco
        surf.blit(box, (0, h - box_height))
        
        # Dibujar texto del narrador
        rendered = self.font.render(text, True, PALETTE["white"])
        text_y = h - box_height + 20
        surf.blit(rendered, (margin, text_y))
        
        # Indicador de que hay más texto
        if self.queue:
            indicator = self.font.render("... (clic para continuar)", True, PALETTE["accent2"])
            surf.blit(indicator, (w - 200, text_y))