import pygame
import math
import config

class Unit:
    def __init__(self, x, y, team, unit_type='ant'):
        self.x = x
        self.y = y
        self.team = team
        self.unit_type = unit_type
        self.target = None
        self.attack_cooldown = 0
        self.state = 'idle'
        
        self.set_attributes()
    
    def set_attributes(self):
        if self.unit_type == 'ant':
            self.health = config.ANT_HEALTH
            self.max_health = config.ANT_HEALTH
            self.damage = config.ANT_DAMAGE
            self.speed = config.ANT_SPEED
            self.cost = config.ANT_COST
            self.size = 12
            self.color = config.YELLOW if self.team == 'player' else (255, 140, 0)
        elif self.unit_type == 'bee':
            self.health = config.BEE_HEALTH
            self.max_health = config.BEE_HEALTH
            self.damage = config.BEE_DAMAGE
            self.speed = config.BEE_SPEED
            self.cost = config.BEE_COST
            self.size = 10
            self.color = (255, 200, 0) if self.team == 'player' else (255, 160, 0)
        elif self.unit_type == 'ladybug':
            self.health = config.LADYBUG_HEALTH
            self.max_health = config.LADYBUG_HEALTH
            self.damage = config.LADYBUG_DAMAGE
            self.speed = config.LADYBUG_SPEED
            self.cost = config.LADYBUG_COST
            self.size = 16
            self.color = (255, 50, 50) if self.team == 'player' else (255, 80, 80)
    
    def get_distance(self, target_x, target_y):
        return math.sqrt((target_x - self.x) ** 2 + (target_y - self.y) ** 2)
    
    def move_towards(self, target_x, target_y):
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance > 0:
            dx /= distance
            dy /= distance
            self.x += dx * self.speed
            self.y += dy * self.speed
    
    def find_target(self, units, nests):
        closest_enemy = None
        closest_distance = float('inf')
        
        enemy_units_found = []
        for unit in units:
            if unit.team != self.team and unit.health > 0:
                dist = self.get_distance(unit.x, unit.y)
                enemy_units_found.append((unit, dist))
                if dist < closest_distance:
                    closest_distance = dist
                    closest_enemy = unit
        
        for nest in nests:
            if nest.team != self.team and nest.health > 0:
                dist = self.get_distance(nest.x, nest.y)
                if dist < closest_distance:
                    closest_distance = dist
                    closest_enemy = nest
        
        return closest_enemy
    
    def attack(self, target):
        if self.attack_cooldown <= 0:
            target_type = type(target).__name__
            if hasattr(target, 'take_damage'):
                old_health = target.health if hasattr(target, 'health') else 0
                target.take_damage(self.damage)
                new_health = target.health if hasattr(target, 'health') else 0
                
                target_info = ""
                if target_type == 'Unit':
                    target_info = f"{target.unit_type} (队伍:{target.team})"
                elif target_type == 'Nest':
                    target_info = f"Nest (队伍:{target.team})"
                
                print(f"[战斗] {self.unit_type}({self.team}) 攻击了 {target_info}")
                print(f"       伤害: {self.damage}, 目标生命值: {old_health} -> {new_health}")
            
            self.attack_cooldown = config.ATTACK_COOLDOWN
    
    def take_damage(self, damage):
        old_health = self.health
        self.health -= damage
        if self.health < 0:
            self.health = 0
        
        print(f"[受伤] {self.unit_type}({self.team}) 受到 {damage} 点伤害!")
        print(f"       生命值: {old_health} -> {self.health}")
        
        if self.health <= 0:
            print(f"[死亡] {self.unit_type}({self.team}) 被消灭了!")
    
    def update(self, units, nests, resources):
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        if self.target is None or (hasattr(self.target, 'health') and self.target.health <= 0):
            self.target = self.find_target(units, nests)
            if self.target:
                target_type = type(self.target).__name__
                target_info = ""
                if target_type == 'Unit':
                    target_info = f"{self.target.unit_type}({self.target.team}"
                elif target_type == 'Nest':
                    target_info = f"Nest({self.target.team})"
        
        if self.target:
            if hasattr(self.target, 'x') and hasattr(self.target, 'y'):
                dist = self.get_distance(self.target.x, self.target.y)
                
                if dist <= config.ATTACK_RANGE:
                    self.attack(self.target)
                    self.state = 'attacking'
                else:
                    self.move_towards(self.target.x, self.target.y)
                    self.state = 'moving'
        else:
            self.state = 'idle'
    
    def draw(self, screen):
        border_color = config.PLAYER_COLOR if self.team == 'player' else config.ENEMY_COLOR
        pygame.draw.circle(screen, border_color, (int(self.x), int(self.y)), self.size + 3)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)
        
        if self.unit_type == 'ant':
            pygame.draw.circle(screen, config.BLACK, (int(self.x), int(self.y)), 4)
        elif self.unit_type == 'bee':
            pygame.draw.line(screen, config.BLACK, (int(self.x) - 5, int(self.y)), (int(self.x) + 5, int(self.y)), 2)
            pygame.draw.line(screen, config.BLACK, (int(self.x) - 5, int(self.y) - 3), (int(self.x) + 5, int(self.y) - 3), 2)
            pygame.draw.line(screen, config.BLACK, (int(self.x) - 5, int(self.y) + 3), (int(self.x) + 5, int(self.y) + 3), 2)
        elif self.unit_type == 'ladybug':
            pygame.draw.circle(screen, config.BLACK, (int(self.x) - 4, int(self.y) - 4), 3)
            pygame.draw.circle(screen, config.BLACK, (int(self.x) + 4, int(self.y) - 4), 3)
            pygame.draw.circle(screen, config.BLACK, (int(self.x) - 4, int(self.y) + 4), 3)
            pygame.draw.circle(screen, config.BLACK, (int(self.x) + 4, int(self.y) + 4), 3)
        
        health_bar_width = self.size * 2
        health_bar_height = 4
        health_bar_x = self.x - health_bar_width / 2
        health_bar_y = self.y - self.size - 10
        
        pygame.draw.rect(screen, config.GRAY, (health_bar_x, health_bar_y, health_bar_width, health_bar_height))
        health_ratio = self.health / self.max_health
        pygame.draw.rect(screen, (0, 255, 0) if health_ratio > 0.5 else (255, 255, 0) if health_ratio > 0.25 else (255, 0, 0), 
                        (health_bar_x, health_bar_y, health_bar_width * health_ratio, health_bar_height))


class Nest:
    def __init__(self, x, y, team):
        self.x = x
        self.y = y
        self.team = team
        self.health = config.NEST_HEALTH
        self.max_health = config.NEST_HEALTH
        self.size = config.NEST_SIZE
        self.spawn_cooldown = 0
        self.resources = config.INITIAL_RESOURCES
    
    def take_damage(self, damage):
        self.health -= damage
        if self.health < 0:
            self.health = 0
    
    def can_spawn(self, unit_type):
        if unit_type == 'ant':
            return self.resources >= config.ANT_COST
        elif unit_type == 'bee':
            return self.resources >= config.BEE_COST
        elif unit_type == 'ladybug':
            return self.resources >= config.LADYBUG_COST
        return False
    
    def is_ready_to_spawn(self, unit_type):
        return self.can_spawn(unit_type) and self.spawn_cooldown <= 0
    
    def spawn_unit(self, unit_type):
        print(f"[Nest.spawn_unit] Checking: can_spawn={self.can_spawn(unit_type)}, cooldown={self.spawn_cooldown}")
        
        if self.is_ready_to_spawn(unit_type):
            if unit_type == 'ant':
                self.resources -= config.ANT_COST
            elif unit_type == 'bee':
                self.resources -= config.BEE_COST
            elif unit_type == 'ladybug':
                self.resources -= config.LADYBUG_COST
            
            self.spawn_cooldown = config.SPAWN_INTERVAL
            
            offset_x = self.size // 2 + 20 if self.team == 'player' else -(self.size // 2 + 20)
            spawn_x = self.x + offset_x
            spawn_y = self.y
            
            print(f"[Nest.spawn_unit] Spawning {unit_type} at ({spawn_x}, {spawn_y})")
            
            return Unit(spawn_x, spawn_y, self.team, unit_type)
        else:
            print(f"[Nest.spawn_unit] Failed to spawn: can_spawn={self.can_spawn(unit_type)}, cooldown={self.spawn_cooldown}")
        return None
    
    def update(self):
        if self.spawn_cooldown > 0:
            self.spawn_cooldown -= 1
    
    def add_resources(self, amount):
        self.resources += amount
        if self.resources > config.RESOURCE_MAX:
            self.resources = config.RESOURCE_MAX
    
    def draw(self, screen):
        color = config.NEST_PLAYER_COLOR if self.team == 'player' else config.NEST_ENEMY_COLOR
        
        pygame.draw.rect(screen, color, 
                        (self.x - self.size // 2, self.y - self.size // 2, self.size, self.size), 0)
        pygame.draw.rect(screen, config.BLACK, 
                        (self.x - self.size // 2, self.y - self.size // 2, self.size, self.size), 3)
        
        font = pygame.font.Font(None, 36)
        text = 'P' if self.team == 'player' else 'E'
        text_surface = font.render(text, True, config.WHITE)
        text_rect = text_surface.get_rect(center=(self.x, self.y))
        screen.blit(text_surface, text_rect)
        
        health_bar_width = self.size
        health_bar_height = 8
        health_bar_x = self.x - health_bar_width // 2
        health_bar_y = self.y - self.size // 2 - 20
        
        pygame.draw.rect(screen, config.GRAY, (health_bar_x, health_bar_y, health_bar_width, health_bar_height))
        health_ratio = self.health / self.max_health
        pygame.draw.rect(screen, (0, 255, 0) if health_ratio > 0.5 else (255, 255, 0) if health_ratio > 0.25 else (255, 0, 0), 
                        (health_bar_x, health_bar_y, health_bar_width * health_ratio, health_bar_height))
