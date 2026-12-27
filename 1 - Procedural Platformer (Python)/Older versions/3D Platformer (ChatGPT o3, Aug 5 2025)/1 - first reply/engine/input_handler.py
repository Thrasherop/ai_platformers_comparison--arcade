import pygame
import math

class InputHandler:
    def __init__(self):
        pass

    def process_event(self, event, camera, state):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                state.player.jump()
            elif event.key == pygame.K_r:
                state.reset_level()
            elif event.key == pygame.K_ESCAPE:
                pygame.event.set_grab(False)
                pygame.mouse.set_visible(True)

        elif event.type == pygame.MOUSEMOTION:
            x, y = event.rel
            camera.yaw += x * camera.sensitivity
            camera.pitch -= y * camera.sensitivity
            camera.pitch = max(-89, min(89, camera.pitch))

    def update(self, camera, state, dt):
        keys = pygame.key.get_pressed()
        forward = (
            math.sin(math.radians(camera.yaw)),
            0,
            math.cos(math.radians(camera.yaw))
        )
        right = (
            math.cos(math.radians(camera.yaw)),
            0,
            -math.sin(math.radians(camera.yaw))
        )

        move_x = move_z = 0.0
        if keys[pygame.K_w]:
            move_x += forward[0]
            move_z += forward[2]
        if keys[pygame.K_s]:
            move_x -= forward[0]
            move_z -= forward[2]
        if keys[pygame.K_a]:
            move_x -= right[0]
            move_z -= right[2]
        if keys[pygame.K_d]:
            move_x += right[0]
            move_z += right[2]

        speed = camera.move_speed * dt
        camera.move(move_x * speed, 0, move_z * speed)
