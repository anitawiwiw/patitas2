import pygame
import json
import random
from settings import SCREEN_WIDTH, SCREEN_HEIGHT, PALETTE
from game.actor import Tobi, Bruno, InteractiveObject
from engine.narrator import Narrator

class ParkScene:
    def __init__(self, scene_manager, game_state, audio_manager):  # AÑADIDO audio_manager
        self.scene_manager = scene_manager
        self.game_state = game_state
        self.audio_manager = audio_manager  # AÑADIDO: guardar referencia
        self.load_dialogs()

        # Fuentes
        self.font = pygame.font.Font(None, 32)
        self.narrator = Narrator(self.font)

        # Fondo
        try:
            bg = pygame.image.load("assets/images/Parque abandonado.png").convert()
            self.background = pygame.transform.smoothscale(bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill((150, 180, 150))

        # Altura del pasto donde pisan los personajes
        self.ground_level = SCREEN_HEIGHT - 230

        # Personajes
        self.tobi = Tobi(SCREEN_WIDTH // 4, self.ground_level - 40)
        self.bruno = Bruno(SCREEN_WIDTH - 250, self.ground_level - 50)

        # OBJETOS (redistribuidos naturalmente en el pasto, NO en línea recta)
        self.objects = [
            InteractiveObject(
                350 + random.randint(-25, 25),
                self.ground_level - 35 + random.randint(-10, 20),
                80, 60,
                "hueso", "Hueso de Bruno"
            ),
            InteractiveObject(
                680 + random.randint(-30, 30),
                self.ground_level - 40 + random.randint(-15, 15),
                70, 55,
                "pañuelo", "Pañuelo de Clara"
            )
        ]

        # Estados
        self.current_objective = "Encontrar el hueso de Bruno"
        self.level_complete = False
        self.bruno_dialog_shown = False
        self.bruno_friendly = False
        self.tobi_thoughts_shown = False

        # Partículas de olor
        self.particles = []

    # ... EL RESTO DEL CÓDIGO PERMANECE IGUAL ...
    # Solo cambia el constructor para recibir audio_manager

    def load_dialogs(self):
        try:
            with open('narrative/level1.json', 'r', encoding='utf-8') as f:
                self.dialogs = json.load(f)
        except Exception as e:
            print(f"Error cargando diálogos nivel 1: {e}")
            self.dialogs = {}

    def add_sniff_particles(self, pos):
        for _ in range(4):
            self.particles.append([
                [pos[0] + random.randint(-8, 8), pos[1] + random.randint(-8, 8)],
                [random.uniform(-0.5, 0.5), random.uniform(-1.2, -0.2)],
                random.randint(5, 10)
            ])

    def startup(self):
        print("Iniciando nivel 1 - Parque Abandonado")
        if "park_intro" in self.dialogs:
            for line in self.dialogs["park_intro"]["lines"]:
                self.narrator.say(line)

    def cleanup(self):
        # Limpiar cualquier timer pendiente
        pygame.time.set_timer(pygame.USEREVENT + 1, 0)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            # Si el narrador está hablando, clic = avanzar
            if self.narrator.active:
                self.narrator.clear()
                return

            mouse_pos = pygame.mouse.get_pos()

            # Movimiento libre del jugador
            if mouse_pos[1] > self.ground_level - 100:
                target_y = min(max(mouse_pos[1], self.ground_level - 80), SCREEN_HEIGHT - 50)
                self.tobi.move_to(mouse_pos[0], target_y)

            # Pensamientos de Tobi
            if not self.tobi_thoughts_shown:
                self.show_tobi_thoughts()

            # INTERACCIÓN CON OBJETOS
            for obj in self.objects:
                distance = self.tobi.pos.distance_to(pygame.Vector2(obj.rect.center))
                if distance <= 100 and not obj.collected:
                    if obj.obj_type == "pañuelo" and not self.bruno_friendly:
                        self.narrator.say("Bruno no me deja pasar hasta que le devuelva su hueso...")
                    else:
                        collected_item = obj.collect()
                        self.handle_object_collection(collected_item)
                        self.add_sniff_particles(obj.rect.center)

            # INTERACCIÓN CON BRUNO
            bruno_distance = self.tobi.pos.distance_to(pygame.Vector2(self.bruno.rect.center))

            if bruno_distance <= 120:
                if not self.bruno_dialog_shown:
                    self.show_bruno_first_dialog()

                elif self.game_state.has_item("hueso") and not self.bruno_friendly:
                    self.give_bone_to_bruno()

        # DETECTAR EVENTO DE CAMBIO DE NIVEL - ¡ESTO ES LO QUE FALTABA!
        if event.type == pygame.USEREVENT + 1:
            print("¡Evento detectado! Cambiando al nivel 2...")
            self.level_complete = True
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)  # Limpiar el timer

    def show_tobi_thoughts(self):
        self.tobi_thoughts_shown = True
        if "tobi_thoughts" in self.dialogs:
            for line in self.dialogs["tobi_thoughts"]["lines"]:
                self.narrator.say(line)

    def show_bruno_first_dialog(self):
        self.bruno_dialog_shown = True
        if "meet_bruno" in self.dialogs:
            for line in self.dialogs["meet_bruno"]["lines"]:
                self.narrator.say(line)

    def handle_object_collection(self, item_type):
        if item_type == "hueso":
            self.game_state.add_to_inventory("hueso")
            self.game_state.add_stat("bondad", 5)
            self.game_state.set_flag("encontro_hueso")

            if "find_bone" in self.dialogs:
                for line in self.dialogs["find_bone"]["lines"]:
                    self.narrator.say(line)

            self.current_objective = "Llevarle el hueso a Bruno"

        elif item_type == "pañuelo":
            if self.bruno_friendly:
                self.game_state.add_to_inventory("pañuelo")
                self.game_state.set_flag("encontro_pañuelo")

                if "find_handkerchief" in self.dialogs:
                    for line in self.dialogs["find_handkerchief"]["lines"]:
                        self.narrator.say(line)

                self.current_objective = "Buscar a Clara en el mercado"

                print("Programando cambio de nivel en 3 segundos...")
                pygame.time.set_timer(pygame.USEREVENT + 1, 3000)  # 3 segundos

    def give_bone_to_bruno(self):
        self.game_state.remove_from_inventory("hueso")
        self.bruno.give_bone()
        self.game_state.set_flag("bruno_amigable")
        self.bruno_friendly = True

        if "give_bone" in self.dialogs:
            for line in self.dialogs["give_bone"]["lines"]:
                self.narrator.say(line)

        if "stats_effects" in self.dialogs and "help_bruno" in self.dialogs["stats_effects"]:
            self.narrator.say(self.dialogs["stats_effects"]["help_bruno"])

        self.game_state.add_stat("confianza", 10)
        self.current_objective = "Buscar el pañuelo de Clara"

    def update(self, dt):
        self.narrator.update(dt)
        self.tobi.update(dt)

        # Actualizar partículas
        for p in self.particles:
            p[0][0] += p[1][0]
            p[0][1] += p[1][1]
            p[2] -= 0.3

        self.particles = [p for p in self.particles if p[2] > 0]

        # Cambiar de escena - ¡ESTO ES CLAVE!
        if self.level_complete:
            print("Cambiando al Mercado...")
            self.scene_manager.switch_to("market")

    def draw(self, surf):
        surf.blit(self.background, (0, 0))

        # Objetos
        for obj in self.objects:
            obj.draw(surf)

        # Personajes
        self.bruno.draw(surf)
        self.tobi.draw(surf)

        # Partículas
        for p in self.particles:
            pygame.draw.circle(surf, (255, 255, 255), p[0], int(p[2]))

        # UI: narrador
        self.narrator.draw(surf)

        # Objetivo
        objective_text = self.font.render(self.current_objective, True, PALETTE["text"])
        surf.blit(objective_text, (20, 20))

        # Inventario
        inv_text = f"Objetos: {', '.join(self.game_state.inventory)}"
        inv_surface = self.font.render(inv_text, True, PALETTE["text"])
        surf.blit(inv_surface, (20, 60))

        # Indicadores
        bruno_distance = self.tobi.pos.distance_to(pygame.Vector2(self.bruno.rect.center))

        if bruno_distance <= 120:
            if not self.bruno_dialog_shown:
                hint = "Acércate a Bruno para hablar"
            elif self.game_state.has_item("hueso") and not self.bruno_friendly:
                hint = "Acércate a Bruno para darle el hueso"
            elif self.bruno_friendly:
                hint = "Bruno ya es tu amigo"
            else:
                hint = "Necesitas encontrar el hueso primero"

            interact_text = self.font.render(hint, True, PALETTE["highlight"])
            surf.blit(interact_text, (SCREEN_WIDTH//2 - 150, 100))

        # Indicadores de objetos
        for obj in self.objects:
            if not obj.collected:
                distance = self.tobi.pos.distance_to(pygame.Vector2(obj.rect.center))
                if distance <= 100:
                    txt = (
                        "Bruno no me deja pasar..."
                        if obj.obj_type == "pañuelo" and not self.bruno_friendly
                        else f"Acércate para agarrar {obj.name}"
                    )
                    hint_surface = self.font.render(txt, True, PALETTE["highlight"])
                    surf.blit(hint_surface, (obj.rect.x, obj.rect.y - 40))