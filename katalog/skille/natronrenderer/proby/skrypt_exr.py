def createInstance(app, group):
    app.outputFormat.set("square_256")
    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.3, 0.5, 0.9, 1.0)
    const.getParam("extent").set("project")

    blur = app.createNode("net.sf.cimg.CImgBlur")
    blur.connectInput(0, const)
    blur.getParam("size").set(3.0, 3.0)

    w = app.createNode("fr.inria.openfx.WriteOIIO")
    w.connectInput(0, blur)
    w.getParam("filename").set("/danaco/nexus/skille-robocze/natronrenderer/proby/out14/wynik.exr")
