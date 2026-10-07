import moderngl
try:
    ctx = moderngl.create_standalone_context()
    print("OK standalone context:", ctx.info.get("GL_VERSION"))
except Exception as e:
    print("BLAD:", type(e).__name__, e)
