/* cinema-webgl.js v6.0 — Free Deterministic WebGL 2.5D Depth-Parallax, Sobel Metallic Relighting & Anamorphic Bloom */
(function () {
  const CW = 1920, CH = 1080;
  let canvas = null, gl = null, prog = null, locs = null, ready = false;
  const texCache = new Map();

  const VS = `
    attribute vec2 aPos;
    varying vec2 vUv;
    void main() {
      vUv = aPos * 0.5 + 0.5;
      vUv.y = 1.0 - vUv.y;
      gl_Position = vec4(aPos, 0.0, 1.0);
    }
  `;

  const FS = `
    precision mediump float;
    uniform sampler2D uTex;
    uniform vec2 uTexel;
    uniform float uTime;
    uniform float uParallax;
    uniform float uVoice;
    uniform vec3 uLightCol;
    uniform float uBloom;
    uniform float uGrain;
    varying vec2 vUv;

    float luma(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

    float estDepth(vec2 uv) {
      float c0 = luma(texture2D(uTex, uv).rgb);
      float c1 = luma(texture2D(uTex, clamp(uv + vec2(uTexel.x * 26.0, 0.0), 0.0, 1.0)).rgb);
      float c2 = luma(texture2D(uTex, clamp(uv - vec2(uTexel.x * 26.0, 0.0), 0.0, 1.0)).rgb);
      float c3 = luma(texture2D(uTex, clamp(uv + vec2(0.0, uTexel.y * 26.0), 0.0, 1.0)).rgb);
      float c4 = luma(texture2D(uTex, clamp(uv - vec2(0.0, uTexel.y * 26.0), 0.0, 1.0)).rgb);
      float c5 = luma(texture2D(uTex, clamp(uv + vec2(uTexel.x * 52.0, uTexel.y * 32.0), 0.0, 1.0)).rgb);
      float c6 = luma(texture2D(uTex, clamp(uv - vec2(uTexel.x * 52.0, uTexel.y * 32.0), 0.0, 1.0)).rgb);
      float smoothL = (c0 + c1 + c2 + c3 + c4 + c5 + c6) / 7.0;
      vec2 d = (uv - 0.5) * vec2(1.15, 1.0);
      float radial = 1.0 - smoothstep(0.05, 0.70, length(d));
      return clamp(smoothL * 0.55 + radial * 0.52 * smoothstep(0.02, 0.12, smoothL), 0.0, 1.0);
    }

    float hash12(vec2 p) {
      vec3 p3 = fract(vec3(p.xyx) * 0.1031);
      p3 += dot(p3, p3.yzx + 33.33);
      return fract((p3.x + p3.y) * p3.z);
    }

    void main() {
      // 1. Silky 2.5D Virtual Camera Orbit Parallax (Coherent Macro Depth)
      float depth = estDepth(vUv);
      vec2 orbit = vec2(sin(uTime * 0.52) * 0.0085, cos(uTime * 0.39) * 0.0055) * uParallax;
      vec2 pUv = vUv + orbit * (depth - 0.28);

      // Keep out-of-bounds pure studio black
      if (pUv.x < 0.002 || pUv.x > 0.998 || pUv.y < 0.002 || pUv.y > 0.998) {
        gl_FragColor = vec4(0.0, 0.0, 0.0, 1.0);
        return;
      }

      // 2. Native-Sharp Unsharp Mask (Eliminates 1344->1920 Upscale Softness, Zero Chromatic Smear)
      vec3 base = texture2D(uTex, pUv).rgb;
      vec3 b1 = texture2D(uTex, clamp(pUv + vec2(uTexel.x * 1.1, 0.0), 0.0, 1.0)).rgb;
      vec3 b2 = texture2D(uTex, clamp(pUv - vec2(uTexel.x * 1.1, 0.0), 0.0, 1.0)).rgb;
      vec3 b3 = texture2D(uTex, clamp(pUv + vec2(0.0, uTexel.y * 1.1), 0.0, 1.0)).rgb;
      vec3 b4 = texture2D(uTex, clamp(pUv - vec2(0.0, uTexel.y * 1.1), 0.0, 1.0)).rgb;
      vec3 blur4 = (b1 + b2 + b3 + b4) * 0.25;
      base = clamp(base + (base - blur4) * 0.48, 0.0, 1.0);
      float baseL = luma(base);

      // Pure black studio void stays 100% pure black
      float fgMask = smoothstep(0.025, 0.14, baseL);

      // 3. Smooth Wide-Kernel Bevel Normal + Moving Studio Softbox Glint
      float tx = uTexel.x * 5.0, ty = uTexel.y * 5.0;
      float lL = luma(texture2D(uTex, clamp(pUv + vec2(-tx, 0.0), 0.0, 1.0)).rgb);
      float lR = luma(texture2D(uTex, clamp(pUv + vec2( tx, 0.0), 0.0, 1.0)).rgb);
      float lU = luma(texture2D(uTex, clamp(pUv + vec2(0.0, -ty), 0.0, 1.0)).rgb);
      float lD = luma(texture2D(uTex, clamp(pUv + vec2(0.0,  ty), 0.0, 1.0)).rgb);
      vec3 N = normalize(vec3((lL - lR) * 1.35, (lU - lD) * 1.35, 0.92));

      vec3 lightPos = vec3(sin(uTime * 0.65) * 0.90, cos(uTime * 0.42) * 0.40 + 0.22, 0.95);
      vec3 L = normalize(lightPos - vec3((pUv - 0.5) * 1.3, 0.0));
      vec3 H = normalize(L + vec3(0.0, 0.0, 1.0));
      float spec = pow(max(dot(N, H), 0.0), 14.0);
      float edge = smoothstep(0.08, 0.42, length(vec2(lL - lR, lU - lD)));
      float voiceBoost = 1.0 + uVoice * 0.32;

      // Silky overhead studio softbox sheen sweeping across brushed metal
      float sweepPos = fract(uTime * 0.11) * 2.2 - 0.6;
      float sweepBand = exp(-pow((pUv.x * 0.82 + pUv.y * 0.26 - sweepPos) * 3.0, 2.0));
      vec3 relight = uLightCol * (spec * 0.18 * (0.5 + baseL) + (0.14 * baseL + edge * 0.22) * sweepBand) * fgMask * voiceBoost;

      // 4. Anamorphic Horizontal Highlight Bloom
      vec3 h1 = texture2D(uTex, clamp(pUv + vec2(uTexel.x * 5.0, 0.0), 0.0, 1.0)).rgb;
      vec3 h2 = texture2D(uTex, clamp(pUv - vec2(uTexel.x * 5.0, 0.0), 0.0, 1.0)).rgb;
      vec3 h3 = texture2D(uTex, clamp(pUv + vec2(uTexel.x * 11.0, 0.0), 0.0, 1.0)).rgb;
      vec3 h4 = texture2D(uTex, clamp(pUv - vec2(uTexel.x * 11.0, 0.0), 0.0, 1.0)).rgb;
      vec3 hi = max(vec3(0.0), (h1 + h2 + h3 + h4) * 0.25 - vec3(0.52));
      vec3 bloomCol = hi * uBloom * (1.0 + uVoice * 0.22);

      // 5. Ultra-Fine 35mm Cinema Grain (foreground only, zero black lift)
      float gNoise = (hash12(pUv * vec2(1920.0, 1080.0) + floor(uTime * 30.0) * 1.37) - 0.5) * uGrain * 0.35 * fgMask;

      // 6. Seamless outer border feather (prevents hard Sobel/box seams when framing off-center)
      float edgeFade = smoothstep(0.0, 0.03, vUv.x) * smoothstep(1.0, 0.97, vUv.x)
                     * smoothstep(0.0, 0.03, vUv.y) * smoothstep(1.0, 0.97, vUv.y);
      vec3 finalCol = clamp(base + relight + bloomCol + vec3(gNoise), 0.0, 1.0) * edgeFade;
      gl_FragColor = vec4(finalCol, 1.0);
    }
  `;

  function init() {
    if (canvas) return ready;
    canvas = document.createElement("canvas");
    canvas.width = CW; canvas.height = CH;
    gl = canvas.getContext("webgl", { alpha: false, antialias: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
    if (!gl) return false;
    function compile(type, src) {
      const sh = gl.createShader(type);
      gl.shaderSource(sh, src); gl.compileShader(sh);
      return gl.getShaderParameter(sh, gl.COMPILE_STATUS) ? sh : null;
    }
    const vs = compile(gl.VERTEX_SHADER, VS), fs = compile(gl.FRAGMENT_SHADER, FS);
    if (!vs || !fs) return false;
    prog = gl.createProgram();
    gl.attachShader(prog, vs); gl.attachShader(prog, fs); gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return false;

    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const aPos = gl.getAttribLocation(prog, "aPos");
    gl.enableVertexAttribArray(aPos);
    gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);

    locs = {
      uTex: gl.getUniformLocation(prog, "uTex"),
      uTexel: gl.getUniformLocation(prog, "uTexel"),
      uTime: gl.getUniformLocation(prog, "uTime"),
      uParallax: gl.getUniformLocation(prog, "uParallax"),
      uVoice: gl.getUniformLocation(prog, "uVoice"),
      uLightCol: gl.getUniformLocation(prog, "uLightCol"),
      uBloom: gl.getUniformLocation(prog, "uBloom"),
      uGrain: gl.getUniformLocation(prog, "uGrain"),
    };
    gl.viewport(0, 0, CW, CH);
    ready = true;
    return true;
  }

  function getTexture(im) {
    const key = im.currentSrc || im.src;
    let entry = texCache.get(key);
    if (entry) return entry;
    const tex = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, tex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im);
    entry = { tex, w: im.naturalWidth, h: im.naturalHeight };
    texCache.set(key, entry);
    return entry;
  }

  function hexToRgb(hex) {
    if (!hex || hex[0] !== "#") return [1.0, 0.84, 0.56];
    const v = parseInt(hex.slice(1), 16);
    return [((v >> 16) & 255) / 255, ((v >> 8) & 255) / 255, (v & 255) / 255];
  }

  function renderPhoto(im, t, opts) {
    if (!im || !im.complete || !im.naturalWidth) return null;
    if (!init()) return null;
    const o = opts || {};
    const entry = getTexture(im);
    gl.useProgram(prog);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, entry.tex);
    gl.uniform1i(locs.uTex, 0);
    gl.uniform2f(locs.uTexel, 1 / Math.max(1, entry.w), 1 / Math.max(1, entry.h));
    gl.uniform1f(locs.uTime, t || 0);
    gl.uniform1f(locs.uParallax, o.parallax !== undefined ? o.parallax : 1.0);
    gl.uniform1f(locs.uVoice, o.voiceEnergy || 0);
    const lc = hexToRgb(o.lightColor || "#F7D9A0");
    gl.uniform3f(locs.uLightCol, lc[0], lc[1], lc[2]);
    gl.uniform1f(locs.uBloom, o.bloom !== undefined ? o.bloom : 0.42);
    gl.uniform1f(locs.uGrain, o.grain !== undefined ? o.grain : 0.022);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    return canvas;
  }

  window.CINEMA_FX = { renderPhoto, isReady: () => init() };
})();
