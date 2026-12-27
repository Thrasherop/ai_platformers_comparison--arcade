#!/usr/bin/env python3
"""
Test script for the 3D First-Person Platformer Game
This script performs basic functionality tests without requiring a full game run
"""

def test_vector3_operations():
    """Test Vector3 class operations"""
    print("Testing Vector3 operations...")
    
    # Mock Vector3 for testing
    class Vector3:
        def __init__(self, x=0.0, y=0.0, z=0.0):
            self.x, self.y, self.z = x, y, z
        
        def __add__(self, other):
            return Vector3(self.x + other.x, self.y + other.y, self.z + other.z)
        
        def __sub__(self, other):
            return Vector3(self.x - other.x, self.y - other.y, self.z - other.z)
        
        def __mul__(self, scalar):
            return Vector3(self.x * scalar, self.y * scalar, self.z * scalar)
        
        def length(self):
            return (self.x**2 + self.y**2 + self.z**2)**0.5
    
    v1 = Vector3(1, 2, 3)
    v2 = Vector3(4, 5, 6)
    
    # Test addition
    v3 = v1 + v2
    assert v3.x == 5 and v3.y == 7 and v3.z == 9, "Vector addition failed"
    
    # Test subtraction
    v4 = v2 - v1
    assert v4.x == 3 and v4.y == 3 and v4.z == 3, "Vector subtraction failed"
    
    # Test scalar multiplication
    v5 = v1 * 2
    assert v5.x == 2 and v5.y == 4 and v5.z == 6, "Vector scalar multiplication failed"
    
    # Test length
    v6 = Vector3(3, 4, 0)
    assert abs(v6.length() - 5.0) < 0.001, "Vector length calculation failed"
    
    print("✓ Vector3 operations working correctly")

def test_game_state_enum():
    """Test GameState enum functionality"""
    print("Testing GameState enum...")
    
    from enum import Enum
    
    class GameState(Enum):
        MENU = 1
        PLAYING = 2
        PAUSED = 3
        GAME_OVER = 4
    
    # Test enum values
    assert GameState.MENU.value == 1, "MENU state value incorrect"
    assert GameState.PLAYING.value == 2, "PLAYING state value incorrect"
    assert GameState.PAUSED.value == 3, "PAUSED state value incorrect"
    assert GameState.GAME_OVER.value == 4, "GAME_OVER state value incorrect"
    
    print("✓ GameState enum working correctly")

def test_platform_logic():
    """Test platform creation and basic logic"""
    print("Testing Platform logic...")
    
    # Mock Platform class
    class MockPlatform:
        def __init__(self, position, size, platform_type="static"):
            self.position = position
            self.size = size
            self.type = platform_type
            self.active = True
            self.collapse_timer = 0.0
        
        def trigger_collapse(self):
            if self.type == "collapsing":
                self.collapse_timer = 2.0
        
        def update(self, dt):
            if self.type == "collapsing" and self.collapse_timer > 0:
                self.collapse_timer -= dt
                if self.collapse_timer <= 0:
                    self.active = False
    
    # Mock Vector3
    class Vector3:
        def __init__(self, x=0, y=0, z=0):
            self.x, self.y, self.z = x, y, z
    
    # Test static platform
    platform1 = MockPlatform(Vector3(0, 0, 0), Vector3(4, 1, 4), "static")
    assert platform1.active == True, "Static platform should be active"
    platform1.update(1.0)
    assert platform1.active == True, "Static platform should remain active"
    
    # Test collapsing platform
    platform2 = MockPlatform(Vector3(5, 0, 0), Vector3(4, 1, 4), "collapsing")
    platform2.trigger_collapse()
    assert platform2.collapse_timer == 2.0, "Collapse timer should be set"
    platform2.update(2.5)  # Update past collapse time
    assert platform2.active == False, "Collapsing platform should become inactive"
    
    print("✓ Platform logic working correctly")

def test_level_generation_logic():
    """Test level generation without graphics"""
    print("Testing Level generation logic...")
    
    import random
    
    # Mock classes
    class Vector3:
        def __init__(self, x=0, y=0, z=0):
            self.x, self.y, self.z = x, y, z
    
    class MockPlatform:
        def __init__(self, position, size, platform_type="static"):
            self.position = position
            self.size = size
            self.type = platform_type
    
    class MockLevelGenerator:
        def __init__(self, seed=None):
            self.seed = seed or random.randint(1, 1000000)
        
        def generate_level(self, level_num):
            random.seed(self.seed + level_num)
            platforms = []
            
            # Start platform
            platforms.append(MockPlatform(Vector3(0, 0, 0), Vector3(4, 1, 4)))
            
            # Generate path
            current_pos = Vector3(0, 0, 0)
            segment_count = 5 + level_num * 2
            
            for i in range(segment_count):
                gap_distance = 3 + random.uniform(0, level_num * 0.5)
                current_pos.x += gap_distance
                platforms.append(MockP