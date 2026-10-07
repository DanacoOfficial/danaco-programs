#ifdef GL_ES
precision mediump float;
#endif
uniform vec2 u_resolution;
uniform float u_time;
#define OKRES 4.0
void main(){
  vec2 st = gl_FragCoord.xy / u_resolution;
  float a = 6.2831853 * fract(u_time / OKRES);          // faza 0..2π powtarza się co OKRES s
  float v = 0.5 + 0.5 * sin(st.x * 6.2831853 * 2.0 + a);
  gl_FragColor = vec4(mix(vec3(0.05,0.07,0.20), vec3(0.49,0.36,1.0), v), 1.0);
}
