// skill: glslviewer
// danaco-id: danaco-id-0565
// program: glslViewer
// plik: assets/fbm.frag
#ifdef GL_ES
precision highp float;
#endif
uniform vec2 u_resolution;
uniform float u_time;
float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float szum(vec2 p){ vec2 i = floor(p), f = fract(p); vec2 u = f*f*(3.0-2.0*f);
  return mix(mix(hash(i), hash(i+vec2(1,0)), u.x), mix(hash(i+vec2(0,1)), hash(i+vec2(1,1)), u.x), u.y); }
#ifndef OKTAWY
#define OKTAWY 6
#endif
float fbm(vec2 p){ float v = 0.0, a = 0.5; for (int i = 0; i < OKTAWY; i++){ v += a*szum(p); p *= 2.02; a *= 0.5; } return v; }
void main(){
  vec2 st = gl_FragCoord.xy / u_resolution.y;
  float n = fbm(st*3.0 + fbm(st*3.0 + u_time*0.1));      // zawinięcie dziedziny (domain warping)
  gl_FragColor = vec4(mix(vec3(0.05,0.07,0.20), vec3(0.49,0.36,1.0), n), 1.0);
}

// ---
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `glslviewer` · danaco-id-0565 · plik `assets/fbm.frag`
