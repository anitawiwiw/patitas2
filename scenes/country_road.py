import pygame
import json
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PALETTE
from game.actor import Tobi
from engine.narrator import Narrator
from engine.ui import Button

class CountryRoadScene:
    def __init__(self, scene_manager, game_state, audio_manager):  # AÑADIDO audio_manager
        self.scene_manager = scene_manager
        self.game_state = game_state
        self.audio_manager = audio_manager  # AÑADIDO: guardar referencia
        self.load_dialogs()
        
        # Fuentes
        self.font = pygame.font.Font(None, 32)
        self.narrator = Narrator(self.font)
        
        # Cargar fondo
        try:
            self.background = pygame.image.load("assets/images/Camino rural.png").convert()
            self.background = pygame.transform.smoothscale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill((120, 150, 100))
        
        # Personaje
        self.tobi = Tobi(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100)
        
        # Estados del nivel
        self.storm_active = False
        self.show_decision = False
        self.decision_made = False
        self.ending_type = None
        self.level_complete = False
        
        # Botones de decisión
        self.decision_buttons = []
        
        # Control de eventos temporizados
        self.storm_timer_set = False
        self.decision_timer_set = False

    def load_dialogs(self):
        """Carga los diálogos del nivel 3"""
        try:
            with open('narrative/level3.json', 'r', encoding='utf-8') as f:
                self.dialogs = json.load(f)
        except Exception as e:
            print(f"Error cargando diálogos nivel 3: {e}")
            self.dialogs = {}

    def startup(self):
        """Inicia el nivel del camino rural"""
        print("Iniciando nivel 3 - Camino Rural")
        
        # Mostrar introducción desde JSON
        if "road_intro" in self.dialogs:
            for line in self.dialogs["road_intro"]["lines"]:
                self.narrator.say(line)
        else:
            # Diálogos por defecto
            self.narrator.say("El viento sopla entre los árboles...")
            self.narrator.say("Cada paso acerca a Tobi a su destino… o tal vez a otro comienzo.")
        
        # Programar tormenta solo una vez
        if not self.storm_timer_set:
            pygame.time.set_timer(pygame.USEREVENT + 1, 4000)
            self.storm_timer_set = True

    def cleanup(self):
        """Limpia el nivel"""
        # Limpiar TODOS los timers
        for timer_id in range(1, 6):
            pygame.time.set_timer(pygame.USEREVENT + timer_id, 0)

    def handle_event(self, event):
        """Maneja eventos del nivel"""
        # Primero manejar movimiento (siempre disponible)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = pygame.mouse.get_pos()
            self.tobi.move_to(mouse_pos[0], mouse_pos[1])
            
            # Si hay narrador activo, clic avanza diálogo
            if self.narrator.active:
                self.narrator.clear()
                return
        
        # Manejar clic en botones de decisión (SOLO si están visibles)
        if self.show_decision and not self.decision_made:
            for button in self.decision_buttons:
                # Pasar audio_manager para sonidos de clic
                button.handle_event(event, audio=self.audio_manager)

        # EVENTOS TEMPORIZADOS
        if event.type == pygame.USEREVENT + 1 and not self.storm_active:
            self.storm_active = True
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)  # Limpiar inmediatamente
            
            # Mostrar tormenta desde JSON
            if "storm_approaches" in self.dialogs:
                for line in self.dialogs["storm_approaches"]["lines"]:
                    self.narrator.say(line)
            else:
                self.narrator.say("El cielo se oscurece amenazadoramente...")
                self.narrator.say("Una tormenta se acerca.")
            
            # Programar decisión solo una vez
            if not self.decision_timer_set:
                pygame.time.set_timer(pygame.USEREVENT + 2, 3000)
                self.decision_timer_set = True
            
        elif event.type == pygame.USEREVENT + 2 and not self.show_decision:
            self.show_decision_buttons()
            pygame.time.set_timer(pygame.USEREVENT + 2, 0)
            
        elif event.type == pygame.USEREVENT + 3:  # Final Clara
            self.level_complete = True
            pygame.time.set_timer(pygame.USEREVENT + 3, 0)
            
        elif event.type == pygame.USEREVENT + 4:  # Final Ernesto
            self.level_complete = True
            pygame.time.set_timer(pygame.USEREVENT + 4, 0)

    def show_decision_buttons(self):
        """Muestra las opciones de decisión final"""
        self.show_decision = True
        
        # Mostrar prompt desde JSON
        if "final_decision" in self.dialogs:
            self.narrator.say(self.dialogs["final_decision"]["prompt"])
        else:
            self.narrator.say("La lluvia borra las huellas... Tobi debe decidir.")
        
        button_width, button_height = 300, 50
        center_x = SCREEN_WIDTH // 2 - button_width // 2
        
        # Textos de botones desde JSON o por defecto
        continue_text = "Seguir a pesar de la tormenta"
        shelter_text = "Buscar refugio"
        
        if ("final_decision" in self.dialogs and 
            "continue" in self.dialogs["final_decision"]):
            continue_text = self.dialogs["final_decision"]["continue"]["choice"]
        if ("final_decision" in self.dialogs and 
            "shelter" in self.dialogs["final_decision"]):
            shelter_text = self.dialogs["final_decision"]["shelter"]["choice"]
        
        # Crear botones - usar lambda para evitar llamada inmediata
        continue_button = Button(
            (center_x, 400, button_width, button_height),
            continue_text,
            self.font,
            lambda: self.choose_continue(),  # Lambda para evitar llamada inmediata
            "Encontrar a Clara sin importar los obstáculos"
        )
        
        shelter_button = Button(
            (center_x, 470, button_width, button_height),
            shelter_text,
            self.font,
            lambda: self.choose_shelter(),  # Lambda para evitar llamada inmediata
            "Buscar seguridad y un nuevo comienzo"
        )
        
        self.decision_buttons = [continue_button, shelter_button]
        print("Botones de decisión creados y visibles")

    def choose_continue(self):
        """Elección: Seguir a pesar de la tormenta"""
        print("Elegido: Seguir a pesar de la tormenta")
        self.decision_made = True
        self.show_decision = False
        self.ending_type = "clara"
        
        # Limpiar botones
        self.decision_buttons = []
        
        # Mostrar secuencia del final desde JSON
        if ("final_decision" in self.dialogs and 
            "continue" in self.dialogs["final_decision"]):
            for line in self.dialogs["final_decision"]["continue"]["lines"]:
                self.narrator.say(line)
        else:
            self.narrator.say("A pesar del barro, Tobi sigue...")
            self.narrator.say("La casa emerge entre la niebla.")
            self.narrator.say("¡Tobi! ¡Volviste!")
            self.narrator.say("Te busqué por todas partes…")
        
        self.game_state.set_flag("final_clara", True)
        self.game_state.add_stat("determinacion", 15)
        
        # Programar cambio de nivel
        pygame.time.set_timer(pygame.USEREVENT + 3, 5000)

    def choose_shelter(self):
        """Elección: Buscar refugio"""
        print("Elegido: Buscar refugio")
        self.decision_made = True
        self.show_decision = False
        self.ending_type = "ernesto"
        
        # Limpiar botones
        self.decision_buttons = []
        
        # Mostrar secuencia del final desde JSON
        if ("final_decision" in self.dialogs and 
            "shelter" in self.dialogs["final_decision"]):
            for line in self.dialogs["final_decision"]["shelter"]["lines"]:
                self.narrator.say(line)
        else:
            self.narrator.say("Tobi se refugia bajo un viejo granero...")
            self.narrator.say("Entre truenos, una linterna se acerca.")
            self.narrator.say("Pobre amigo… vení, ya pasó la lluvia.")
        
        self.game_state.set_flag("final_ernesto", True)
        self.game_state.add_stat("bondad", 10)
        
        # Programar cambio de nivel
        pygame.time.set_timer(pygame.USEREVENT + 4, 5000)

    def update(self, dt):
        """Actualiza el nivel"""
        self.narrator.update(dt)
        self.tobi.update(dt)
        
        # Actualizar botones para hover (solo si están visibles)
        if self.show_decision and not self.decision_made:
            mouse_pos = pygame.mouse.get_pos()
            for button in self.decision_buttons:
                # Crear evento de movimiento para el hover
                motion_event = pygame.event.Event(pygame.MOUSEMOTION, {'pos': mouse_pos})
                button.handle_event(motion_event, audio=self.audio_manager)

        # Cambiar de escena
        if self.level_complete:
            print(f"Cambiando a ending con final: {self.ending_type}")
            self.scene_manager.switch_to("ending")

    def draw(self, surf):
        """Dibuja el nivel"""
        # Fondo
        surf.blit(self.background, (0, 0))
        
        # Efecto de tormenta
        if self.storm_active:
            storm_overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            storm_overlay.fill((50, 50, 80))
            storm_overlay.set_alpha(100)
            surf.blit(storm_overlay, (0, 0))
        
        # Personaje
        self.tobi.draw(surf)
        
        # Narrador
        self.narrator.draw(surf)
        
        # Botones de decisión (solo si están visibles y no se ha tomado decisión)
        if self.show_decision and not self.decision_made:
            for button in self.decision_buttons:
                button.draw(surf)
        
        # Objetivo actual
        if not self.decision_made:
            if self.storm_active and not self.show_decision:
                objective_text = "La tormenta se acerca..."
            elif self.show_decision:
                objective_text = "Toma una decisión importante"
            else:
                objective_text = "Sigue el camino hacia Clara..."
            
            objective_surface = self.font.render(objective_text, True, PALETTE["text"])
            surf.blit(objective_surface, (20, 20))