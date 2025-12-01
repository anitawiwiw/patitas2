import pygame
import json
import random
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PALETTE
from game.actor import Tobi, Luna, Max, InteractiveObject
from engine.narrator import Narrator
from engine.ui import DialogBox

class MarketScene:
    def __init__(self, scene_manager, game_state, audio_manager):  # AÑADIDO audio_manager
        self.scene_manager = scene_manager
        self.game_state = game_state
        self.audio_manager = audio_manager  # AÑADIDO: guardar referencia
        self.load_dialogs()
        
        # Fuentes
        self.font = pygame.font.Font(None, 32)
        self.narrator = Narrator(self.font)
        self.dialog_box = DialogBox(self.font)
        
        # Cargar fondo
        try:
            bg_original = pygame.image.load("assets/images/Mercado del pueblo.png").convert()
            self.background = pygame.transform.smoothscale(bg_original, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill((200, 180, 150))
        
        # Personajes y objetos - DISTRIBUCIÓN MEJORADA
        self.tobi = Tobi(100, 500)
        
        # Luna en un puesto del mercado
        self.luna = Luna(SCREEN_WIDTH - 300, 450)
        
        # Max escondido en diferentes lugares posibles
        max_positions = [
            (400, 300),   # Entre cajas
            (600, 400),   # Detrás de un puesto
            (300, 200),   # Cerca de frutas
            (800, 350),   # Al lado de una carreta
            (500, 250)    # Entre sombras
        ]
        max_pos = random.choice(max_positions)
        self.max = Max(max_pos[0], max_pos[1])
        
        # Objetos interactivos - DISTRIBUCIÓN NATURAL
        self.objects = [
            InteractiveObject(
                700 + random.randint(-50, 50),
                350 + random.randint(-30, 30),
                80, 60, 
                "muñeco", "Muñeco de Clara"
            )
        ]
        
        # Estados
        self.current_objective = "Hablar con Luna"
        self.max_found = False
        self.level_complete = False
        self.luna_dialog_shown = False

        # Sistema de partículas
        self.particles = []

    # ... EL RESTO DEL CÓDIGO PERMANECE IGUAL ...
    # Solo cambia el constructor para recibir audio_manager
    def load_dialogs(self):
        """Carga los diálogos del nivel 2"""
        try:
            with open('narrative/level2.json', 'r', encoding='utf-8') as f:
                self.dialogs = json.load(f)
        except Exception as e:
            print(f"Error cargando diálogos nivel 2: {e}")
            self.dialogs = {}

    def add_sniff_particles(self, pos):
        """Añade partículas de olor"""
        for _ in range(4):
            self.particles.append([
                [pos[0] + random.randint(-8, 8), pos[1] + random.randint(-8, 8)],
                [random.uniform(-0.5, 0.5), random.uniform(-1.2, -0.2)],
                random.randint(5, 10)
            ])

    def startup(self):
        """Inicia el nivel del mercado"""
        print("Iniciando nivel 2 - Mercado del Pueblo")
        if "market_intro" in self.dialogs:
            for line in self.dialogs["market_intro"]["lines"]:
                self.narrator.say(line)

    def cleanup(self):
        """Limpia el nivel"""
        pygame.time.set_timer(pygame.USEREVENT + 1, 0)
        pygame.time.set_timer(pygame.USEREVENT + 2, 0)
        pygame.time.set_timer(pygame.USEREVENT + 3, 0)

    def handle_event(self, event):
        """Maneja eventos del nivel"""
        # Permitir limpiar narrador con clic
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.narrator.active:
                self.narrator.clear()
                return
            
            mouse_pos = pygame.mouse.get_pos()
            
            # MOVIMIENTO LIBRE POR TODA LA PANTALLA
            self.tobi.move_to(mouse_pos[0], mouse_pos[1])
            
            # VERIFICAR INTERACCIÓN CON LUNA
            luna_distance = self.tobi.pos.distance_to(pygame.Vector2(self.luna.rect.center))
            if luna_distance <= 120 and not self.luna_dialog_shown:
                self.start_luna_dialog()
            
            # VERIFICAR INTERACCIÓN CON MAX (si está visible)
            if self.max_found:
                max_distance = self.tobi.pos.distance_to(pygame.Vector2(self.max.rect.center))
                if max_distance <= 100 and not self.game_state.check_flag("encontro_max"):
                    self.find_max()
            
            # VERIFICAR INTERACCIÓN CON MUÑECO
            for obj in self.objects:
                distance = self.tobi.pos.distance_to(pygame.Vector2(obj.rect.center))
                if (distance <= 100 and not obj.collected and 
                    self.game_state.check_flag("encontro_max")):
                    collected_item = obj.collect()
                    self.handle_doll_collection()
                    self.add_sniff_particles(obj.rect.center)

        # DETECTAR EVENTOS TEMPORIZADOS
        if event.type == pygame.USEREVENT + 1:
            self.max_found = True
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)
            
        elif event.type == pygame.USEREVENT + 2:
            if "reunion" in self.dialogs:
                for line in self.dialogs["reunion"]["lines"]:
                    self.narrator.say(line)
            pygame.time.set_timer(pygame.USEREVENT + 2, 0)
            
        elif event.type == pygame.USEREVENT + 3:
            self.level_complete = True
            pygame.time.set_timer(pygame.USEREVENT + 3, 0)

    def start_luna_dialog(self):
        """Inicia diálogo con Luna"""
        self.luna_dialog_shown = True
        self.game_state.set_flag("conocio_luna")
        self.current_objective = "Encontrar a Max"
        
        if "meet_luna" in self.dialogs:
            for line in self.dialogs["meet_luna"]["lines"]:
                self.narrator.say(line)
        
        # Hacer visible a Max después del diálogo
        pygame.time.set_timer(pygame.USEREVENT + 1, 3000)

    def find_max(self):
        """Encuentra a Max"""
        self.game_state.set_flag("encontro_max")
        self.game_state.add_stat("bondad", 8)
        
        if "find_max" in self.dialogs:
            for line in self.dialogs["find_max"]["lines"]:
                self.narrator.say(line)
        
        # Luna agradece y da el muñeco
        pygame.time.set_timer(pygame.USEREVENT + 2, 2000)

    def handle_doll_collection(self):
        """Maneja la obtención del muñeco"""
        self.game_state.add_to_inventory("muñeco")
        self.game_state.set_flag("obtuvo_muñeco")
        
        if "find_doll_clue" in self.dialogs:
            for line in self.dialogs["find_doll_clue"]["lines"]:
                self.narrator.say(line)
        
        self.current_objective = "Seguir el camino rural"
        
        # Completar nivel
        pygame.time.set_timer(pygame.USEREVENT + 3, 3000)

    def update(self, dt):
        """Actualiza el nivel"""
        self.narrator.update(dt)
        self.dialog_box.update(dt)
        self.tobi.update(dt)
        
        # Actualizar partículas
        for p in self.particles:
            p[0][0] += p[1][0]
            p[0][1] += p[1][1]
            p[2] -= 0.3
        self.particles = [p for p in self.particles if p[2] > 0]

        # Transición al siguiente nivel
        if self.level_complete:
            self.scene_manager.switch_to("country_road")

    def draw(self, surf):
        """Dibuja el nivel"""
        # Fondo
        surf.blit(self.background, (0, 0))
        
        # ❌ NO HAY LÍNEA ROJA
        
        # Objetos
        for obj in self.objects:
            obj.draw(surf)
        
        # Personajes
        self.luna.draw(surf)
        if self.max_found:
            self.max.draw(surf)
        self.tobi.draw(surf)
        
        # Partículas
        for p in self.particles:
            pygame.draw.circle(surf, (255, 255, 255), p[0], int(p[2]))
        
        # UI
        self.narrator.draw(surf)
        self.dialog_box.draw(surf)
        
        # Objetivo actual
        objective_text = self.font.render(self.current_objective, True, PALETTE["text"])
        surf.blit(objective_text, (20, 20))
        
        # Inventario
        inventory_text = f"Objetos: {', '.join(self.game_state.inventory)}"
        inv_surface = self.font.render(inventory_text, True, PALETTE["text"])
        surf.blit(inv_surface, (20, 60))
        
        # Indicadores de interacción
        luna_distance = self.tobi.pos.distance_to(pygame.Vector2(self.luna.rect.center))
        if luna_distance <= 120 and not self.luna_dialog_shown:
            interact_text = self.font.render("Acércate a Luna para hablar", True, PALETTE["highlight"])
            surf.blit(interact_text, (SCREEN_WIDTH//2 - 150, 100))
        
        # Indicador de Max (si está visible)
        if self.max_found and not self.game_state.check_flag("encontro_max"):
            max_distance = self.tobi.pos.distance_to(pygame.Vector2(self.max.rect.center))
            if max_distance <= 100:
                max_text = self.font.render("Acércate a Max para ayudarlo", True, PALETTE["highlight"])
                surf.blit(max_text, (self.max.rect.x, self.max.rect.y - 40))
        
        # Indicadores de objetos cercanos
        for obj in self.objects:
            if not obj.collected:
                distance = self.tobi.pos.distance_to(pygame.Vector2(obj.rect.center))
                if distance <= 100:
                    if not self.game_state.check_flag("encontro_max"):
                        obj_text = "Necesito ayudar a Luna primero..."
                    else:
                        obj_text = f"Acércate para agarrar {obj.name}"
                    
                    hint_surface = self.font.render(obj_text, True, PALETTE["highlight"])
                    surf.blit(hint_surface, (obj.rect.x, obj.rect.y - 40))