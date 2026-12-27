import glfw
import glm

class Player:
    def __init__(self, camera):
        # ...existing code...
        self.camera = camera
        self.position = glm.vec3(0, 1, 0)
        self.velocity = glm.vec3(0, 0, 0)
        self.on_ground = False
        self.jumps = 0
        self.move_speed   = 5.0
        self.jump_velocity= 5.0
        self.gravity      = 9.81

    def update(self, delta, input_handler, camera):
        # build movement vector
        direction = glm.vec3(0,0,0)
        front = glm.normalize(glm.vec3(camera.front.x, 0, camera.front.z))
        right = glm.normalize(glm.cross(front, glm.vec3(0,1,0)))
        if input_handler.keys.get(glfw.KEY_W): direction += front
        if input_handler.keys.get(glfw.KEY_S): direction -= front
        if input_handler.keys.get(glfw.KEY_A): direction -= right
        if input_handler.keys.get(glfw.KEY_D): direction += right
        if glm.length(direction)>0:
            direction = glm.normalize(direction)
        self.velocity.x = direction.x * self.move_speed
        self.velocity.z = direction.z * self.move_speed

        # jump on edge
        if input_handler.keys.get(glfw.KEY_SPACE) and not input_handler.prev_keys.get(glfw.KEY_SPACE):
            if self.on_ground or self.jumps < 2:
                self.velocity.y = self.jump_velocity
                self.jumps += 1
                self.on_ground = False

        # gravity & integrate
        self.velocity.y -= self.gravity * delta
        self.position += self.velocity * delta

        # simple floor collision
        if self.position.y < 1.0:
            self.position.y = 1.0
            self.velocity.y = 0.0
            self.on_ground = True
            self.jumps = 0
        else:
            self.on_ground = False