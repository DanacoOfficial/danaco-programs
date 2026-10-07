function listuj(grupa, prefix) {
  for (var i = 0; i < grupa.layers.length; i++) {
    var l = grupa.layers[i];
    app.echoToOE(prefix + l.name + " :: " + l.typename + (l.kind ? (" kind="+l.kind) : ""));
    if (l.typename === "LayerSet") listuj(l, prefix + "  ");
  }
}
listuj(app.activeDocument, "");
