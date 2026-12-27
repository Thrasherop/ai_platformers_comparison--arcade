"""
Procedural level generation system
"""

import random
import numpy as np
from OpenGL.GL import *
from .platforms import Platform, MovingPlatform, CollapsingPlatform
from .enemies import Enemy, PatrolEnemy, ChaserEnemy, ShooterEnemy
from .collectibles import Collectible
from .biomes import Biome, get_biome

class Level:
    def __init__(self, seed, level_num):
        self.seed = seed
        self.level_num = level_num
        random.seed(seed)
        np.random.seed(seed)
        
        # Level parameters that scale with difficulty
        self.length = 50 + level_num * 20  # Level gets longer
        self.difficulty = min(level_num / 10.0, 2.0)  # Difficulty caps at 2.0
        
        # Biome
        self.biome = get_biome(level_num)
        
        # Level components
        self.platforms = []
        self.enemies = []
        self.collectibles = []
        self.hazards = []
        
        # Start and end positions
        self.start_pos = [0, 2, 0]
        self.exit_pos = [self.length, 2, 0]
        
        # Score tracking
        self.collected_items = set()
        self.defeated_enemies = set()
        self.score_buffer = 0
        
        # Generate level
        self._generate_level()
        
    def _generate_level(self):
        """Generate the level procedurally with linear progression"""
        # Create main path
        current_pos = np.array([0.0, 0.0, 0.0])
        path_positions = [current_pos.copy()]
        
        # Generate linear path
        for i in range(int(self.length / 5)):
            # Forward progression with some variation
            dx = random.uniform(3, 6)
            dy = random.uniform(-2, 3) * (1 + self.difficulty * 0.5)
            dz = random.uniform(-2, 2)
            
            # Ensure forward progression
            current_pos[0] += dx
            current_pos[1] += dy
            current_pos[1] = max(-5, min(20, current_pos[1]))  # Clamp height
            current_pos[2] += dz
            current_pos[2] = max(-10, min(10, current_pos[2]))  # Keep path centered
            
            path_positions.append(current_pos.copy())
        
        # Create platforms along the path
        for i in range(len(path_positions) - 1):
            start = path_positions[i]
            end = path_positions[i + 1]
            
            # Main platform at each path point
            platform_size = [
                random.uniform(3, 5) * (1 - self.difficulty * 0.2),
                0.5,
                random.uniform(3, 5) * (1 - self.difficulty * 0.2)
            ]
            
            # Choose platform type based on difficulty
            platform_type_roll = random.random()
            if platform_type_roll < 0.7 - self.difficulty * 0.2:
                # Static platform
                self.platforms.append(Platform(start.tolist(), platform_size, self.biome))
            elif platform_type_roll < 0.85:
                # Moving platform
                move_dir = random.choice([[1, 0, 0], [0, 1, 0], [0, 0, 1]])
                move_range = random.uniform(2, 4) * (1 + self.difficulty * 0.5)
                self.platforms.append(MovingPlatform(
                    start.tolist(), platform_size, move_dir, move_range, self.biome
                ))
            else:
                # Collapsing platform
                self.platforms.append(CollapsingPlatform(start.tolist(), platform_size, self.biome))
            
            # Add intermediate platforms for longer jumps
            if np.linalg.norm(end - start) > 6:
                mid_point = (start + end) / 2
                mid_point[1] -= random.uniform(0, 2)  # Slightly lower
                self.platforms.append(Platform(
                    mid_point.tolist(),
                    [2, 0.5, 2],  # Smaller platform
                    self.biome
                ))
        
        # Add final platform at exit
        self.platforms.append(Platform(
            [self.exit_pos[0], self.exit_pos[1] - 2, self.exit_pos[2]],
            [6, 0.5, 6],
            self.biome
        ))
        
        # Add enemies along the path
        enemy_count = int(5 + self.level_num * 2)
        for i in range(enemy_count):
            platform_idx = random.randint(1, len(self.platforms) - 2)
            platform = self.platforms[platform_idx]
            
            enemy_pos = platform.position.copy()
            enemy_pos[1] += 1.5  # Place enemy on platform
            
            # Choose enemy type based on level
            enemy_type_roll = random.random()
            if enemy_type_roll < 0.5:
                self.enemies.append(PatrolEnemy(enemy_pos))
            elif enemy_type_roll < 0.75 or self.level_num < 3:
                self.enemies.append(ChaserEnemy(enemy_pos))
            else:
                self.enemies.append(ShooterEnemy(enemy_pos))
        
        # Add collectibles
        collectible_count = int(10 + self.level_num * 3)
        for i in range(collectible_count):
            platform_idx = random.randint(0, len(self.platforms) - 1)
            platform = self.platforms[platform_idx]
            
            collect_pos = platform.position.copy()
            collect_pos[1] += 1.5
            collect_pos[0] += random.uniform(-1, 1)
            collect_pos[2] += random.uniform(-1, 1)
            
            self.collectibles.append(Collectible(collect_pos, i))
        
        # Add hazards based on biome
        self._add_biome_hazards()
        
    def _add_biome_hazards(self):
        """Add biome-specific hazards"""
        # This would be expanded based on biome type
        pass
        
    def update(self, dt, player):
        """Update level elements"""
        # Update platforms
        for platform in self.platforms:
            platform.update(dt, player)
        
        # Update enemies
        for enemy in self.enemies:
            if enemy.active:
                enemy.update(dt, player, self)
                
                # Check if enemy damages player
                if enemy.check_player_collision(player.position, player.radius):
                    player.take_damage(enemy.damage)
                    
                # Check if enemy is defeated
                if enemy.health <= 0 and id(enemy) not in self.defeated_enemies:
                    self.defeated_enemies.add(id(enemy))
                    self.score_buffer += enemy.score_value
                    enemy.active = False
        
        # Update collectibles
        for collectible in self.collectibles:
            if collectible.active:
                collectible.update(dt)
                
                # Check collection
                if collectible.check_collection(player.position, player.radius):
                    if collectible.id not in self.collected_items:
                        self.collected_items.add(collectible.id)
                        self.score_buffer += collectible.value
                        collectible.active = False
        
    def render(self):
        """Render the level"""
        # Set up lighting based on biome
        self.biome.setup_lighting()
        
        # Render skybox/background
        self._render_background()
        
        # Render platforms
        for platform in self.platforms:
            platform.render()
        
        # Render enemies
        for enemy in self.enemies:
            if enemy.active:
                enemy.render()
        
        # Render collectibles
        for collectible in self.collectibles:
            if collectible.active:
                collectible.render()
        
        # Render exit
        self._render_exit()
        
    def _render_background(self):
        """Render background/skybox"""
        glDisable(GL_LIGHTING)
        glBegin(GL_QUADS)
        
        # Simple gradient background based on biome
        colors = self.biome.get_sky_colors()
        
        # Far plane
        glColor3f(*colors[0])
        glVertex3f(-100, -50, -100)
        glVertex3f(100, -50, -100)
        glColor3f(*colors[1])
        glVertex3f(100, 50, -100)
        glVertex3f(-100, 50, -100)
        
        glEnd()
        glEnable(GL_LIGHTING)
        
    def _render_exit(self):
        """Render the level exit"""
        glPushMatrix()
        glTranslatef(*self.exit_pos)
        
        # Glowing exit portal
        glDisable(GL_LIGHTING)
        glColor3f(0.0, 1.0, 1.0)
        
        # Draw rotating ring
        import math
        for i in range(20):
            angle = i * 2 * math.pi / 20
            next_angle = (i + 1) * 2 * math.pi / 20
            
            glBegin(GL_QUADS)
            glVertex3f(math.cos(angle) * 1.5, -1, math.sin(angle) * 1.5)
            glVertex3f(math.cos(next_angle) * 1.5, -1, math.sin(next_angle) * 1.5)
            glVertex3f(math.cos(next_angle) * 1.5, 1, math.sin(next_angle) * 1.5)
            glVertex3f(math.cos(angle) * 1.5, 1, math.sin(angle) * 1.5)
            glEnd()
        
        glEnable(GL_LIGHTING)
        glPopMatrix()
        
    def check_player_collision(self, old_pos, new_pos, radius, height):
        """Check and resolve player collision with level geometry"""
        final_pos = new_pos.copy()
        on_ground = False
        
        # Check collision with platforms
        for platform in self.platforms:
            if platform.active:
                final_pos, ground = platform.check_collision(old_pos, final_pos, radius, height)
                on_ground = on_ground or ground
        
        return final_pos, on_ground
        
    def is_at_exit(self, player_pos):
        """Check if player reached the exit"""
        dist = np.linalg.norm(np.array(player_pos) - np.array(self.exit_pos))
        return dist < 2.0
        
    def collect_score(self):
        """Get and reset score buffer"""
        score = self.score_buffer
        self.score_buffer = 0
        return score 