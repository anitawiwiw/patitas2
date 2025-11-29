# Configuración global del juego
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60

# Paleta de colores acorde al estilo "cozy"
PALETTE = {
    "background": (240, 235, 216),  # Beige claro relajante
    "text": (60, 55, 50),           # Marrón oscuro suave
    "accent": (180, 160, 140),      # Marrón cálido
    "accent2": (200, 180, 160),     # Marrón más claro para hover
    "shadow": (120, 110, 100),      # Sombra suave
    "white": (255, 255, 255),
    "highlight": (255, 200, 180)    # Destello suave
}

# Rutas de assets
ASSETS_PATH = {
    "images": "assets/images/",
    "audio": "assets/audio/",
    "fonts": "assets/fonts/"
}

# Configuración del narrador
NARRATOR_CONFIG = {
    "visible_time": 3.5,  # segundos por línea
    "beep_sound": "assets/audio/narrator_beep.wav"
}

# Configuración de personajes
CHARACTER_CONFIG = {
    "tobi_speed": 160,
    "interaction_distance": 100
}