import pygame
from settings import PALETTE

class Button:
    """
    Botón interactivo para la interfaz de usuario
    """
    def __init__(self, rect, text, font, on_click, tooltip=""):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.on_click = on_click
        self.tooltip = tooltip
        self.hover = False
        self.pressed = False
        
        # Intentar cargar skin personalizada
        try:
            img = pygame.image.load("assets/images/ui_button.png").convert_alpha()
            self.skin = pygame.transform.smoothscale(img, (self.rect.w, self.rect.h))
        except Exception:
            self.skin = None

    def handle_event(self, event, audio=None):
        """Maneja eventos del mouse para el botón"""
        if event.type == pygame.MOUSEMOTION:
            self.hover = self.rect.collidepoint(event.pos)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and self.rect.collidepoint(event.pos):
                # Reproducir sonido si está disponible
                if audio:
                    try:
                        audio.play_click()
                    except:
                        pass
                # Ejecutar acción del botón
                if self.on_click:
                    self.on_click()
            self.pressed = False

    def draw(self, surf):
        """Dibuja el botón en la superficie"""
        # Dibujar botón con skin o estilo por defecto
        if self.skin:
            surf.blit(self.skin, self.rect.topleft)
        else:
            # Estilo por defecto acorde al tema "cozy"
            if self.pressed:
                color = PALETTE["shadow"]  # Más oscuro cuando se presiona
            elif self.hover:
                color = PALETTE["accent2"]  # Color hover
            else:
                color = PALETTE["accent"]   # Color normal
            
            # Fondo del botón
            pygame.draw.rect(surf, color, self.rect, border_radius=10)
            # Borde
            pygame.draw.rect(surf, PALETTE["shadow"], self.rect, width=2, border_radius=10)
        
        # Texto del botón
        text_color = PALETTE["text"] if not self.pressed else PALETTE["white"]
        txt_surface = self.font.render(self.text, True, text_color)
        txt_rect = txt_surface.get_rect(center=self.rect.center)
        surf.blit(txt_surface, txt_rect)
        
        # Tooltip (si está hover y tiene tooltip)
        if self.hover and self.tooltip:
            self._draw_tooltip(surf)

    def _draw_tooltip(self, surf):
        """Dibuja un tooltip sobre el botón"""
        tooltip_font = pygame.font.Font(None, 20)
        tooltip_surface = tooltip_font.render(self.tooltip, True, PALETTE["white"])
        tooltip_rect = tooltip_surface.get_rect()
        
        # Posicionar tooltip arriba del botón
        tooltip_rect.midbottom = self.rect.midtop
        tooltip_rect.y -= 5
        
        # Fondo del tooltip
        bg_rect = tooltip_rect.inflate(10, 5)
        pygame.draw.rect(surf, (0, 0, 0, 180), bg_rect, border_radius=5)
        pygame.draw.rect(surf, PALETTE["accent"], bg_rect, width=1, border_radius=5)
        
        surf.blit(tooltip_surface, tooltip_rect)


class DialogBox:
    """
    Caja de diálogo para conversaciones con NPCs
    """
    def __init__(self, font, npc_name=""):
        self.font = font
        self.npc_name = npc_name
        self.lines = []
        self.current_line = 0
        self.visible = False
        self.char_index = 0
        self.speed = 0.05  # segundos por carácter
        self.timer = 0.0

    def show(self, npc_name, lines):
        """Muestra un diálogo"""
        self.npc_name = npc_name
        self.lines = lines
        self.current_line = 0
        self.char_index = 0
        self.visible = True
        self.timer = 0.0

    def hide(self):
        """Oculta el diálogo"""
        self.visible = False
        self.lines = []

    def update(self, dt):
        """Actualiza la animación del texto"""
        if not self.visible or not self.lines:
            return

        self.timer += dt
        if self.timer >= self.speed and self.char_index < len(self.lines[self.current_line]):
            self.char_index += 1
            self.timer = 0.0

    def handle_event(self, event):
        """Maneja clics para avanzar diálogo"""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.visible:
            if self.char_index < len(self.lines[self.current_line]):
                # Completar línea actual
                self.char_index = len(self.lines[self.current_line])
            else:
                # Avanzar a siguiente línea o cerrar
                self.current_line += 1
                self.char_index = 0
                if self.current_line >= len(self.lines):
                    self.hide()

    def draw(self, surf):
        """Dibuja la caja de diálogo"""
        if not self.visible or not self.lines:
            return

        w, h = surf.get_size()
        box_height = 150
        box = pygame.Surface((w, box_height), pygame.SRCALPHA)
        
        # Fondo semi-transparente
        box.fill((40, 35, 30, 220))
        surf.blit(box, (0, h - box_height))

        # Nombre del NPC
        if self.npc_name:
            name_surface = self.font.render(self.npc_name + ":", True, PALETTE["highlight"])
            surf.blit(name_surface, (20, h - box_height + 15))

        # Texto del diálogo (animado)
        current_text = self.lines[self.current_line][:self.char_index]
        text_surface = self.font.render(current_text, True, PALETTE["white"])
        surf.blit(text_surface, (20, h - box_height + 50))

        # Indicador para continuar
        if self.char_index >= len(self.lines[self.current_line]):
            continue_text = self.font.render("Clic para continuar...", True, PALETTE["accent2"])
            surf.blit(continue_text, (w - 200, h - 30))