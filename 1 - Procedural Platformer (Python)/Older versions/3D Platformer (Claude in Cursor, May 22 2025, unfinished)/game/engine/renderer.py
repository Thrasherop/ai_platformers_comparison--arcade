"""
OpenGL Renderer for 3D and 2D graphics
"""

import pygame
from OpenGL.GL import *
from OpenGL.GLU import *
import glm
import numpy as np
from pathlib import Path

class Renderer:
    def __init__(self, width, height):
        """Initialize the renderer"""
        self.width = width
        self.height = height
        
        # Set up OpenGL
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_CULL_FACE)
        glCullFace(GL_BACK)
        glClearColor(0.5, 0.7, 1.0, 1.0)  # Sky blue background
        
        # Set viewport
        glViewport(0, 0, width, height)
        
        # Projection matrix
        self.projection_matrix = glm.perspective(
            glm.radians(60.0), width / height, 0.1, 1000.0
        )
        
        # Initialize shader program
        self.shader_program = self.create_basic_shader()
        
    def create_basic_shader(self):
        """Create a basic shader program"""
        vertex_shader = """
        #version 330 core
        layout(location = 0) in vec3 position;
        layout(location = 1) in vec3 color;
        layout(location = 2) in vec3 normal;
        
        uniform mat4 model;
        uniform mat4 view;
        uniform mat4 projection;
        
        out vec3 fragColor;
        out vec3 fragNormal;
        out vec3 fragPos;
        
        void main() {
            gl_Position = projection * view * model * vec4(position, 1.0);
            fragColor = color;
            fragNormal = mat3(transpose(inverse(model))) * normal;
            fragPos = vec3(model * vec4(position, 1.0));
        }
        """
        
        fragment_shader = """
        #version 330 core
        in vec3 fragColor;
        in vec3 fragNormal;
        in vec3 fragPos;
        
        uniform vec3 lightPos;
        uniform vec3 lightColor;
        uniform vec3 viewPos;
        
        out vec4 outColor;
        
        void main() {
            // Ambient
            float ambientStrength = 0.3;
            vec3 ambient = ambientStrength * lightColor;
            
            // Diffuse
            vec3 norm = normalize(fragNormal);
            vec3 lightDir = normalize(lightPos - fragPos);
            float diff = max(dot(norm, lightDir), 0.0);
            vec3 diffuse = diff * lightColor;
            
            // Specular
            float specularStrength = 0.5;
            vec3 viewDir = normalize(viewPos - fragPos);
            vec3 reflectDir = reflect(-lightDir, norm);
            float spec = pow(max(dot(viewDir, reflectDir), 0.0), 32);
            vec3 specular = specularStrength * spec * lightColor;
            
            vec3 result = (ambient + diffuse + specular) * fragColor;
            outColor = vec4(result, 1.0);
        }
        """
        
        # Compile shaders
        vs = glCreateShader(GL_VERTEX_SHADER)
        glShaderSource(vs, vertex_shader)
        glCompileShader(vs)
        
        fs = glCreateShader(GL_FRAGMENT_SHADER)
        glShaderSource(fs, fragment_shader)
        glCompileShader(fs)
        
        # Create program
        program = glCreateProgram()
        glAttachShader(program, vs)
        glAttachShader(program, fs)
        glLinkProgram(program)
        
        # Clean up
        glDeleteShader(vs)
        glDeleteShader(fs)
        
        return program
        
    def begin_3d(self, camera):
        """Begin 3D rendering"""
        glEnable(GL_DEPTH_TEST)
        glUseProgram(self.shader_program)
        
        # Set view and projection matrices
        view_loc = glGetUniformLocation(self.shader_program, "view")
        proj_loc = glGetUniformLocation(self.shader_program, "projection")
        
        view_matrix = camera.get_view_matrix()
        glUniformMatrix4fv(view_loc, 1, GL_FALSE, glm.value_ptr(view_matrix))
        glUniformMatrix4fv(proj_loc, 1, GL_FALSE, glm.value_ptr(self.projection_matrix))
        
        # Set light uniforms
        light_pos_loc = glGetUniformLocation(self.shader_program, "lightPos")
        light_color_loc = glGetUniformLocation(self.shader_program, "lightColor")
        view_pos_loc = glGetUniformLocation(self.shader_program, "viewPos")
        
        glUniform3fv(light_pos_loc, 1, glm.value_ptr(glm.vec3(10, 20, 10)))
        glUniform3fv(light_color_loc, 1, glm.value_ptr(glm.vec3(1, 1, 1)))
        glUniform3fv(view_pos_loc, 1, glm.value_ptr(camera.position))
        
    def end_3d(self):
        """End 3D rendering"""
        glUseProgram(0)
        
    def begin_2d(self):
        """Begin 2D rendering"""
        glDisable(GL_DEPTH_TEST)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()
        
    def end_2d(self):
        """End 2D rendering"""
        glEnable(GL_DEPTH_TEST)
        
    def draw_cube(self, position, size, color):
        """Draw a simple cube"""
        model_matrix = glm.translate(glm.mat4(1.0), position)
        model_matrix = glm.scale(model_matrix, size)
        
        model_loc = glGetUniformLocation(self.shader_program, "model")
        glUniformMatrix4fv(model_loc, 1, GL_FALSE, glm.value_ptr(model_matrix))
        
        # Define cube vertices
        vertices = np.array([
            # Front face
            -0.5, -0.5,  0.5,  *color,  0,  0,  1,
             0.5, -0.5,  0.5,  *color,  0,  0,  1,
             0.5,  0.5,  0.5,  *color,  0,  0,  1,
            -0.5,  0.5,  0.5,  *color,  0,  0,  1,
            # Back face
            -0.5, -0.5, -0.5,  *color,  0,  0, -1,
             0.5, -0.5, -0.5,  *color,  0,  0, -1,
             0.5,  0.5, -0.5,  *color,  0,  0, -1,
            -0.5,  0.5, -0.5,  *color,  0,  0, -1,
            # Top face
            -0.5,  0.5,  0.5,  *color,  0,  1,  0,
             0.5,  0.5,  0.5,  *color,  0,  1,  0,
             0.5,  0.5, -0.5,  *color,  0,  1,  0,
            -0.5,  0.5, -0.5,  *color,  0,  1,  0,
            # Bottom face
            -0.5, -0.5,  0.5,  *color,  0, -1,  0,
             0.5, -0.5,  0.5,  *color,  0, -1,  0,
             0.5, -0.5, -0.5,  *color,  0, -1,  0,
            -0.5, -0.5, -0.5,  *color,  0, -1,  0,
            # Right face
             0.5, -0.5,  0.5,  *color,  1,  0,  0,
             0.5, -0.5, -0.5,  *color,  1,  0,  0,
             0.5,  0.5, -0.5,  *color,  1,  0,  0,
             0.5,  0.5,  0.5,  *color,  1,  0,  0,
            # Left face
            -0.5, -0.5,  0.5,  *color, -1,  0,  0,
            -0.5, -0.5, -0.5,  *color, -1,  0,  0,
            -0.5,  0.5, -0.5,  *color, -1,  0,  0,
            -0.5,  0.5,  0.5,  *color, -1,  0,  0,
        ], dtype=np.float32)
        
        indices = np.array([
            0, 1, 2, 2, 3, 0,        # Front
            4, 5, 6, 6, 7, 4,        # Back
            8, 9, 10, 10, 11, 8,     # Top
            12, 13, 14, 14, 15, 12,  # Bottom
            16, 17, 18, 18, 19, 16,  # Right
            20, 21, 22, 22, 23, 20,  # Left
        ], dtype=np.uint32)
        
        # Create VAO, VBO, EBO
        vao = glGenVertexArrays(1)
        vbo = glGenBuffers(1)
        ebo = glGenBuffers(1)
        
        glBindVertexArray(vao)
        
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
        
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.nbytes, indices, GL_STATIC_DRAW)
        
        # Position attribute
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 7 * 4, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        
        # Color attribute
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 7 * 4, ctypes.c_void_p(3 * 4))
        glEnableVertexAttribArray(1)
        
        # Normal attribute
        glVertexAttribPointer(2, 3, GL_FLOAT, GL_FALSE, 7 * 4, ctypes.c_void_p(6 * 4))
        glEnableVertexAttribArray(2)
        
        # Draw
        glDrawElements(GL_TRIANGLES, len(indices), GL_UNSIGNED_INT, None)
        
        # Clean up
        glBindVertexArray(0)
        glDeleteVertexArrays(1, [vao])
        glDeleteBuffers(1, [vbo])
        glDeleteBuffers(1, [ebo])
        
    def draw_text(self, text, x, y, size=24, color=(1, 1, 1)):
        """Draw 2D text"""
        font = pygame.font.Font(None, size)
        text_surface = font.render(text, True, tuple(int(c * 255) for c in color))
        text_data = pygame.image.tostring(text_surface, "RGBA", True)
        
        glRasterPos2f(x, y)
        glDrawPixels(text_surface.get_width(), text_surface.get_height(), 
                    GL_RGBA, GL_UNSIGNED_BYTE, text_data)
                    
    def draw_rect(self, x, y, width, height, color):
        """Draw a 2D rectangle"""
        glColor3f(*color)
        glBegin(GL_QUADS)
        glVertex2f(x, y)
        glVertex2f(x + width, y)
        glVertex2f(x + width, y + height)
        glVertex2f(x, y + height)
        glEnd()
        glColor3f(1, 1, 1) 