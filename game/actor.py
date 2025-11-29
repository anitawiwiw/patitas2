import pygame
from settings import PALETTE

class Tobi:
    """Protagonista del juego - Perro mestizo en busca de Clara"""
    def __init__(self, x, y):
        self.pos = pygame.Vector2(x, y)
        self.target = pygame.Vector2(x, y)
        self.speed = 160
        self.radius = 80  # Mucho más grande
        self.mood = "triste"
        
        # Sprites más grandes
        self.sprites = {}
        try:
            img = pygame.image.load("assets/images/tobi-caminando-triste.png").convert_alpha()
            self.sprites["triste"] = pygame.transform.smoothscale(img, (160, 120))
            
            img = pygame.image.load("assets/images/tobi-feliz.png").convert_alpha()
            self.sprites["feliz_estatico"] = pygame.transform.smoothscale(img, (160, 120))
            
        except Exception as e:
            print(f"Error cargando sprites de Tobi: {e}")
            self.sprites = None

    def move_to(self, x, y):
        """Mueve a Tobi manteniéndolo en el suelo"""
        self.target.update(x, y)

    def set_mood(self, mood):
        self.mood = mood

    def update(self, dt):
        delta = self.target - self.pos
        distance = delta.length()
        
        if distance > 2:
            step = min(self.speed * dt, distance)
            self.pos += delta.normalize() * step
            return True
        return False

    def draw(self, surf):
        if self.sprites:
            is_moving = (self.target - self.pos).length() > 2
            sprite_key = self.mood if is_moving else f"{self.mood}_estatico"
            sprite = self.sprites.get(sprite_key, self.sprites.get("triste"))
            if sprite:
                rect = sprite.get_rect(center=(int(self.pos.x), int(self.pos.y)))
                surf.blit(sprite, rect)
        else:
            color = (210, 170, 100) if self.mood == "feliz" else (180, 150, 90)
            pygame.draw.circle(surf, color, (int(self.pos.x), int(self.pos.y)), self.radius)
            pygame.draw.circle(surf, (80, 60, 40), (int(self.pos.x), int(self.pos.y)), self.radius, 3)


class Bruno:
    """Perro guardián del parque - Bulldog inglés"""
    def __init__(self, x, y):
        self.rect = pygame.Rect(0, 0, 180, 135)  # Mucho más grande
        self.rect.center = (x, y)
        self.mood = "gruñon"
        self.has_bone = False
        
        self.sprites = {}
        try:
            img = pygame.image.load("assets/images/bruno-frente.png").convert_alpha()
            self.sprites["frente"] = pygame.transform.smoothscale(img, (180, 135))
        except Exception as e:
            print(f"Error cargando sprites de Bruno: {e}")
            self.sprites = None

    def give_bone(self):
        self.has_bone = True
        self.mood = "contento"

    def draw(self, surf):
        if self.sprites:
            sprite = self.sprites.get("frente")
            if sprite:
                rect = sprite.get_rect(center=self.rect.center)
                surf.blit(sprite, rect)
        else:
            color = (160, 120, 80) if self.mood == "gruñon" else (180, 140, 100)
            pygame.draw.ellipse(surf, color, self.rect)
            pygame.draw.ellipse(surf, (80, 60, 40), self.rect, width=3)


class Luna:
    """Perra del mercado - Border Collie"""
    def __init__(self, x, y):
        self.rect = pygame.Rect(0, 0, 160, 120)  # Tamaño similar a Tobi
        self.rect.center = (x, y)
        self.has_puppy = False
        self.worried = True
        
        try:
            img = pygame.image.load("assets/images/luna.png").convert_alpha()
            self.sprite = pygame.transform.smoothscale(img, (160, 120))
        except Exception as e:
            print(f"Error cargando sprite de Luna: {e}")
            self.sprite = None

    def give_puppy(self):
        """Luna recupera a su cachorro"""
        self.has_puppy = True
        self.worried = False

    def draw(self, surf):
        """Dibuja a Luna en la pantalla"""
        if self.sprite:
            rect = self.sprite.get_rect(center=self.rect.center)
            surf.blit(self.sprite, rect)
        else:
            color = (200, 200, 220) if not self.worried else (180, 180, 200)
            pygame.draw.ellipse(surf, color, self.rect)
            pygame.draw.ellipse(surf, (40, 40, 60), self.rect, width=3)


class Max:
    """Cachorro de Luna - Border Collie bebé"""
    def __init__(self, x, y):
        self.rect = pygame.Rect(0, 0, 80, 60)  # Más pequeño pero visible
        self.rect.center = (x, y)
        self.hidden = True
        
        try:
            img = pygame.image.load("assets/images/max.png").convert_alpha()
            self.sprite = pygame.transform.smoothscale(img, (80, 60))
        except Exception as e:
            print(f"Error cargando sprite de Max: {e}")
            self.sprite = None

    def draw(self, surf):
        """Dibuja a Max en la pantalla"""
        if self.sprite:
            rect = self.sprite.get_rect(center=self.rect.center)
            surf.blit(self.sprite, rect)
        else:
            color = (150, 150, 170)
            pygame.draw.ellipse(surf, color, self.rect)
            pygame.draw.ellipse(surf, (80, 80, 100), self.rect, width=2)


class InteractiveObject:
    """Objeto interactivo en el escenario"""
    def __init__(self, x, y, width, height, obj_type, name):
        self.rect = pygame.Rect(x, y, width, height)
        self.obj_type = obj_type
        self.name = name
        self.collected = False
        self.sprite = None
        
        try:
            img_path = f"assets/images/{obj_type}.png"
            img = pygame.image.load(img_path).convert_alpha()
            self.sprite = pygame.transform.smoothscale(img, (width, height))
        except Exception as e:
            print(f"Error cargando sprite de {obj_type}: {e}")

    def draw(self, surf):
        if not self.collected:
            if self.sprite:
                surf.blit(self.sprite, self.rect)
            else:
                colors = {
                    "hueso": (240, 240, 220),
                    "pañuelo": (255, 150, 180),
                    "muñeco": (180, 120, 80)
                }
                color = colors.get(self.obj_type, (200, 200, 200))
                pygame.draw.rect(surf, color, self.rect, border_radius=8)
                pygame.draw.rect(surf, (100, 100, 100), self.rect, 2, border_radius=8)

    def collect(self):
        """Marca el objeto como recolectado"""
        self.collected = True
        return self.obj_type