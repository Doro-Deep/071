import pygame
import config
import math

class ResourcePoint:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.size = 30
        self.resources = config.RESOURCE_MAX
        self.max_resources = config.RESOURCE_MAX
        self.controller = None
        self.capture_progress = 0
        self.capture_threshold = 120
        self.regen_timer = 0
        self.regen_interval = 60
        self.regen_amount = 2
    
    def get_distance(self, target_x, target_y):
        return math.sqrt((target_x - self.x) ** 2 + (target_y - self.y) ** 2)
    
    def update_capture(self, player_units, enemy_units):
        player_nearby = False
        enemy_nearby = False
        
        for unit in player_units:
            if self.get_distance(unit.x, unit.y) <= self.size + 20:
                player_nearby = True
                break
        
        for unit in enemy_units:
            if self.get_distance(unit.x, unit.y) <= self.size + 20:
                enemy_nearby = True
                break
        
        if player_nearby and not enemy_nearby:
            if self.controller != 'player':
                self.capture_progress += 1
                if self.capture_progress >= self.capture_threshold:
                    old_controller = self.controller
                    self.controller = 'player'
                    self.capture_progress = 0
                    print(f"[资源点] ({int(self.x)}, {int(self.y)}) 被玩家占领!")
        elif enemy_nearby and not player_nearby:
            if self.controller != 'enemy':
                self.capture_progress += 1
                if self.capture_progress >= self.capture_threshold:
                    old_controller = self.controller
                    self.controller = 'enemy'
                    self.capture_progress = 0
                    print(f"[资源点] ({int(self.x)}, {int(self.y)}) 被敌方占领!")
        else:
            if self.capture_progress > 0:
                self.capture_progress -= 1
    
    def regen_resources(self):
        self.regen_timer += 1
        if self.regen_timer >= self.regen_interval:
            self.regen_timer = 0
            if self.resources < self.max_resources:
                self.resources += self.regen_amount
                if self.resources > self.max_resources:
                    self.resources = self.max_resources
    
    def draw(self, screen):
        border_color = config.WHITE
        if self.controller == 'player':
            border_color = config.PLAYER_COLOR
        elif self.controller == 'enemy':
            border_color = config.ENEMY_COLOR
        
        pygame.draw.circle(screen, border_color, (int(self.x), int(self.y)), self.size + 5)
        
        resource_color = config.RESOURCE_COLOR
        pygame.draw.circle(screen, resource_color, (int(self.x), int(self.y)), self.size)
        
        pygame.draw.circle(screen, config.BROWN, (int(self.x), int(self.y) - 10), 8)
        pygame.draw.polygon(screen, config.GREEN, [
            (int(self.x), int(self.y) - 25),
            (int(self.x) - 10, int(self.y) - 12),
            (int(self.x) + 10, int(self.y) - 12)
        ])
        
        if self.capture_progress > 0:
            progress_width = self.size * 2
            progress_height = 6
            progress_x = self.x - progress_width // 2
            progress_y = self.y + self.size + 10
            
            pygame.draw.rect(screen, config.GRAY, (progress_x, progress_y, progress_width, progress_height))
            progress_ratio = self.capture_progress / self.capture_threshold
            capture_color = config.PLAYER_COLOR if self.controller != 'player' else config.ENEMY_COLOR
            pygame.draw.rect(screen, capture_color, (progress_x, progress_y, progress_width * progress_ratio, progress_height))
        
        font = config.get_chinese_font(20)
        text = f'{int(self.resources)}'
        text_surface = font.render(text, True, config.BLACK)
        text_rect = text_surface.get_rect(center=(self.x, self.y + self.size // 2 + 5))
        screen.blit(text_surface, text_rect)
        
        controller_text = ""
        if self.controller == 'player':
            controller_text = "我方"
        elif self.controller == 'enemy':
            controller_text = "敌方"
        
        if controller_text:
            controller_font = config.get_chinese_font(16)
            controller_surface = controller_font.render(controller_text, True, config.BLACK)
            controller_rect = controller_surface.get_rect(center=(self.x, self.y - self.size - 10))
            screen.blit(controller_surface, controller_rect)


class ResourceManager:
    def __init__(self):
        self.resource_points = []
        self.tick_counter = 0
        self.resource_tick_rate = 120
        self.harvest_amount = 10
    
    def add_resource_point(self, x, y):
        self.resource_points.append(ResourcePoint(x, y))
    
    def update(self, player_units, enemy_units, player_nest, enemy_nest):
        self.tick_counter += 1
        
        for rp in self.resource_points:
            rp.update_capture(player_units, enemy_units)
            rp.regen_resources()
        
        if self.tick_counter >= self.resource_tick_rate:
            self.tick_counter = 0
            
            for rp in self.resource_points:
                if rp.controller == 'player' and rp.resources > 0 and player_nest:
                    harvest = min(self.harvest_amount, rp.resources)
                    player_nest.add_resources(harvest)
                    rp.resources -= harvest
                    print(f"[资源] 玩家从资源点({int(rp.x)}, {int(rp.y)}) 获得 {harvest} 资源")
                    print(f"       资源点剩余: {int(rp.resources)}, 巢穴资源: {int(player_nest.resources)}")
                
                elif rp.controller == 'enemy' and rp.resources > 0 and enemy_nest:
                    harvest = min(self.harvest_amount, rp.resources)
                    enemy_nest.add_resources(harvest)
                    rp.resources -= harvest
    
    def draw(self, screen):
        for rp in self.resource_points:
            rp.draw(screen)
