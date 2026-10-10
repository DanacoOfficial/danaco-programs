// skill: glslviewer
// danaco-id: danaco-id-0565
// program: glslViewer
// plik: assets/gradient.frag
#ifdef GL_ES
precision highp float;
#endif
uniform vec2 u_resolution;
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
vec3 srgb2lin(vec3 c){ return pow(c, vec3(2.2)); }
vec3 lin2srgb(vec3 c){ return pow(c, vec3(1.0/2.2)); }
// OKLab (Björn Ottosson) — mieszanie w przestrzeni percepcyjnej
vec3 lin2oklab(vec3 c){
  float l = 0.4122214708*c.r + 0.5363325363*c.g + 0.0514459929*c.b;
  float m = 0.2119034982*c.r + 0.6806995451*c.g + 0.1073969566*c.b;
  float s = 0.0883024619*c.r + 0.2817188376*c.g + 0.6299787005*c.b;
  l = pow(l, 1.0/3.0); m = pow(m, 1.0/3.0); s = pow(s, 1.0/3.0);
  return vec3(0.2104542553*l + 0.7936177850*m - 0.0040720468*s,
              1.9779984951*l - 2.4285922050*m + 0.4505937099*s,
              0.0259040371*l + 0.7827717662*m - 0.8086757660*s);
}
vec3 oklab2lin(vec3 c){
  float l = c.x + 0.3963377774*c.y + 0.2158037573*c.z;
  float m = c.x - 0.1055613458*c.y - 0.0638541728*c.z;
  float s = c.x - 0.0894841775*c.y - 1.2914855480*c.z;
  l = l*l*l; m = m*m*m; s = s*s*s;
  return vec3( 4.0767416621*l - 3.3077115913*m + 0.2309699292*s,
              -1.2684380046*l + 2.6097574011*m - 0.3413193965*s,
              -0.0041960863*l - 0.7034186147*m + 1.7076147010*s);
}
void main(){
  vec2 st = gl_FragCoord.xy / u_resolution;
  vec3 a = vec3(0.04, 0.05, 0.10), b = vec3(0.10, 0.08, 0.22);   // kolory sRGB (ciemny granat → fiolet)
#ifdef OKLAB
  vec3 c = lin2srgb(oklab2lin(mix(lin2oklab(srgb2lin(a)), lin2oklab(srgb2lin(b)), st.x)));
#else
  vec3 c = mix(a, b, st.x);
#endif
#ifdef DITHER
  c += (hash(gl_FragCoord.xy) - 0.5) / 255.0;   // ±0,5 LSB szumu rozbija pasma
#endif
  gl_FragColor = vec4(c, 1.0);
}

// ---
// © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
// Skill `glslviewer` · danaco-id-0565 · plik `assets/gradient.frag`
