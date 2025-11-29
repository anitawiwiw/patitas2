class GameState:
    """Estado global del juego: estadísticas y progreso que afectan la historia"""
    
    def __init__(self):
        # Estadísticas principales que afectan el desarrollo de la historia
        self.stats = {
            "bondad": 0,           # Ayudar a otros personajes
            "determinacion": 0,    # Persistir en la búsqueda
            "curiosidad": 0,       # Explorar el entorno
            "confianza": 0         # Ganar la confianza de otros
        }
        
        # Banderas de progreso y eventos
        self.flags = {
            # Nivel 1 - Parque
            "encontro_hueso": False,
            "bruno_amigable": False,
            "encontro_pañuelo": False,
            
            # Nivel 2 - Mercado
            "conocio_luna": False,
            "encontro_max": False,
            "obtuvo_muñeco": False,
            
            # Nivel 3 - Camino rural
            "tormenta_iniciada": False,
            "tomo_decision_final": False,
            
            # Finales
            "final_clara": False,
            "final_ernesto": False,
            
            # Objetos recolectados
            "tiene_pañuelo": False,
            "tiene_muñeco": False,
            "tiene_hueso": False
        }
        
        # Inventario del jugador
        self.inventory = []
        
        # Progreso de la historia
        self.current_level = "park"  # "park", "market", "country_road"
        self.story_progress = 0  # 0-100%

    def add_stat(self, key, value=1):
        """Añade valor a una estadística"""
        if key in self.stats:
            self.stats[key] += value
            # Asegurar que no sea negativo
            if self.stats[key] < 0:
                self.stats[key] = 0

    def set_flag(self, key, value=True):
        """Establece una bandera de progreso"""
        self.flags[key] = value

    def check_flag(self, key):
        """Verifica el estado de una bandera"""
        return self.flags.get(key, False)

    def get_stat(self, key):
        """Obtiene el valor de una estadística"""
        return self.stats.get(key, 0)

    def add_to_inventory(self, item):
        """Añade un objeto al inventario"""
        if item not in self.inventory:
            self.inventory.append(item)
            self.set_flag(f"tiene_{item}", True)

    def remove_from_inventory(self, item):
        """Remueve un objeto del inventario"""
        if item in self.inventory:
            self.inventory.remove(item)
            self.set_flag(f"tiene_{item}", False)

    def has_item(self, item):
        """Verifica si el jugador tiene un objeto"""
        return item in self.inventory

    def advance_story(self, amount=10):
        """Avanza el progreso de la historia"""
        self.story_progress += amount
        if self.story_progress > 100:
            self.story_progress = 100

    def change_level(self, level_name):
        """Cambia el nivel actual"""
        valid_levels = ["park", "market", "country_road"]
        if level_name in valid_levels:
            self.current_level = level_name

    def get_final_decision_threshold(self):
        """Calcula el umbral para la decisión final basado en estadísticas"""
        # La determinación ayuda a encontrar a Clara
        # La bondad puede llevar a finales alternativos positivos
        determinacion = self.get_stat("determinacion")
        bondad = self.get_stat("bondad")
        
        # Umbral base + bonificaciones por estadísticas
        base_threshold = 50
        bonus_determinacion = determinacion * 2
        bonus_bondad = bondad * 1.5
        
        return base_threshold + bonus_determinacion + bonus_bondad

    def should_find_clara(self):
        """Determina si Tobi encuentra a Clara basado en sus estadísticas"""
        # Se necesita alta determinación para seguir a pesar de la tormenta
        determinacion = self.get_stat("determinacion")
        return determinacion >= 30  # Umbral para el final feliz

    def get_relationship_status(self):
        """Obtiene el estado de las relaciones con otros personajes"""
        relationships = {
            "bruno": "neutral",
            "luna": "neutral",
            "clara": "missing",
            "ernesto": "unknown"
        }
        
        if self.check_flag("bruno_amigable"):
            relationships["bruno"] = "friendly"
        
        if self.check_flag("obtuvo_muñeco"):
            relationships["luna"] = "friendly"
            
        return relationships

    def reset(self):
        """Reinicia todo el estado del juego (para nueva partida)"""
        self.__init__()