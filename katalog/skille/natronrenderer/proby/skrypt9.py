def createInstance(app, group):
    app.outputFormat.set("square_512")

    const = app.createNode("net.sf.openfx.ConstantPlugin")
    const.getParam("color").set(0.1, 0.6, 0.9, 1.0)
    const.getParam("extent").set("project")

    blur = app.createNode("net.sf.cimg.CImgBlur")
    blur.connectInput(0, const)
    blur.getParam("size").set(6.0, 6.0)

    w = app.createNode("fr.inria.openfx.WriteFFmpeg")
    w.connectInput(0, blur)
    w.getParam("filename").set("/danaco/nexus/skille-robocze/natronrenderer/proby/out9/test.mp4")
    w.getParam("format").set("mp4")
    w.getParam("codec").set("libx264")
