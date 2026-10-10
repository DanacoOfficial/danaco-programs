def createInstance(app, group):
    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.2, 0.8, 0.3, 1.0)
    const.getParam("size").set(64.0, 64.0)

    w = app.createNode("fr.inria.openfx.WriteOIIO")
    w.connectInput(0, const)
    w.getParam("filename").set("/danaco/nexus/skille-robocze/natronrenderer/proby/out12/klatka_####.png")
