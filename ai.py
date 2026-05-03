import random
import config
import math

class SimpleAI:
    def __init__(self, team):
        self.team = team
        self.decision_cooldown = 0
        self.strategy = 'balanced'
        self.last_decision = None
    
    def assess_situation(self, enemy_units, enemy_nest, my_units, my_nest, resource_points):
        enemy_count = len([u for u in enemy_units if u.health > 0])
        my_count = len([u for u in my_units if u.health > 0])
        
        my_nest_health_ratio = my_nest.health / my_nest.max_health if my_nest.max_health > 0 else 0
        enemy_nest_health_ratio = enemy_nest.health / enemy_nest.max_health if enemy_nest.max_health > 0 else 0
        
        resources_under_my_control = sum(1 for rp in resource_points if rp.controller == self.team)
        total_resources = len(resource_points)
        resource_control_ratio = resources_under_my_control / total_resources if total_resources > 0 else 0
        
        return {
            'enemy_count': enemy_count,
            'my_count': my_count,
            'unit_ratio': my_count / (enemy_count + 1),
            'my_nest_health': my_nest_health_ratio,
            'enemy_nest_health': enemy_nest_health_ratio,
            'resource_control': resource_control_ratio,
            'my_resources': my_nest.resources
        }
    
    def decide_spawn(self, situation):
        if self.decision_cooldown > 0:
            self.decision_cooldown -= 1
            return None
        
        my_resources = situation['my_resources']
        unit_ratio = situation['unit_ratio']
        resource_control = situation['resource_control']
        my_nest_health = situation['my_nest_health']
        
        decision = None
        
        if my_nest_health < 0.3:
            self.strategy = 'defensive'
        elif unit_ratio > 2.0 and situation['enemy_nest_health'] < 0.7:
            self.strategy = 'aggressive'
        elif resource_control < 0.3:
            self.strategy = 'resource'
        else:
            self.strategy = 'balanced'
        
        if self.strategy == 'defensive':
            if my_resources >= config.LADYBUG_COST:
                decision = 'ladybug'
            elif my_resources >= config.ANT_COST:
                decision = 'ant'
        
        elif self.strategy == 'aggressive':
            if my_resources >= config.BEE_COST:
                decision = 'bee'
            elif my_resources >= config.ANT_COST:
                decision = 'ant'
        
        elif self.strategy == 'resource':
            if my_resources >= config.ANT_COST:
                decision = 'ant'
        
        else:
            if my_resources >= config.LADYBUG_COST and random.random() < 0.2:
                decision = 'ladybug'
            elif my_resources >= config.BEE_COST and random.random() < 0.4:
                decision = 'bee'
            elif my_resources >= config.ANT_COST:
                decision = 'ant'
        
        if decision:
            self.decision_cooldown = 90
            self.last_decision = decision
        
        return decision
    
    def update(self, enemy_units, enemy_nest, my_units, my_nest, resource_points):
        situation = self.assess_situation(enemy_units, enemy_nest, my_units, my_nest, resource_points)
        return self.decide_spawn(situation)
