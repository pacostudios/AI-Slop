// The "film" look: "film": {"samples": 8} at the top of a story. engine.js loads this file only then.
// Every picture is drawn several times at slightly different moments, with a slightly moved sun, and mixed: real motion blur, real soft shadows, smooth edges.
// Also: procedural noise and roughness on every surface, light inside the skin, contact shadows, a light-filled sky, dust in the air and light that hangs in the mist.
export default ({ THREE, renderer, scene, camera, sun, W, H, fps, set, exposure = 1 }) => {
const N = Math.max(1, Math.min(32, set.samples || 8)), SHUTTER = set.shutter ?? 0.15, on = (k) => (set[k] ?? 1), C = THREE.ShaderChunk, PI = Math.PI;
const NOISE = `float fh(vec3 p){ p=fract(p*.3183099+vec3(.71,.113,.419)); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float fn(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(fh(i),fh(i+vec3(1,0,0)),f.x),mix(fh(i+vec3(0,1,0)),fh(i+vec3(1,1,0)),f.x),f.y),mix(mix(fh(i+vec3(0,0,1)),fh(i+vec3(1,0,1)),f.x),mix(fh(i+vec3(0,1,1)),fh(i+vec3(1,1,1)),f.x),f.y),f.z); }\n`;
// ---- surfaces: noise in the material itself, so it moves with the thing it is on and never repeats ----
const P = THREE.ShaderLib.physical, swap = (s, a, b) => { if (!s.includes(a)) throw new Error('film look: missing ' + a); return s.replace(a, b); };
P.vertexShader = swap(swap(P.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vFilm;'), '#include <begin_vertex>', `#include <begin_vertex>
vFilm = position;
#ifdef USE_INSTANCING
vFilm += instanceMatrix[3].xyz * .37;
#endif`);
P.fragmentShader = swap(P.fragmentShader, '#include <common>', '#include <common>\nvarying vec3 vFilm; float filmBump;\n' + NOISE);
P.fragmentShader = swap(P.fragmentShader, '#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
{ float w = length(fwidth(vFilm)), a = fn(vFilm*.8+7.), b = fn(vFilm*7.), c = fn(vFilm*31.), kb = clamp(1.4-w*9.,0.,1.), kc = clamp(1.4-w*36.,0.,1.);
#ifdef FILM_SKIN
  float k = ${(0.45 * on('noise')).toFixed(3)}; diffuseColor.rgb *= 1. + vec3(.05,-.02,-.03)*(a-.5)*k*2.; filmBump = c*kc*.0016*k;
#else
  float k = ${(1 * on('noise')).toFixed(3)}; diffuseColor.rgb *= 1. + ((a-.5)*.2 + (b-.5)*.1*kb + (c-.5)*.09*kc)*k; filmBump = (b*kb*.0034 + c*kc*.0026)*k;
#endif
  roughnessFactor = clamp(roughnessFactor + ((a-.5)*.34 + (b-.5)*.3*kb + (c-.5)*.22*kc)*k, .07, 1.); }`);
P.fragmentShader = swap(P.fragmentShader, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>
{ vec3 q = -vViewPosition, X = dFdx(q), Y = dFdy(q), r1 = cross(Y,normal), r2 = cross(normal,X); float det = dot(X,r1)*faceDirection; vec3 g = sign(det)*(dFdx(filmBump)*r1+dFdy(filmBump)*r2); normal = normalize(max(abs(det),1e-7)*normal - g); }`);
P.fragmentShader = swap(P.fragmentShader, '#include <lights_fragment_end>', `#include <lights_fragment_end>
#ifdef FILM_SKIN
{ // light goes into the skin and comes out red a little further on
  const vec3 blood = vec3(1.,.27,.14); vec3 s = vec3(0.); float edge = pow(1.-saturate(dot(geometryNormal,geometryViewDir)),2.5);
  #if NUM_DIR_LIGHTS > 0
  for (int i=0;i<NUM_DIR_LIGHTS;i++){ vec3 l = directionalLights[i].direction; float d = dot(geometryNormal,l); s += directionalLights[i].color*blood*(max(0.,smoothstep(-.5,.45,d)*.62-saturate(d))*.55 + pow(saturate(dot(geometryViewDir,-l)),2.)*edge*.7); }
  #endif
  #if NUM_POINT_LIGHTS > 0
  { IncidentLight q; for (int i=0;i<NUM_POINT_LIGHTS;i++){ getPointLightInfo(pointLights[i],geometryPosition,q); float d = dot(geometryNormal,q.direction); s += q.color*blood*max(0.,smoothstep(-.6,.5,d)*.62-saturate(d))*.5; } }
  #endif
  reflectedLight.directDiffuse += s*BRDF_Lambert(material.diffuseColor)*${(1 * on('skin')).toFixed(3)};
}
#endif`);
// colours that were painted straight on the picture (sky, flames, eyes) must come out of the film curve unchanged
C.tonemapping_fragment = `#if defined( TONE_MAPPING )
	gl_FragColor.rgb = toneMapping( gl_FragColor.rgb );
#elif defined( FILM_RAW )
{ vec3 c = max(gl_FragColor.rgb,vec3(0.)); float over = max(1.,max(c.r,max(c.g,c.b))); c = min(c/over,vec3(.93));
  vec3 y = clamp(inverse(mat3(vec3(1.60475,-.10208,-.00327),vec3(-.53108,1.10813,-.07276),vec3(-.07367,-.00605,1.07602)))*c,0.,.96);
  vec3 A = 1.-.983729*y, B = .0245786-.432951*y, D = .000090537+.238081*y, v = (-B+sqrt(B*B+4.*A*D))/(2.*A);
  gl_FragColor.rgb = max(inverse(mat3(vec3(.59719,.07600,.02840),vec3(.35458,.90834,.13383),vec3(.04823,.01566,.83777)))*v*.6,0.)*over; }
#endif`;
// ---- the sky: made here, with real brightness, so it also lights the scene ----
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), flat = new THREE.Scene().add(quad), eye = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false;
const pass = (frag, uniforms, o = {}) => new THREE.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: frag, ...o });
const run = (m, to, clear = true) => { quad.material = m; const a = renderer.autoClear; renderer.autoClear = clear; renderer.setRenderTarget(to); renderer.render(flat, eye); renderer.setRenderTarget(null); renderer.autoClear = a; };
const skyRT = new THREE.WebGLRenderTarget(4096, 2048, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); skyRT.texture.wrapS = THREE.RepeatWrapping; skyRT.texture.anisotropy = 8;
const heaven = ({ dome, room }) => {
  run(pass(NOISE + `varying vec2 v; float fbm(vec3 p){ float a=.5,s=0.; for(int i=0;i<7;i++){ s+=a*fn(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=.5; } return s; }
  void main(){ float T=(1.-v.y)*3.14159265, F=v.x*6.2831853; vec3 d=vec3(-cos(F)*sin(T),cos(T),sin(F)*sin(T)); float e=max(d.y,0.);
    vec3 c=mix(vec3(1.,.36,.13),vec3(.56,.14,.24),smoothstep(0.,.13,e)); c=mix(c,vec3(.13,.075,.34),smoothstep(.08,.3,e)); c=mix(c,vec3(.022,.034,.2),smoothstep(.24,.6,e)); c=mix(c,vec3(.006,.012,.07),smoothstep(.55,1.,e));
    vec3 m=normalize(vec3(24.,82.,-140.)); float k=max(dot(d,m),0.); 
    vec3 g=floor(d*170.), f=fract(d*170.)-.5; float st=step(.9972,fh(g+3.))*smoothstep(.34,.0,length(f))*(.3+1.6*fh(g+9.)); c+=st*vec3(.9,.92,1.)*smoothstep(.12,.4,e);
    c+=vec3(.5,.58,1.)*(pow(k,700.)*.5+pow(k,60.)*.10+pow(k,9.)*.035);
    vec3 q=vec3(d.x,0.,d.z)/(d.y+.16)*1.25; float n=fbm(q+vec3(4.,1.,2.)+fbm(q*1.6)*.8), n2=fbm(q+m*.22+vec3(4.,1.,2.)+fbm(q*1.6+m*.2)*.8), cl=smoothstep(.47,.74,n)*smoothstep(.0,.1,d.y);
    float lit=clamp((n-n2)*4.+.45,0.,1.); vec3 cc=mix(vec3(.05,.045,.15),mix(vec3(.85,.3,.2),vec3(.2,.2,.42),smoothstep(.05,.42,e)),lit); cc+=vec3(.55,.6,.95)*pow(k,14.)*lit*.7;
    c=mix(c,cc,cl*.82); if(d.y<0.) c=mix(vec3(.5,.18,.14),vec3(.05,.03,.06),smoothstep(0.,-.25,d.y)); gl_FragColor=vec4(c,1.); }`, {}), skyRT);
  dome.material.map = skyRT.texture; dome.material.needsUpdate = true;
  room.children[0].material = new THREE.MeshBasicMaterial({ map: skyRT.texture, color: new THREE.Color(1.5, 1.5, 1.5), side: THREE.BackSide }); const g = new THREE.PMREMGenerator(renderer); scene.environment = g.fromScene(room, 0.02).texture; g.dispose();
};
// ---- dust that floats in the light ----
const n = 420, dust = new THREE.Points(new THREE.BufferGeometry(), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, eye: { value: new THREE.Vector3() }, h: { value: H }, k: { value: on('dust') } },
  vertexShader: `uniform float t,h; uniform vec3 eye; attribute vec4 s; varying float a; varying vec3 c; void main(){ vec3 box=vec3(34.,15.,34.), p=position*box+vec3(sin(t*.31+s.x*6.3)*.8+t*.35,sin(t*.23+s.y*6.3)*.6+t*.12*(s.z-.3),cos(t*.27+s.w*6.3)*.8); vec3 o=eye-box*.5; p.xz=mod(p.xz-o.xz,box.xz)+o.xz; p.y=mod(p.y,box.y)+.2; vec4 q=viewMatrix*vec4(p,1.); float d=-q.z; gl_Position=projectionMatrix*q; gl_PointSize=clamp((.035+.05*s.z)*h*projectionMatrix[1][1]*.5/d,1.,h*.012); a=smoothstep(2.5,6.,d)*smoothstep(26.,14.,d)*(.45+.55*sin(t*(.8+s.w)+s.x*20.)); c=mix(vec3(1.,.72,.42),vec3(.62,.75,1.),step(.6,s.y)); }`,
  fragmentShader: 'uniform float k; varying float a; varying vec3 c; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(c,max(0.,a)*smoothstep(1.,.1,d)*.42*k); }' })); let q0 = 7; const rnd = () => (q0 = q0 * 16807 % 2147483647) / 2147483647;
dust.geometry.setAttribute('position', new THREE.Float32BufferAttribute(Array.from({ length: n * 3 }, rnd), 3)); dust.geometry.setAttribute('s', new THREE.Float32BufferAttribute(Array.from({ length: n * 4 }, rnd), 4)); dust.frustumCulled = false; dust.renderOrder = 5; scene.add(dust);
// ---- one drawing: contact shadows, mist and light in the air ----
const target = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(W, H, THREE.UnsignedIntType) }), sum = new THREE.WebGLRenderTarget(W, H, { type: THREE.FloatType, depthBuffer: false });
renderer.getContext().getExtension('EXT_float_blend'); const L = 8, U = { c: { value: target.texture }, z: { value: target.depthTexture }, sm: { value: null }, sM: { value: new THREE.Matrix4() }, sc: { value: new THREE.Color() }, iv: { value: new THREE.Matrix4() }, pj: { value: camera.projectionMatrix }, eye: { value: new THREE.Vector3() }, px: { value: new THREE.Vector2(1 / W, 1 / H) }, i: { value: 0 }, t: { value: 0 }, w: { value: 1 / N }, moon: { value: new THREE.Vector3() }, air: { value: 1 },
  lp: { value: Array.from({ length: L }, () => new THREE.Vector4()) }, lc: { value: Array.from({ length: L }, () => new THREE.Vector3()) } };
const post = pass('#include <packing>\n' + NOISE + `varying vec2 v; uniform sampler2D c,z,sm; uniform mat4 sM,iv,pj; uniform vec3 sc,eye,moon; uniform vec2 px; uniform float i,t,w,air; uniform vec4 lp[${L}]; uniform vec3 lc[${L}];
vec3 at(vec2 u){ float d=texture2D(z,u).r; vec4 p=inverse(pj)*vec4(vec3(u,d)*2.-1.,1.); return p.xyz/p.w; }
void main(){ vec3 col=texture2D(c,v).rgb; float d=texture2D(z,v).r; vec3 p=at(v); vec2 f=gl_FragCoord.xy+5.588238*i; float r=fract(52.9829189*fract(dot(f,vec2(.06711056,.00583715)))), r2=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453+i*.61803399);
  if(d<.9999){ // contact shadows: how much of the space around this point is filled
    vec3 a=at(v+vec2(px.x,0.))-p,b=p-at(v-vec2(px.x,0.)),g=at(v+vec2(0.,px.y))-p,h=p-at(v-vec2(0.,px.y)),nn=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(g.z)<abs(h.z)?g:h)); float R=1.25,sr=min(R*pj[1][1]*.5/-p.z,.16),o=0.; const int M=14;
    for(int k=0;k<M;k++){ float q=(float(k)+r)/float(M),an=(float(k)*2.39996+r2*6.2831853); vec2 u=v+vec2(cos(an)*px.x/px.y,sin(an))*sr*q; vec3 s=at(u)-p; float l=dot(s,s); o+=max(0.,dot(s,nn)-.0022*-p.z-.032)/(l+.06)*smoothstep(R*R,R*R*.2,l); }
    o=clamp(1.-o*2.3/float(M)*${on('ao').toFixed(2)},.18,1.); float shine=max(col.r,max(col.g,col.b)); col*=mix(pow(vec3(o),vec3(.86,1.,1.06)),vec3(1.),smoothstep(.9,2.2,shine)); }
  vec3 wp=(iv*vec4(p,1.)).xyz, dr=wp-eye; float T=min(length(dr),70.); dr=normalize(dr); vec3 add=vec3(0.);
  for(int k=0;k<${L};k++){ if(lp[k].w<=0.) continue; vec3 q=eye-lp[k].xyz; float b=dot(dr,q),s=1./sqrt(max(dot(q,q)-b*b,.12)); add+=lc[k]*s*(atan((T+b)*s)-atan(b*s)); } // light hanging around every lamp and flame
  float mist=0.,sh=0.; const int S=9; for(int k=0;k<S;k++){ vec3 q=eye+dr*T*(float(k)+r)/float(S); float m=(.35+1.3*fn(q*vec3(.16,.3,.16)+vec3(t*.22,0.,t*.09)))*exp(-max(q.y,0.)*.11); mist+=m; vec4 s=sM*vec4(q,1.); s.xyz/=s.w; float open=1.; if(all(greaterThan(s.xy,vec2(0.)))&&all(lessThan(s.xy,vec2(1.)))&&s.z<1.) open=step(s.z-.0015,unpackRGBAToDepth(texture2D(sm,s.xy))); sh+=m*open; }
  mist*=T/float(S); sh*=T/float(S); add*=.4+mist/max(T,1.)*.9; add+=sc*sh*.00055;
  if(moon.z>0.){ float g=0.; vec2 m=moon.xy; for(int k=0;k<18;k++){ vec2 u=mix(v,m,(float(k)+r)/18.*.85); if(u.x>0.&&u.x<1.&&u.y>0.&&u.y<1.&&texture2D(z,u).r>.9999) g+=smoothstep(.25,1.2,dot(texture2D(c,u).rgb,vec3(.33))); } add+=vec3(.55,.68,1.)*g/18.*moon.z*exp(-length((v-m)*vec2(1.,px.x/px.y))*1.6)*.7; } // beams from the moon past roofs and leaves
  gl_FragColor=vec4((min(col,vec3(24.))+add*air)*w,1.); }`, U, { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
const last = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { s: { value: sum.texture }, t: { value: 0 } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `varying vec2 v; uniform sampler2D s; uniform float t; void main(){ gl_FragColor=vec4(texture2D(s,v).rgb,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor.rgb += (fract(sin(dot(gl_FragCoord.xy+floor(t*30.)*vec2(17.3,9.1),vec2(12.9898,78.233)))*43758.5453)-.5)*${(0.016 * on('grain')).toFixed(4)}; }` });
let lights = [], first = true; const v3 = new THREE.Vector3(), seen = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
return { N, target, heaven,
  // which moment to draw for drawing k of a picture; never across a cut
  when: (t, k, end) => Math.min(t + (k / N) * SHUTTER / fps, Math.max(t, end - 1e-4)),
  ready: (cast) => { scene.traverse((o) => { if (o.isPointLight) lights.push(o); for (const m of [].concat(o.material || [])) if (m.toneMapped === false && !m.isShaderMaterial && m.blending !== THREE.AdditiveBlending) { m.defines = { ...m.defines, FILM_RAW: '' }; m.needsUpdate = true; } });
    for (const ch of Object.values(cast)) { const sk = new THREE.Color(ch.skin); ch.root.traverse((o) => { const m = o.material; if (!m?.isMeshStandardMaterial) return; const same = Math.abs(m.color.r - sk.r) + Math.abs(m.color.g - sk.g) + Math.abs(m.color.b - sk.b) < 0.004; if ((same || m === ch.face) && !ch.c.mosquito) { m.defines = { ...m.defines, FILM_SKIN: '' }; m.needsUpdate = true; } }); } },
  before: (k, t) => { const a = k * 2.39996, r = Math.sqrt((k + 0.5) / N) * 1.9 * on('soft'), x = Math.cos(a) * r, y = Math.sin(a) * r; sun.position.x += x * 0.8 - y * 0.3; sun.position.y += y * 0.8; sun.position.z += -x * 0.6 - y * 0.4;
    camera.setViewOffset(W, H, ((k * 0.7549) % 1) - 0.5, ((k * 0.5698) % 1) - 0.5, W, H); dust.material.uniforms.t.value = t; dust.material.uniforms.eye.value.copy(camera.position); if (first) { renderer.setRenderTarget(sum); renderer.setClearColor(0, 0); renderer.clear(); renderer.setRenderTarget(null); first = false; } },
  add: (k, t, sky, dim = 1) => { U.i.value = k; U.t.value = t; U.air.value = dim * on('air'); U.eye.value.copy(camera.position); U.iv.value.copy(camera.matrixWorld); U.sm.value = sun.shadow.map.texture; U.sM.value.copy(sun.shadow.matrix); U.sc.value.copy(sun.color).multiplyScalar(sun.intensity);
    const best = lights.filter((l) => l.intensity > 0.5 && seen(l)).map((l) => { l.getWorldPosition(v3); return { l, p: v3.clone(), s: l.intensity / (20 + v3.distanceToSquared(camera.position)) }; }).sort((a, b) => b.s - a.s); for (let i = 0; i < L; i++) { const b = best[i]; if (b) { U.lp.value[i].set(b.p.x, b.p.y, b.p.z, 1); U.lc.value[i].set(b.l.color.r, b.l.color.g, b.l.color.b).multiplyScalar(b.l.intensity * 0.0005); } else U.lp.value[i].w = 0; }
    v3.set(sky.position.x + 24, 82, sky.position.z - 140).project(camera); U.moon.value.set(v3.x * 0.5 + 0.5, v3.y * 0.5 + 0.5, v3.z < 1 && sky.visible ? Math.max(0, 1 - Math.max(0, Math.max(Math.abs(v3.x), Math.abs(v3.y)) - 1) * 1.6) : 0); run(post, sum, false); camera.clearViewOffset(); },
  finish: (t) => { last.uniforms.t.value = t; run(last, null); first = true; } };
};
