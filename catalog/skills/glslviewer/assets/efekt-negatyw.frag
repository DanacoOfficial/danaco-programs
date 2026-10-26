// skill: glslviewer · danaco-id: danaco-id-0565 · program: glslViewer · plik: assets/efekt-negatyw.frag
#ifdef GL_ES
precision mediump float;
#endif
uniform sampler2D u_tex0;
uniform vec2 u_resolution;
void main(){
  vec2 st = gl_FragCoord.xy / u_resolution;
  vec3 c = texture2D(u_tex0, st).rgb;
  gl_FragColor = vec4(1.0 - c, 1.0);
}
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
