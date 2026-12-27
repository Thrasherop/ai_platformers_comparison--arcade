import glm
import random

class LevelGenerator:
    def __init__(self):
        # ...existing code...
        pass

    def generate(self, count=20):
        platforms = []
        z = 0.0
        # start
        platforms.append({'pos':glm.vec3(0,0,0), 'size':glm.vec3(10,1,10)})
        for i in range(count):
            w, h, d = 4.0, 1.0, 4.0
            x = random.uniform(-3.0, 3.0)
            z += random.uniform(5.0, 10.0)
            y = random.uniform(1.0, 4.0)
            platforms.append({'pos':glm.vec3(x,y,z), 'size':glm.vec3(w,h,d)})
        # exit
        platforms.append({'pos':glm.vec3(0,0,z+10.0), 'size':glm.vec3(10,1,10)})
        return platforms