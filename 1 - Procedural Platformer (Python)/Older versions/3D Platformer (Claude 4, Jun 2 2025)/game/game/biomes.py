"""
Biome system for different level themes
"""

from OpenGL.GL import *

class Biome:
    def __init__(self, name, platform_color, fog_color, light_color, sky_colors):
        self.name = name
        self.platform_color = platform_color
        self.fog_color = fog_color
        self.light_color = light_color
        self.sky_colors = sky_colors  # [bottom_color, top_color]
        
    def setup_lighting(self):
        """Set up biome-specific lighting"""
        # Set light color
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [*self.light_color, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [self.light_color[0] * 0.3, 
                                          self.light_color[1] * 0.3, 
                                          self.light_color[2] * 0.3, 1.0])
        glLightfv(GL_LIGHT0, GL_POSITION, [5.0, 10.0, 5.0, 0.0])
        
        # Set fog
        glEnable(GL_FOG)
        glFogi(GL_FOG_MODE, GL_EXP)
        glFogfv(GL_FOG_COLOR, [*self.fog_color, 1.0])
        glFogf(GL_FOG_DENSITY, 0.02)
        
    def get_sky_colors(self):
        """Get sky gradient colors"""
        return self.sky_colors

# Define biomes
FOREST_BIOME = Biome(
    name="Forest",
    platform_color=(0.4, 0.3, 0.2),  # Brown
    fog_color=(0.6, 0.8, 0.6),        # Light green
    light_color=(0.9, 0.9, 0.7),      # Warm white
    sky_colors=[(0.4, 0.6, 0.8), (0.7, 0.85, 1.0)]  # Blue gradient
)

DESERT_BIOME = Biome(
    name="Desert",
    platform_color=(0.8, 0.7, 0.4),   # Sandy
    fog_color=(0.9, 0.8, 0.6),        # Sandy fog
    light_color=(1.0, 0.95, 0.8),     # Hot white
    sky_colors=[(0.9, 0.7, 0.5), (0.9, 0.85, 0.7)]  # Orange gradient
)

ICE_BIOME = Biome(
    name="Ice",
    platform_color=(0.7, 0.8, 0.9),   # Ice blue
    fog_color=(0.8, 0.9, 1.0),        # Cold fog
    light_color=(0.8, 0.9, 1.0),      # Cold white
    sky_colors=[(0.6, 0.7, 0.9), (0.8, 0.9, 1.0)]  # Cold blue gradient
)

LAVA_BIOME = Biome(
    name="Lava",
    platform_color=(0.3, 0.2, 0.2),   # Dark rock
    fog_color=(0.5, 0.2, 0.1),        # Red fog
    light_color=(1.0, 0.6, 0.3),      # Orange light
    sky_colors=[(0.6, 0.2, 0.1), (0.8, 0.4, 0.2)]  # Red gradient
)

CYBER_BIOME = Biome(
    name="Cyber",
    platform_color=(0.2, 0.2, 0.3),   # Dark metal
    fog_color=(0.1, 0.2, 0.3),        # Dark blue fog
    light_color=(0.5, 0.8, 1.0),      # Neon blue
    sky_colors=[(0.1, 0.1, 0.2), (0.2, 0.2, 0.4)]  # Dark gradient
)

def get_biome(level_num):
    """Get biome based on level number"""
    biomes = [FOREST_BIOME, DESERT_BIOME, ICE_BIOME, LAVA_BIOME, CYBER_BIOME]
    biome_index = (level_num - 1) // 5  # Change biome every 5 levels
    return biomes[min(biome_index, len(biomes) - 1)] 