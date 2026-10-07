def createInstance(app, group):
    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.9, 0.2, 0.1, 1.0)
    const.getParam("size").set(320.0, 240.0)

    w = app.createNode("fr.inria.openfx.WriteOIIO")
    w.connectInput(0, const)
    out_path = "/danaco/nexus/skille-robocze/natronrenderer/proby/out5/test.png"
    w.getParam("filename").set(out_path)
