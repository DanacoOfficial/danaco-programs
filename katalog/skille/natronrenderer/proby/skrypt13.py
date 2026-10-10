def createInstance(app, group):
    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.2, 0.8, 0.3, 1.0)
    const.getParam("size").set(64.0, 64.0)

    w1 = app.createNode("fr.inria.openfx.WriteOIIO")
    w1.connectInput(0, const)
    w1.getParam("filename").set("/danaco/nexus/skille-robocze/natronrenderer/proby/out13/a_####.png")

    blur = app.createNode("net.sf.cimg.CImgBlur")
    blur.connectInput(0, const)
    blur.getParam("size").set(5.0, 5.0)

    w2 = app.createNode("fr.inria.openfx.WriteOIIO")
    w2.connectInput(0, blur)
    w2.getParam("filename").set("/danaco/nexus/skille-robocze/natronrenderer/proby/out13/b_####.png")
