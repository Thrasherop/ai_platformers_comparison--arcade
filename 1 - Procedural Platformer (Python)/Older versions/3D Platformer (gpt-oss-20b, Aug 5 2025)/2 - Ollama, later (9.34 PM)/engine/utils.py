import numpy as np
import ctypes
from OpenGL.GL import *
from PIL import Image

def load_shader(vertex_path: str, fragment_path: str):
    """Compile & link a vertex+fragment shader pair from file paths."""
    with open(vertex_path, "r") as f:
        vertex_src = f.read()
    with open(fragment_path, "r") as f:
        fragment_src = f.read()
    return _compile_shader(vertex_src, fragment_src)

def load_shader_from_source(vertex_src: str, fragment_src: str):
    """Compile & link a vertex+fragment shader pair from source strings."""
    return _compile_shader(vertex_src, fragment_src)

def _compile_shader(vertex_src: str, fragment_src: str):
    vertex_shader = glCreateShader(GL_VERTEX_SHADER)
    glShaderSource(vertex_shader, vertex_src)
    glCompileShader(vertex_shader)
    _check_compile_errors(vertex_shader, "VERTEX")

    fragment_shader = glCreateShader(GL_FRAGMENT_SHADER)
    glShaderSource(fragment_shader, fragment_src)
    glCompileShader(fragment_shader)
    _check_compile_errors(fragment_shader, "FRAGMENT")

    program = glCreateProgram()
    glAttachShader(program, vertex_shader)
    glAttachShader(program, fragment_shader)
    glLinkProgram(program)
    _check_compile_errors(program, "PROGRAM")

    glDeleteShader(vertex_shader)
    glDeleteShader(fragment_shader)
    return program

def _check_compile_errors(obj, obj_type):
    if obj_type != "PROGRAM":
        success = glGetShaderiv(obj, GL_COMPILE_STATUS)
        if not success:
            info_log = glGetShaderInfoLog(obj).decode()
            raise RuntimeError(f"Shader compilation error ({obj_type}):\n{info_log}")
    else:
        success = glGetProgramiv(obj, GL_LINK_STATUS)
        if not success:
            info_log = glGetProgramInfoLog(obj).decode()
            raise RuntimeError(f"Program linking error:\n{info_log}")

def load_texture(path: str, unit: int = 0):
    """Load an image as an OpenGL texture."""
    img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
    img_data = np.array(img.convert("RGBA"), dtype=np.uint8)

    texture = glGenTextures(1)
    glActiveTexture(GL_TEXTURE0 + unit)
    glBindTexture(GL_TEXTURE_2D, texture)

    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, img.width, img.height,
                 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)

    glGenerateMipmap(GL_TEXTURE_2D)

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

    return texture
