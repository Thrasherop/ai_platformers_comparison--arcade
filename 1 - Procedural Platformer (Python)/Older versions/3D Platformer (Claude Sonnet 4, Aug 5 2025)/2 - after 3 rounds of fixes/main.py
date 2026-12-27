import pygame
import sys
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math
import random
from enum import Enum

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4

class Vec3:
    def __init__(self, x=0, y=0, z=0):
        self.x = x
        self.y = y
        self.z = z
    
    def __add__(self, other):
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)
    
    def __sub__(self, other):
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)
    
    def __mul__(self, scalar):
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def normalize(self):
        length = math.sqrt(self.x**2 + self.y**2 + self.z**2)
        if length > 0:
            return Vec3(self.x/length, self.y/length, self.z/length)
        return Vec3(0, 0, 0)
    
    def length(self):
        return math.sqrt(self.x**2 + self.y**2 + self.z**2)

class Camera:
    def __init__(self, pos):
        self.pos = pos
        self.yaw = 0
        self.pitch = 0
        self.mouse_sensitivity = 0.1
        
    def process_mouse(self, dx, dy):
        self.yaw += dx * self.mouse_sensitivity
        self.pitch -= dy * self.mouse_sensitivity
        self.pitch = max(-89, min(89, self.pitch))
        
    def get_forward(self):
        x = math.cos(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))
        y = math.sin(math.radians(self.pitch))
        z = math.sin(math.radians(self.yaw)) * math.cos(math.radians(self.pitch))
        return Vec3(x, y, z).normalize()
    
    def get_right(self):
        forward = self.get_forward()
        # Cross product of forward and up to get right vector
        return Vec3(-forward.z, 0, forward.x).normalize()
    
    def update(self):
        glLoadIdentity()
        forward = self.get_forward()
        look_at = self.pos + forward
        gluLookAt(self.pos.x, self.pos.y, self.pos.z,
                  look_at.x, look_at.y, look_at.z,
                  0, 1, 0)

class Platform:
    def __init__(self, x, y, z, width=1, height=1, depth=1, color=(0.5, 0.5, 0.5)):
        self.pos = Vec3(x, y, z)
        self.width = width
        self.height = height
        self.depth = depth
        self.color = color
        
    def draw(self):
        glPushMatrix()
        glTranslatef(self.pos.x, self.pos.y, self.pos.z)
        glColor3f(*self.color)
        
        # Draw cube
        glBegin(GL_QUADS)
        
        # Front face
        glVertex3f(-self.width/2, -self.height/2, self.depth/2)
        glVertex3f(self.width/2, -self.height/2, self.depth/2)
        glVertex3f(self.width/2, self.height/2, self.depth/2)
        glVertex3f(-self.width/2, self.height/2, self.depth/2)
        
        # Back face
        glVertex3f(-self.width/2, -self.height/2, -self.depth/2)
        glVertex3f(-self.width/2, self.height/2, -self.depth/2)
        glVertex3f(self.width/2, self.height/2, -self.depth/2)
        glVertex3f(self.width/2, -self.height/2, -self.depth/2)
        
        # Top face
        glVertex3f(-self.width/2, self.height/2, -self.depth/2)
        glVertex3f(-self.width/2, self.height/2, self.depth/2)
        glVertex3f(self.width/2, self.height/2, self.depth/2)
        glVertex3f(self.width/2, self.height/2, -self.depth/2)
        
        # Bottom face
        glVertex3f(-self.width/2, -self.height/2, -self.depth/2)
        glVertex3f(self.width/2, -self.height/2, -self.depth/2)
        glVertex3f(self.width/2, -self.height/2, self.depth/2)
        glVertex3f(-self.width/2, -self.height/2, self.depth/2)
        
        # Right face
        glVertex3f(self.width/2, -self.height/2, -self.depth/2)
        glVertex3f(self.width/2, self.height/2, -self.depth/2)
        glVertex3f(self.width/2, self.height/2, self.depth/2)
        glVertex3f(self.width/2, -self.height/2, self.depth/2)
        
        # Left face
        glVertex3f(-self.width/2, -self.height/2, -self.depth/2)
        glVertex3f(-self.width/2, -self.height/2, self.depth/2)
        glVertex3f(-self.width/2, self.height/2, self.depth/2)
        glVertex3f(-self.width/2, self.height/2, -self.depth/2)
        
        glEnd()
        glPopMatrix()
    
    def check_collision(self, pos, radius=0.5):
        return (abs(pos.x - self.pos.x) < self.width/2 + radius and
                abs(pos.y - self.pos.y) < self.height/2 + radius and
                abs(pos.z - self.pos.z) < self.depth/2 + radius)

class Enemy:
    def __init__(self, x, y, z):
        self.pos = Vec3(x, y, z)
        self.velocity = Vec3(random.uniform(-1, 1), 0, random.uniform(-1, 1)).normalize()
        self.speed = 2.0
        self.size = 0.3
        self.color = (1.0, 0.2, 0.2)
        self.move_timer = 0
        
    def update(self, dt, platforms):
        self.move_timer += dt
        
        # Change direction occasionally
        if self.move_timer > 2.0:
            self.velocity = Vec3(random.uniform(-1, 1), 0, random.uniform(-1, 1)).normalize()
            self.move_timer = 0
        
        # Move
        next_pos = self.pos + self.velocity * self.speed * dt
        
        # Check platform collisions
        collision = False
        for platform in platforms:
            if platform.check_collision(next_pos, self.size):
                collision = True
                break
        
        if not collision:
            self.pos = next_pos
        else:
            # Bounce off
            self.velocity = self.velocity * -1
            self.move_timer = 0
    
    def draw(self):
        glPushMatrix()
        glTranslatef(self.pos.x, self.pos.y + self.size, self.pos.z)
        glColor3f(*self.color)
        
        # Draw simple cube enemy
        size = self.size
        glBegin(GL_QUADS)
        
        # Simple cube (shortened version)
        vertices = [
            [-size, -size, size], [size, -size, size], [size, size, size], [-size, size, size],
            [-size, -size, -size], [-size, size, -size], [size, size, -size], [size, -size, -size],
            [-size, size, -size], [-size, size, size], [size, size, size], [size, size, -size],
            [-size, -size, -size], [size, -size, -size], [size, -size, size], [-size, -size, size],
            [size, -size, -size], [size, size, -size], [size, size, size], [size, -size, size],
            [-size, -size, -size], [-size, -size, size], [-size, size, size], [-size, size, -size]
        ]
        
        for i in range(0, len(vertices), 4):
            for j in range(4):
                glVertex3f(*vertices[i + j])
                
        glEnd()
        glPopMatrix()
    
    def check_collision(self, pos, radius=0.5):
        distance = (self.pos - pos).length()
        return distance < self.size + radius

class Player:
    def __init__(self, x, y, z):
        self.pos = Vec3(x, y, z)
        self.velocity = Vec3(0, 0, 0)
        self.grounded = False
        self.double_jump = True
        self.speed = 5.0
        self.jump_force = 8.0
        self.gravity = -20.0
        self.radius = 0.4
        
    def update(self, dt, platforms, keys, camera):
        # Handle camera-relative movement
        move_vec = Vec3(0, 0, 0)
        
        if keys[pygame.K_w]:
            forward = camera.get_forward()
            move_vec = move_vec + Vec3(forward.x, 0, forward.z).normalize()
        if keys[pygame.K_s]:
            forward = camera.get_forward()
            move_vec = move_vec - Vec3(forward.x, 0, forward.z).normalize()
        if keys[pygame.K_a]:
            right = camera.get_right()
            move_vec = move_vec - right
        if keys[pygame.K_d]:
            right = camera.get_right()
            move_vec = move_vec + right
            
        if move_vec.length() > 0:
            move_vec = move_vec.normalize()
            
        self.velocity.x = move_vec.x * self.speed
        self.velocity.z = move_vec.z * self.speed
        
        # Apply gravity
        self.velocity.y += self.gravity * dt
        
        # Update position with better collision detection
        # Test X movement
        test_pos = Vec3(self.pos.x + self.velocity.x * dt, self.pos.y, self.pos.z)
        x_collision = False
        for platform in platforms:
            if platform.check_collision(test_pos, self.radius):
                x_collision = True
                break
        
        if not x_collision:
            self.pos.x = test_pos.x
        
        # Test Z movement
        test_pos = Vec3(self.pos.x, self.pos.y, self.pos.z + self.velocity.z * dt)
        z_collision = False
        for platform in platforms:
            if platform.check_collision(test_pos, self.radius):
                z_collision = True
                break
        
        if not z_collision:
            self.pos.z = test_pos.z
        
        # Test Y movement (vertical)
        test_pos = Vec3(self.pos.x, self.pos.y + self.velocity.y * dt, self.pos.z)
        self.grounded = False
        y_collision = False
        
        for platform in platforms:
            if platform.check_collision(test_pos, self.radius):
                if self.velocity.y < 0:  # Falling
                    # Land on top of platform
                    self.pos.y = platform.pos.y + platform.height/2 + self.radius
                    self.velocity.y = 0
                    self.grounded = True
                    self.double_jump = True
                    y_collision = True
                    break
                elif self.velocity.y > 0:  # Jumping up
                    # Hit bottom of platform
                    self.pos.y = platform.pos.y - platform.height/2 - self.radius
                    self.velocity.y = 0
                    y_collision = True
                    break
        
        # If no Y collision, update Y position and check if we're still on ground
        if not y_collision:
            self.pos.y = test_pos.y
            
            # Check if we're still standing on a platform (for walking off edges)
            ground_check_pos = Vec3(self.pos.x, self.pos.y - 0.1, self.pos.z)
            for platform in platforms:
                if platform.check_collision(ground_check_pos, self.radius):
                    self.grounded = True
                    self.double_jump = True
                    break
        
        # Ground check (falling into void)
        if self.pos.y < -10:
            self.grounded = True
            self.pos.y = -10
            self.velocity.y = 0
            self.double_jump = True
    
    def jump(self):
        if self.grounded:
            self.velocity.y = self.jump_force
            self.grounded = False
        elif self.double_jump:
            self.velocity.y = self.jump_force
            self.double_jump = False

class LevelGenerator:
    def __init__(self):
        self.platforms = []
        self.enemies = []
        self.exit_pos = Vec3(0, 0, 0)
        
    def generate(self, level):
        self.platforms = []
        self.enemies = []
        
        # Start platform
        self.platforms.append(Platform(0, -1, 0, 3, 1, 3, (0.3, 0.8, 0.3)))
        
        # Generate path
        current_pos = Vec3(0, 0, 0)
        
        for i in range(5 + level * 2):
            # Random jump distance
            jump_dist = random.uniform(2, 4 + level * 0.5)
            jump_height = random.uniform(-1, 2 + level * 0.3)
            direction = random.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
            
            current_pos.x += direction[0] * jump_dist
            current_pos.z += direction[1] * jump_dist
            current_pos.y += jump_height
            
            # Platform size
            size = random.uniform(1.5, 3)
            color = (random.uniform(0.3, 0.7), random.uniform(0.3, 0.7), random.uniform(0.3, 0.7))
            
            self.platforms.append(Platform(current_pos.x, current_pos.y - 1, current_pos.z, size, 1, size, color))
            
            # Add enemies
            if i > 1 and random.random() < 0.3 + level * 0.1:
                self.enemies.append(Enemy(current_pos.x, current_pos.y, current_pos.z))
        
        # Exit platform
        self.exit_pos = Vec3(current_pos.x, current_pos.y + 1, current_pos.z)
        self.platforms.append(Platform(current_pos.x, current_pos.y - 1, current_pos.z, 2, 3, 2, (1.0, 1.0, 0.3)))

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1024, 768), pygame.DOUBLEBUF | pygame.OPENGL)
        pygame.display.set_caption("3D Platformer")
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)
        
        # OpenGL setup
        glEnable(GL_DEPTH_TEST)
        glMatrixMode(GL_PROJECTION)
        gluPerspective(70, 1024/768, 0.1, 100)
        glMatrixMode(GL_MODELVIEW)
        
        # Game state
        self.state = GameState.PLAYING
        self.level = 1
        self.lives = 3
        self.score = 0
        
        # Game objects
        self.player = Player(0, 1, 0)
        self.camera = Camera(Vec3(0, 2, 0))
        self.level_gen = LevelGenerator()
        self.level_gen.generate(self.level)
        
        # Input
        self.keys = pygame.key.get_pressed()
        self.mouse_grabbed = True
        self.clock = pygame.time.Clock()
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == GameState.PLAYING:
                        self.state = GameState.PAUSED
                        pygame.mouse.set_visible(True)
                        pygame.event.set_grab(False)
                        self.mouse_grabbed = False
                    elif self.state == GameState.PAUSED:
                        self.state = GameState.PLAYING
                        pygame.mouse.set_visible(False)
                        pygame.event.set_grab(True)
                        self.mouse_grabbed = True
                        
                if event.key == pygame.K_SPACE and self.state == GameState.PLAYING:
                    self.player.jump()
                    
                if event.key == pygame.K_r and self.state == GameState.GAME_OVER:
                    self.restart_level()
                    
            if event.type == pygame.MOUSEMOTION and self.mouse_grabbed:
                self.camera.process_mouse(event.rel[0], event.rel[1])
                
        self.keys = pygame.key.get_pressed()
        return True
    
    def update(self, dt):
        if self.state != GameState.PLAYING:
            return
            
        # Update player
        self.player.update(dt, self.level_gen.platforms, self.keys, self.camera)
        
        # Update camera to follow player
        self.camera.pos = Vec3(self.player.pos.x, self.player.pos.y + 1.6, self.player.pos.z)
        
        # Update enemies
        for enemy in self.level_gen.enemies:
            enemy.update(dt, self.level_gen.platforms)
            
            # Check player-enemy collision
            if enemy.check_collision(self.player.pos):
                self.lives -= 1
                if self.lives <= 0:
                    self.state = GameState.GAME_OVER
                else:
                    self.restart_level()
                return
        
        # Check if player reached exit
        if (self.player.pos - self.level_gen.exit_pos).length() < 1.5:
            self.level += 1
            self.score += 100 * self.level
            self.level_gen.generate(self.level)
            self.player.pos = Vec3(0, 1, 0)
            
        # Check if player fell
        if self.player.pos.y < -15:
            self.lives -= 1
            if self.lives <= 0:
                self.state = GameState.GAME_OVER
            else:
                self.restart_level()
    
    def restart_level(self):
        self.player.pos = Vec3(0, 1, 0)
        self.player.velocity = Vec3(0, 0, 0)
        self.state = GameState.PLAYING
    
    def render(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        if self.state == GameState.PLAYING or self.state == GameState.PAUSED:
            self.camera.update()
            
            # Draw platforms
            for platform in self.level_gen.platforms:
                platform.draw()
            
            # Draw enemies
            for enemy in self.level_gen.enemies:
                enemy.draw()
            
            # Draw exit marker
            glPushMatrix()
            glTranslatef(self.level_gen.exit_pos.x, self.level_gen.exit_pos.y, self.level_gen.exit_pos.z)
            glColor3f(1.0, 1.0, 0.0)
            # Simple spinning cube
            glRotatef(pygame.time.get_ticks() * 0.1, 0, 1, 0)
            glBegin(GL_QUADS)
            size = 0.3
            vertices = [
                [-size, -size, size], [size, -size, size], [size, size, size], [-size, size, size],
                [-size, -size, -size], [-size, size, -size], [size, size, -size], [size, -size, -size],
                [-size, size, -size], [-size, size, size], [size, size, size], [size, size, -size],
                [-size, -size, -size], [size, -size, -size], [size, -size, size], [-size, -size, size],
                [size, -size, -size], [size, size, -size], [size, size, size], [size, -size, size],
                [-size, -size, -size], [-size, -size, size], [-size, size, size], [-size, size, -size]
            ]
            for i in range(0, len(vertices), 4):
                for j in range(4):
                    glVertex3f(*vertices[i + j])
            glEnd()
            glPopMatrix()
        
        # Draw UI
        self.draw_ui()
        
        pygame.display.flip()
    
    def draw_ui(self):
        # Switch to 2D rendering
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, 1024, 768, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()
        
        glDisable(GL_DEPTH_TEST)
        
        if self.state == GameState.PAUSED:
            # Draw pause overlay
            glColor4f(0, 0, 0, 0.5)
            glBegin(GL_QUADS)
            glVertex2f(0, 0)
            glVertex2f(1024, 0)
            glVertex2f(1024, 768)
            glVertex2f(0, 768)
            glEnd()
            
        elif self.state == GameState.GAME_OVER:
            # Draw game over screen
            glColor3f(1, 0, 0)
            glBegin(GL_QUADS)
            glVertex2f(0, 0)
            glVertex2f(1024, 0)
            glVertex2f(1024, 768)
            glVertex2f(0, 768)
            glEnd()
        
        glEnable(GL_DEPTH_TEST)
        
        # Restore 3D projection
        glPopMatrix()
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
    
    def run(self):
        running = True
        
        while running:
            dt = self.clock.tick(60) / 1000.0
            
            running = self.handle_events()
            self.update(dt)
            self.render()
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()