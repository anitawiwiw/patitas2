import pygame
import os

class AudioManager:
    """Gestor simple de audio para música y efectos"""
    
    def __init__(self):
        self.music_volume = 0.7
        self.sfx_volume = 0.8
        self.current_music = None
        
    def play_music(self, filepath, loop=True):
        """Reproduce música de fondo en bucle"""
        try:
            if os.path.exists(filepath):
                pygame.mixer.music.load(filepath)
                pygame.mixer.music.set_volume(self.music_volume)
                
                if loop:
                    pygame.mixer.music.play(-1)  # -1 = bucle infinito
                else:
                    pygame.mixer.music.play(1)   # 1 = una vez
                
                self.current_music = filepath
                print(f"🎵 Música iniciada: {filepath}")
                return True
            else:
                print(f"❌ Archivo no encontrado: {filepath}")
                return False
        except Exception as e:
            print(f"❌ Error reproduciendo música: {e}")
            return False
    
    def play_sound(self, filepath):
        """Reproduce un efecto de sonido"""
        try:
            if os.path.exists(filepath):
                sound = pygame.mixer.Sound(filepath)
                sound.set_volume(self.sfx_volume)
                sound.play()
                return sound
            else:
                print(f"❌ Sonido no encontrado: {filepath}")
                return None
        except Exception as e:
            print(f"❌ Error reproduciendo sonido: {e}")
            return None
    
    def stop_music(self):
        """Detiene la música"""
        if pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()
            self.current_music = None
    
    def set_music_volume(self, volume):
        """Ajusta el volumen de la música (0.0 a 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.music_volume)
    
    def set_sfx_volume(self, volume):
        """Ajusta el volumen de efectos (0.0 a 1.0)"""
        self.sfx_volume = max(0.0, min(1.0, volume))

# Instancia global del gestor de audio
audio_manager = AudioManager()