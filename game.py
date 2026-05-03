import pygame
import config
from units import Unit, Nest
from resources import ResourceManager
from ai import SimpleAI

class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, action=None):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.action = action
        self.current_color = color
    
    def draw(self, screen, mouse_pos):
        if self.is_hovered(mouse_pos):
            self.current_color = self.hover_color
        else:
            self.current_color = self.color
        
        pygame.draw.rect(screen, self.current_color, (self.x, self.y, self.width, self.height), 0)
        pygame.draw.rect(screen, config.BLACK, (self.x, self.y, self.width, self.height), 2)
        
        font = config.get_chinese_font(22)
        text_surface = font.render(self.text, True, config.BLACK)
        text_rect = text_surface.get_rect(center=(self.x + self.width // 2, self.y + self.height // 2))
        screen.blit(text_surface, text_rect)
    
    def is_hovered(self, mouse_pos):
        return (self.x <= mouse_pos[0] <= self.x + self.width and 
                self.y <= mouse_pos[1] <= self.y + self.height)
    
    def click(self, mouse_pos):
        if self.is_hovered(mouse_pos) and self.action:
            print(f"[DEBUG] Button clicked: {self.text}")
            return self.action()
        return None


class Game:
    def __init__(self, screen):
        self.screen = screen
        self.game_state = 'playing'
        self.winner = None
        
        self.player_nest = Nest(100, config.SCREEN_HEIGHT // 2, 'player')
        self.enemy_nest = Nest(config.SCREEN_WIDTH - 100, config.SCREEN_HEIGHT // 2, 'enemy')
        self.nests = [self.player_nest, self.enemy_nest]
        
        self.player_units = []
        self.enemy_units = []
        self.all_units = []
        
        self.resource_manager = ResourceManager()
        self._setup_resource_points()
        
        self.ai = SimpleAI('enemy')
        
        self.buttons = []
        self._setup_buttons()
        
        self.clock = pygame.time.Clock()
        self.font_large = config.get_chinese_font(48)
        self.font_medium = config.get_chinese_font(32)
        self.font_small = config.get_chinese_font(22)
        
        self.game_time = 0
    
    def _setup_resource_points(self):
        self.resource_manager.add_resource_point(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2)
        self.resource_manager.add_resource_point(config.SCREEN_WIDTH // 3, config.SCREEN_HEIGHT // 4)
        self.resource_manager.add_resource_point(config.SCREEN_WIDTH // 3, config.SCREEN_HEIGHT * 3 // 4)
        self.resource_manager.add_resource_point(config.SCREEN_WIDTH * 2 // 3, config.SCREEN_HEIGHT // 4)
        self.resource_manager.add_resource_point(config.SCREEN_WIDTH * 2 // 3, config.SCREEN_HEIGHT * 3 // 4)
    
    def _setup_buttons(self):
        button_width = 120
        button_height = 40
        button_y = config.SCREEN_HEIGHT - 60
        button_spacing = 140
        
        ant_button = Button(
            20, button_y, button_width, button_height,
            f'蚂蚁 ({config.ANT_COST})',
            config.YELLOW, (255, 255, 150),
            lambda: self.spawn_unit('player', 'ant')
        )
        
        bee_button = Button(
            20 + button_spacing, button_y, button_width, button_height,
            f'蜜蜂 ({config.BEE_COST})',
            (255, 200, 0), (255, 230, 150),
            lambda: self.spawn_unit('player', 'bee')
        )
        
        ladybug_button = Button(
            20 + button_spacing * 2, button_y, button_width, button_height,
            f'瓢虫 ({config.LADYBUG_COST})',
            (255, 50, 50), (255, 150, 150),
            lambda: self.spawn_unit('player', 'ladybug')
        )
        
        self.buttons = [ant_button, bee_button, ladybug_button]
    
    def spawn_unit(self, team, unit_type):
        nest = self.player_nest if team == 'player' else self.enemy_nest
        
        cost = {
            'ant': config.ANT_COST,
            'bee': config.BEE_COST,
            'ladybug': config.LADYBUG_COST
        }.get(unit_type, 0)
        
        unit_name = {
            'ant': '蚂蚁',
            'bee': '蜜蜂',
            'ladybug': '瓢虫'
        }.get(unit_type, unit_type)
        
        print(f"\n[生成请求] 尝试生成 {unit_name} 为 {team}")
        print(f"  - 当前资源: {nest.resources}, 需要: {cost}")
        print(f"  - 冷却时间: {nest.spawn_cooldown} 帧 (约 {nest.spawn_cooldown // 60} 秒)")
        
        if nest.resources < cost:
            print(f"  [失败] 资源不足! 需要 {cost}, 当前只有 {nest.resources}")
            return False
        
        if nest.spawn_cooldown > 0:
            print(f"  [失败] 冷却中! 请等待 {nest.spawn_cooldown // 60} 秒")
            return False
        
        print(f"  [检查通过] 资源和冷却都满足条件")
        unit = nest.spawn_unit(unit_type)
        
        if unit:
            if team == 'player':
                self.player_units.append(unit)
            else:
                self.enemy_units.append(unit)
            self.all_units.append(unit)
            print(f"  [成功] {unit_name} 已生成在位置 ({int(unit.x)}, {int(unit.y)})")
            print(f"  [当前统计] 我方单位: {len(self.player_units)}, 敌方单位: {len(self.enemy_units)}")
            return True
        else:
            print(f"  [意外失败] Nest.spawn_unit 返回 None")
            return False
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if self.game_state == 'playing':
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_pos = pygame.mouse.get_pos()
                        print(f"\n[鼠标点击] 位置: ({mouse_pos[0]}, {mouse_pos[1]})")
                        
                        button_clicked = False
                        for i, button in enumerate(self.buttons):
                            button_name = ["蚂蚁按钮", "蜜蜂按钮", "瓢虫按钮"][i]
                            is_hovered = button.is_hovered(mouse_pos)
                            print(f"  [检查按钮 {i+1}] {button_name}: 区域 x={button.x}-{button.x+button.width}, y={button.y}-{button.y+button.height}, 命中={is_hovered}")
                            
                            if is_hovered:
                                print(f"  [点击按钮] {button_name}")
                                button.click(mouse_pos)
                                button_clicked = True
                        
                        if not button_clicked:
                            print(f"  [未命中] 点击位置不在任何按钮区域内")
            else:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        print("[键盘事件] R键按下，重置游戏")
                        self.reset()
        
        return True
    
    def update(self):
        if self.game_state != 'playing':
            return
        
        self.game_time += 1
        
        self.player_nest.update()
        self.enemy_nest.update()
        
        player_units_alive = [u for u in self.player_units if u.health > 0]
        enemy_units_alive = [u for u in self.enemy_units if u.health > 0]
        
        for unit in player_units_alive:
            unit.update(self.all_units, self.nests, self.resource_manager.resource_points)
        
        for unit in enemy_units_alive:
            unit.update(self.all_units, self.nests, self.resource_manager.resource_points)
        
        self.resource_manager.update(
            player_units_alive, enemy_units_alive,
            self.player_nest, self.enemy_nest
        )
        
        ai_decision = self.ai.update(
            player_units_alive, self.player_nest,
            enemy_units_alive, self.enemy_nest,
            self.resource_manager.resource_points
        )
        
        if ai_decision:
            self.spawn_unit('enemy', ai_decision)
        
        self.player_units = [u for u in self.player_units if u.health > 0]
        self.enemy_units = [u for u in self.enemy_units if u.health > 0]
        self.all_units = self.player_units + self.enemy_units
        
        self._check_win_conditions()
    
    def _check_win_conditions(self):
        if self.player_nest.health <= 0:
            self.game_state = 'game_over'
            self.winner = 'enemy'
        elif self.enemy_nest.health <= 0:
            self.game_state = 'game_over'
            self.winner = 'player'
    
    def draw(self):
        self.screen.fill(config.GREEN)
        
        self._draw_grass_texture()
        
        self.resource_manager.draw(self.screen)
        
        for nest in self.nests:
            nest.draw(self.screen)
        
        for unit in self.all_units:
            unit.draw(self.screen)
        
        mouse_pos = pygame.mouse.get_pos()
        for button in self.buttons:
            button.draw(self.screen, mouse_pos)
        
        self._draw_ui()
        
        if self.game_state == 'game_over':
            self._draw_game_over()
    
    def _draw_grass_texture(self):
        for i in range(0, config.SCREEN_WIDTH, 20):
            for j in range(0, config.SCREEN_HEIGHT - 80, 20):
                if (i + j) % 40 == 0:
                    pygame.draw.rect(self.screen, config.DARK_GREEN, (i, j, 10, 10), 0)
    
    def _draw_ui(self):
        panel_height = 80
        pygame.draw.rect(self.screen, config.BROWN, 
                        (0, config.SCREEN_HEIGHT - panel_height, config.SCREEN_WIDTH, panel_height), 0)
        pygame.draw.rect(self.screen, config.BLACK, 
                        (0, config.SCREEN_HEIGHT - panel_height, config.SCREEN_WIDTH, panel_height), 2)
        
        resources_text = self.font_medium.render(f'资源: {int(self.player_nest.resources)}', True, config.WHITE)
        self.screen.blit(resources_text, (config.SCREEN_WIDTH - 200, config.SCREEN_HEIGHT - 70))
        
        player_count = len(self.player_units)
        enemy_count = len(self.enemy_units)
        count_text = self.font_small.render(f'我方: {player_count}  敌方: {enemy_count}', True, config.WHITE)
        self.screen.blit(count_text, (config.SCREEN_WIDTH // 2 - 80, config.SCREEN_HEIGHT - 50))
        
        time_seconds = self.game_time // config.FPS
        time_text = self.font_small.render(f'时间: {time_seconds}s', True, config.WHITE)
        self.screen.blit(time_text, (config.SCREEN_WIDTH - 200, config.SCREEN_HEIGHT - 35))
        
        player_health_text = self.font_small.render(
            f'我方巢穴: {int(self.player_nest.health)}/{self.player_nest.max_health}', 
            True, config.PLAYER_COLOR
        )
        self.screen.blit(player_health_text, (20, 10))
        
        enemy_health_text = self.font_small.render(
            f'敌方巢穴: {int(self.enemy_nest.health)}/{self.enemy_nest.max_health}', 
            True, config.ENEMY_COLOR
        )
        self.screen.blit(enemy_health_text, (config.SCREEN_WIDTH - 200, 10))
    
    def _draw_game_over(self):
        overlay = pygame.Surface((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(config.BLACK)
        self.screen.blit(overlay, (0, 0))
        
        winner_color = config.PLAYER_COLOR if self.winner == 'player' else config.ENEMY_COLOR
        winner_text = '玩家胜利!' if self.winner == 'player' else '敌方胜利!'
        
        text_surface = self.font_large.render(winner_text, True, winner_color)
        text_rect = text_surface.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(text_surface, text_rect)
        
        restart_text = self.font_medium.render('按 R 键重新开始', True, config.WHITE)
        restart_rect = restart_text.get_rect(center=(config.SCREEN_WIDTH // 2, config.SCREEN_HEIGHT // 2 + 30))
        self.screen.blit(restart_text, restart_rect)
    
    def reset(self):
        self.__init__(self.screen)
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(config.FPS)
