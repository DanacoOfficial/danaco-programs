import moderngl
try:
    ctx = moderngl.create_standalone_context(backend='egl')
    print("OK egl:", ctx.info.get("GL_VERSION"), ctx.info.get("GL_RENDERER"))
except Exception as e:
    print("BLAD:", type(e).__name__, e)
