# Provides a tiny textured‑quad shader used by the HUD and the pause menu.
def create_quad_shader():
    vert_src = """
    #version 330 core
    layout(location = 0) in vec2 aPos;
    layout(location = 1) in vec2 aTex;
    uniform vec2 offset;
    uniform float scale;
    out vec2 TexCoord;
    void main()
    {
        vec2 pos = aPos * scale + offset;
        gl_Position = vec4(pos, 0.0, 1.0);
        TexCoord = aTex;
    }
    """
    frag_src = """
    #version 330 core
    out vec4 FragColor;
    in vec2 TexCoord;
    uniform sampler2D tex;
    void main()
    {
        FragColor = texture(tex, TexCoord);
    }
    """
    from engine.utils import load_shader_from_source
    return load_shader_from_source(vert_src, frag_src)
