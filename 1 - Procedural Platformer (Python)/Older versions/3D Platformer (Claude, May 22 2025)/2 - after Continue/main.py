import pygame
import OpenGL.GL as gl
import OpenGL.GLU as glu
import math
import random
import time
from dataclasses import dataclass
from typing import List, Tuple, Optional
from enum import Enum

# Initialize Pygame and OpenGL
pygame.init()

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4

class EnemyType(Enum):
    PATROL = 1
    CHASE = 2
    SHOOTER = 3

class BiomeType(Enum):
    FOREST = 1
    DESERT = 2
    ICE = 3
    LAVA = 4
    CITY = 5

@dataclass
class Vector3:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    
    def __add__(self, other):
        return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other):
        return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar):
        return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def length(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)
    
    def normalize(self):
        l = self.length()
        if l > 0:
            return Vector3(self.x/l, self.y/l, self.z/l)
        return Vector3()

class Platform:
    def __init__(self, position: Vector3, size: Vector3, platform_type="static"):
        self.position = position
        self.size = size
        self.type = platform_type
        self.active = True
        self.move_direction = Vector3(1, 0, 0)
        self.move_speed = 2.0
        self.original_pos = Vector3(position.x, position.y, position.z)
        self.move_range = 5.0
        self.collapse_timer = 0.0
        
    def update(self, dt):
        if self.type == "moving":
            self.position = self.position + self.move_direction * self.move_speed * dt
            if abs(self.position.x - self.original_pos.x) > self.move_range:
                self.move_direction.x *= -1
        elif self.type == "collapsing" and self.collapse_timer > 0:
            self.collapse_timer -= dt
            if self.collapse_timer <= 0:
                self.active = False
    
    def trigger_collapse(self):
        if self.type == "collapsing":
            self.collapse_timer = 2.0
    
    def draw(self):
        if not self.active:
            return
            
        gl.glPushMatrix()
        gl.glTranslatef(self.position.x, self.position.y, self.position.z)
        gl.glScalef(self.size.x, self.size.y, self.size.z)
        
        # Set color based on platform type
        if self.type == "moving":
            gl.glColor3f(0.8, 0.4, 0.2)
        elif self.type == "collapsing":
            intensity = max(0.3, self.collapse_timer / 2.0)
            gl.glColor3f(1.0, intensity, intensity)
        else:
            gl.glColor3f(0.5, 0.5, 0.5)
        
        # Draw cube
        self._draw_cube()
        gl.glPopMatrix()
    
    def _draw_cube(self):
        vertices = [
            [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],
            [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]
        ]
        
        faces = [
            [0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1],
            [2, 6, 7, 3], [0, 3, 7, 4], [1, 5, 6, 2]
        ]
        
        gl.glBegin(gl.GL_QUADS)
        for face in faces:
            for vertex in face:
                gl.glVertex3fv(vertices[vertex])
        gl.glEnd()

class Enemy:
    def __init__(self, position: Vector3, enemy_type: EnemyType):
        self.position = position
        self.type = enemy_type
        self.health = 1
        self.speed = 3.0
        self.patrol_points = [Vector3(position.x - 3, position.y, position.z),
                             Vector3(position.x + 3, position.y, position.z)]
        self.patrol_target = 0
        self.last_shot = 0.0
        self.projectiles = []
        self.active = True
        
    def update(self, dt, player_pos: Vector3):
        if not self.active:
            return
            
        if self.type == EnemyType.PATROL:
            target = self.patrol_points[self.patrol_target]
            direction = target - self.position
            if direction.length() < 0.5:
                self.patrol_target = 1 - self.patrol_target
            else:
                direction = direction.normalize()
                self.position = self.position + direction * self.speed * dt
                
        elif self.type == EnemyType.CHASE:
            direction = player_pos - self.position
            if direction.length() > 0.5:
                direction = direction.normalize()
                self.position = self.position + direction * self.speed * dt
                
        elif self.type == EnemyType.SHOOTER:
            current_time = time.time()
            if current_time - self.last_shot > 2.0:
                direction = player_pos - self.position
                if direction.length() < 15.0:
                    direction = direction.normalize()
                    self.projectiles.append({
                        'pos': Vector3(self.position.x, self.position.y, self.position.z),
                        'dir': direction,
                        'speed': 8.0
                    })
                    self.last_shot = current_time
        
        # Update projectiles
        for proj in self.projectiles[:]:
            proj['pos'] = proj['pos'] + proj['dir'] * proj['speed'] * dt
            if (proj['pos'] - self.position).length() > 20.0:
                self.projectiles.remove(proj)
    
    def take_damage(self):
        self.health -= 1
        if self.health <= 0:
            self.active = False
    
    def draw(self):
        if not self.active:
            return
            
        gl.glPushMatrix()
        gl.glTranslatef(self.position.x, self.position.y + 1, self.position.z)
        
        if self.type == EnemyType.PATROL:
            gl.glColor3f(0.8, 0.8, 0.2)
        elif self.type == EnemyType.CHASE:
            gl.glColor3f(0.8, 0.2, 0.2)
        else:
            gl.glColor3f(0.2, 0.2, 0.8)
        
        # Draw simple enemy as a sphere-like shape
        gl.glScalef(0.8, 0.8, 0.8)
        self._draw_cube()
        gl.glPopMatrix()
        
        # Draw projectiles
        gl.glColor3f(1.0, 0.0, 0.0)
        for proj in self.projectiles:
            gl.glPushMatrix()
            gl.glTranslatef(proj['pos'].x, proj['pos'].y, proj['pos'].z)
            gl.glScalef(0.2, 0.2, 0.2)
            self._draw_cube()
            gl.glPopMatrix()
    
    def _draw_cube(self):
        vertices = [
            [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],
            [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]
        ]
        
        faces = [
            [0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1],
            [2, 6, 7, 3], [0, 3, 7, 4], [1, 5, 6, 2]
        ]
        
        gl.glBegin(gl.GL_QUADS)
        for face in faces:
            for vertex in face:
                gl.glVertex3fv(vertices[vertex])
        gl.glEnd()

class Player:
    def __init__(self):
        self.position = Vector3(0, 2, 0)
        self.velocity = Vector3()
        self.rotation_x = 0.0
        self.rotation_y = 0.0
        self.on_ground = False
        self.health = 3
        self.score = 0
        self.lives = 3
        self.jump_count = 0
        self.max_jumps = 2
        
    def update(self, dt, platforms: List[Platform]):
        # Apply gravity
        self.velocity.y -= 20.0 * dt
        
        # Update position
        new_pos = self.position + self.velocity * dt
        
        # Check collision with platforms
        self.on_ground = False
        player_bounds = {
            'min_x': new_pos.x - 0.5, 'max_x': new_pos.x + 0.5,
            'min_y': new_pos.y - 1.0, 'max_y': new_pos.y + 0.1,
            'min_z': new_pos.z - 0.5, 'max_z': new_pos.z + 0.5
        }
        
        for platform in platforms:
            if not platform.active:
                continue
                
            platform_bounds = {
                'min_x': platform.position.x - platform.size.x/2,
                'max_x': platform.position.x + platform.size.x/2,
                'min_y': platform.position.y - platform.size.y/2,
                'max_y': platform.position.y + platform.size.y/2,
                'min_z': platform.position.z - platform.size.z/2,
                'max_z': platform.position.z + platform.size.z/2
            }
            
            # Check if player intersects with platform
            if (player_bounds['max_x'] > platform_bounds['min_x'] and 
                player_bounds['min_x'] < platform_bounds['max_x'] and
                player_bounds['max_z'] > platform_bounds['min_z'] and
                player_bounds['min_z'] < platform_bounds['max_z']):
                
                # Landing on top
                if (self.velocity.y <= 0 and 
                    self.position.y > platform.position.y + platform.size.y/2 and
                    new_pos.y - 1.0 <= platform.position.y + platform.size.y/2):
                    new_pos.y = platform.position.y + platform.size.y/2 + 1.0
                    self.velocity.y = 0
                    self.on_ground = True
                    self.jump_count = 0
                    
                    # Trigger collapse if collapsing platform
                    platform.trigger_collapse()
        
        # Prevent falling through world
        if new_pos.y < -20:
            self.take_damage()
            return
        
        self.position = new_pos
    
    def jump(self):
        if self.jump_count < self.max_jumps:
            self.velocity.y = 12.0
            self.jump_count += 1
    
    def move(self, forward, right, dt):
        speed = 8.0
        
        # Calculate movement direction based on rotation
        cos_y = math.cos(math.radians(self.rotation_y))
        sin_y = math.sin(math.radians(self.rotation_y))
        
        move_x = (-sin_y * forward + cos_y * right) * speed * dt
        move_z = (-cos_y * forward - sin_y * right) * speed * dt
        
        self.position.x += move_x
        self.position.z += move_z
    
    def rotate(self, dx, dy):
        self.rotation_y += dx * 0.2
        self.rotation_x += dy * 0.2
        self.rotation_x = max(-90, min(90, self.rotation_x))
    
    def take_damage(self):
        self.health -= 1
        if self.health <= 0:
            self.lives -= 1
            if self.lives > 0:
                self.health = 3
                self.position = Vector3(0, 2, 0)
                self.velocity = Vector3()
            # If lives <= 0, game over will be handled in main game loop

class LevelGenerator:
    def __init__(self, seed: int = None):
        self.seed = seed or random.randint(1, 1000000)
        random.seed(self.seed)
        
    def generate_level(self, level_num: int):
        random.seed(self.seed + level_num)
        
        platforms = []
        enemies = []
        
        # Generate linear path
        current_pos = Vector3(0, 0, 0)
        
        # Start platform
        platforms.append(Platform(Vector3(0, 0, 0), Vector3(4, 1, 4)))
        
        # Generate path segments
        segment_count = 5 + level_num * 2
        for i in range(segment_count):
            # Increase difficulty with level
            gap_distance = 3 + random.uniform(0, level_num * 0.5)
            height_change = random.uniform(-2, 3 + level_num * 0.3)
            
            current_pos.x += gap_distance + random.uniform(-1, 1)
            current_pos.y += height_change
            current_pos.z += random.uniform(-2, 2)
            
            # Platform type based on level difficulty
            platform_type = "static"
            if level_num > 2 and random.random() < 0.3:
                platform_type = random.choice(["moving", "collapsing"])
            
            platform_size = Vector3(
                max(2, 4 - level_num * 0.2),
                1,
                max(2, 4 - level_num * 0.2)
            )
            
            platforms.append(Platform(
                Vector3(current_pos.x, current_pos.y, current_pos.z),
                platform_size,
                platform_type
            ))
            
            # Add enemies with increasing difficulty
            if level_num > 1 and random.random() < 0.4 + level_num * 0.1:
                enemy_types = list(EnemyType)
                if level_num < 3:
                    enemy_types = [EnemyType.PATROL]
                elif level_num < 5:
                    enemy_types = [EnemyType.PATROL, EnemyType.CHASE]
                
                enemy_type = random.choice(enemy_types)
                enemies.append(Enemy(
                    Vector3(current_pos.x, current_pos.y + 2, current_pos.z),
                    enemy_type
                ))
        
        # Exit platform
        current_pos.x += 5
        platforms.append(Platform(
            Vector3(current_pos.x, current_pos.y, current_pos.z),
            Vector3(4, 1, 4)
        ))
        
        return platforms, enemies, Vector3(current_pos.x, current_pos.y + 2, current_pos.z)

class Game:
    def __init__(self):
        # Initialize Pygame first
        pygame.init()
        
        self.width = 1200
        self.height = 800
        
        try:
            self.screen = pygame.display.set_mode((self.width, self.height), pygame.DOUBLEBUF | pygame.OPENGL)
            pygame.display.set_caption("3D First-Person Platformer")
            
            # OpenGL setup
            gl.glEnable(gl.GL_DEPTH_TEST)
            gl.glEnable(gl.GL_BLEND)
            gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
            gl.glMatrixMode(gl.GL_PROJECTION)
            glu.gluPerspective(70, self.width/self.height, 0.1, 100.0)
            gl.glMatrixMode(gl.GL_MODELVIEW)
            
        except Exception as e:
            print(f"Failed to initialize OpenGL: {e}")
            raise
        
        # Game state
        self.state = GameState.MENU
        self.player = Player()
        self.level_generator = LevelGenerator()
        self.current_level = 1
        self.platforms = []
        self.enemies = []
        self.exit_position = Vector3()
        
        # Input handling
        self.keys = {}
        self.mouse_locked = False
        
        print("Game initialized successfully!")
        
        # Generate first level
        self.generate_new_level()
        
    def generate_new_level(self):
        self.platforms, self.enemies, self.exit_position = self.level_generator.generate_level(self.current_level)
        self.player.position = Vector3(0, 2, 0)
        self.player.velocity = Vector3()
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                self.keys[event.key] = True
                
                if event.key == pygame.K_SPACE and self.state == GameState.PLAYING:
                    self.player.jump()
                elif event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                elif event.key == pygame.K_RETURN:
                    if self.state == GameState.MENU:
                        self.state = GameState.PLAYING
                        self.mouse_locked = True
                        pygame.mouse.set_visible(False)
                    elif self.state == GameState.GAME_OVER:
                        self.restart_game()
                elif event.key == pygame.K_q:
                    if self.state == GameState.PAUSED:
                        self.state = GameState.MENU
                        self.mouse_locked = False
                        pygame.mouse.set_visible(True)
                        
            elif event.type == pygame.KEYUP:
                if event.key in self.keys:
                    del self.keys[event.key]
            elif event.type == pygame.MOUSEMOTION and self.mouse_locked:
                dx, dy = event.rel
                self.player.rotate(dx, dy)
        
        return True
    
    def update(self, dt):
        if self.state != GameState.PLAYING:
            return
            
        # Player movement
        forward = 0
        right = 0
        if pygame.K_w in self.keys:
            forward = 1
        if pygame.K_s in self.keys:
            forward = -1
        if pygame.K_a in self.keys:
            right = -1
        if pygame.K_d in self.keys:
            right = 1
        
        self.player.move(forward, right, dt)
        self.player.update(dt, self.platforms)
        
        # Update platforms
        for platform in self.platforms:
            platform.update(dt)
        
        # Update enemies
        for enemy in self.enemies:
            enemy.update(dt, self.player.position)
            
            # Check enemy collision
            if enemy.active and (enemy.position - self.player.position).length() < 1.5:
                enemy.take_damage()
                self.player.score += 10
            
            # Check projectile collision
            for proj in enemy.projectiles[:]:
                if (proj['pos'] - self.player.position).length() < 1.0:
                    self.player.take_damage()
                    enemy.projectiles.remove(proj)
        
        # Check exit collision
        if (self.player.position - self.exit_position).length() < 2.0:
            self.current_level += 1
            self.player.score += 100
            self.generate_new_level()
        
        # Check game over
        if self.player.lives <= 0:
            self.state = GameState.GAME_OVER
    
    def render(self):
        gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)
        
        if self.state == GameState.MENU:
            self.render_menu()
        elif self.state == GameState.GAME_OVER:
            self.render_game_over()
        else:
            self.render_game()
            if self.state == GameState.PAUSED:
                self.render_pause_overlay()
        
        pygame.display.flip()
    
    def render_game(self):
        gl.glLoadIdentity()
        
        # Apply player rotation
        gl.glRotatef(-self.player.rotation_x, 1, 0, 0)
        gl.glRotatef(-self.player.rotation_y, 0, 1, 0)
        gl.glTranslatef(-self.player.position.x, -self.player.position.y, -self.player.position.z)
        
        # Set background color based on level
        colors = [(0.5, 0.8, 0.5), (0.8, 0.7, 0.3), (0.7, 0.9, 1.0), (0.8, 0.3, 0.3), (0.3, 0.3, 0.8)]
        bg_color = colors[(self.current_level - 1) % len(colors)]
        gl.glClearColor(bg_color[0], bg_color[1], bg_color[2], 1.0)
        
        # Draw platforms
        for platform in self.platforms:
            platform.draw()
        
        # Draw enemies
        for enemy in self.enemies:
            enemy.draw()
        
        # Draw exit
        gl.glPushMatrix()
        gl.glTranslatef(self.exit_position.x, self.exit_position.y, self.exit_position.z)
        gl.glColor3f(0.0, 1.0, 0.0)
        gl.glScalef(2, 3, 2)
        self._draw_cube()
        gl.glPopMatrix()
        
        # Draw HUD
        self.render_hud()
        
        # Draw crosshair when playing
        if self.mouse_locked:
            self.render_crosshair()
    
    def render_crosshair(self):
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        gl.glOrtho(0, self.width, self.height, 0, -1, 1)
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        
        gl.glDisable(gl.GL_DEPTH_TEST)
        
        # Draw simple crosshair
        gl.glColor3f(1.0, 1.0, 1.0)
        gl.glLineWidth(2.0)
        
        center_x, center_y = self.width // 2, self.height // 2
        
        gl.glBegin(gl.GL_LINES)
        # Horizontal line
        gl.glVertex2f(center_x - 10, center_y)
        gl.glVertex2f(center_x + 10, center_y)
        # Vertical line
        gl.glVertex2f(center_x, center_y - 10)
        gl.glVertex2f(center_x, center_y + 10)
        gl.glEnd()
        
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_MODELVIEW)
    
    def render_hud(self):
        # Switch to 2D rendering
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        gl.glOrtho(0, self.width, self.height, 0, -1, 1)
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        
        gl.glDisable(gl.GL_DEPTH_TEST)
        
        # Draw simple HUD rectangles as visual indicators
        # Health bar
        gl.glColor3f(0.8, 0.2, 0.2)
        self._draw_hud_rect(10, 10, 20 * self.player.health, 20)
        
        # Lives indicator
        for i in range(self.player.lives):
            gl.glColor3f(0.2, 0.8, 0.2)
            self._draw_hud_rect(10 + i * 25, 40, 20, 20)
        
        # Level indicator (simple bars)
        gl.glColor3f(0.2, 0.2, 0.8)
        for i in range(self.current_level):
            self._draw_hud_rect(10 + i * 15, 70, 10, 30)
        
        # Score indicator (proportional bar)
        score_width = min(200, self.player.score // 10)
        gl.glColor3f(0.8, 0.8, 0.2)
        self._draw_hud_rect(10, 110, score_width, 15)
        
        gl.glEnable(gl.GL_DEPTH_TEST)
        
        # Restore 3D rendering
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_MODELVIEW)
    
    def _draw_hud_rect(self, x, y, width, height):
        gl.glBegin(gl.GL_QUADS)
        gl.glVertex2f(x, y)
        gl.glVertex2f(x + width, y)
        gl.glVertex2f(x + width, y + height)
        gl.glVertex2f(x, y + height)
        gl.glEnd()
    
    def render_menu(self):
        gl.glClear(gl.GL_COLOR_BUFFER_BIT)
        gl.glClearColor(0.1, 0.1, 0.3, 1.0)
        
        # Draw simple menu graphics
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        gl.glOrtho(0, self.width, self.height, 0, -1, 1)
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        
        gl.glDisable(gl.GL_DEPTH_TEST)
        
        # Title representation (large rectangle)
        gl.glColor3f(0.8, 0.8, 0.8)
        self._draw_hud_rect(self.width//2 - 200, 100, 400, 80)
        
        # "Press ENTER to start" indicator
        gl.glColor3f(0.2, 0.8, 0.2)
        self._draw_hud_rect(self.width//2 - 150, 300, 300, 40)
        
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_MODELVIEW)
    
    def render_game_over(self):
        gl.glClear(gl.GL_COLOR_BUFFER_BIT)
        gl.glClearColor(0.3, 0.1, 0.1, 1.0)
        
        # Draw game over screen
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        gl.glOrtho(0, self.width, self.height, 0, -1, 1)
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        
        gl.glDisable(gl.GL_DEPTH_TEST)
        
        # Game Over indicator
        gl.glColor3f(0.8, 0.2, 0.2)
        self._draw_hud_rect(self.width//2 - 200, 150, 400, 80)
        
        # Score display (proportional)
        score_width = min(300, self.player.score // 5)
        gl.glColor3f(0.8, 0.8, 0.2)
        self._draw_hud_rect(self.width//2 - 150, 250, score_width, 30)
        
        # Level reached display
        for i in range(min(self.current_level, 20)):
            gl.glColor3f(0.2, 0.2, 0.8)
            self._draw_hud_rect(self.width//2 - 200 + i * 20, 300, 15, 30)
        
        # "Press ENTER to restart" indicator
        gl.glColor3f(0.2, 0.8, 0.2)
        self._draw_hud_rect(self.width//2 - 150, 400, 300, 40)
        
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_MODELVIEW)
    
    def render_pause_overlay(self):
        # Draw semi-transparent overlay
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        gl.glOrtho(0, self.width, self.height, 0, -1, 1)
        gl.glMatrixMode(gl.GL_MODELVIEW)
        gl.glPushMatrix()
        gl.glLoadIdentity()
        
        gl.glDisable(gl.GL_DEPTH_TEST)
        gl.glEnable(gl.GL_BLEND)
        gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
        
        # Semi-transparent overlay
        gl.glColor4f(0.0, 0.0, 0.0, 0.5)
        self._draw_hud_rect(0, 0, self.width, self.height)
        
        # Pause indicator
        gl.glColor3f(0.8, 0.8, 0.8)
        self._draw_hud_rect(self.width//2 - 100, self.height//2 - 50, 200, 100)
        
        gl.glDisable(gl.GL_BLEND)
        gl.glEnable(gl.GL_DEPTH_TEST)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_PROJECTION)
        gl.glPopMatrix()
        gl.glMatrixMode(gl.GL_MODELVIEW)
    
    def restart_game(self):
        self.player = Player()
        self.current_level = 1
        self.level_generator = LevelGenerator()
        self.generate_new_level()
        self.state = GameState.PLAYING
    
    def _draw_cube(self):
        vertices = [
            [-0.5, -0.5, -0.5], [0.5, -0.5, -0.5], [0.5, 0.5, -0.5], [-0.5, 0.5, -0.5],
            [-0.5, -0.5, 0.5], [0.5, -0.5, 0.5], [0.5, 0.5, 0.5], [-0.5, 0.5, 0.5]
        ]
        
        faces = [
            [0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1],
            [2, 6, 7, 3], [0, 3, 7, 4], [1, 5, 6, 2]
        ]
        
        gl.glBegin(gl.GL_QUADS)
        for face in faces:
            for vertex in face:
                gl.glVertex3fv(vertices[vertex])
        gl.glEnd()
    
    def run(self):
        clock = pygame.time.Clock()
        running = True
        
        while running:
            dt = clock.tick(60) / 1000.0
            
            running = self.handle_events()
            self.update(dt)
            self.render()
        
        pygame.quit()

def main():
    """Main function to run the game with proper error handling."""
    try:
        print("Starting 3D First-Person Platformer...")
        print("Controls:")
        print("- WASD: Move")
        print("- Space: Jump (double jump available)")
        print("- Mouse: Look around")
        print("- Enter: Start game / Restart")
        print("- Escape: Pause / Resume")
        print("- Q: Quit to menu (when paused)")
        print("\nStarting game...")
        
        game = Game()
        game.run()
    except Exception as e:
        print(f"Error running game: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
