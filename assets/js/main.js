(() => {
  const root = document.documentElement;
  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.nav-toggle');
  // WebGL sem placa de vídeo (SwiftShader/llvmpipe: robôs de teste e máquinas sem aceleração)
  // trava a CPU; nesses casos os efeitos em WebGL ficam desligados e a imagem segue como fundo CSS.
  const softGL = (gl) => {
    if (!gl) return true;
    const ext = gl.getExtension('WEBGL_debug_renderer_info');
    const r = ext ? String(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)) : '';
    return /swiftshader|llvmpipe|softpipe|software/i.test(r);
  };

  // Header fica preto (com logo) depois que o usuário rola a página
  const onScroll = () => header && header.classList.toggle('is-solid', window.scrollY > 40);   // linktree não tem header
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  // Menu mobile
  const setMenu = (open) => {
    if (!toggle) return;                                   // páginas sem menu (landing pages)
    root.classList.toggle('nav-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Fechar menu' : 'Abrir menu');
  };
  if (toggle) toggle.addEventListener('click', () => setMenu(!root.classList.contains('nav-open')));
  document.querySelectorAll('#menu a').forEach((a) => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setMenu(false); });

  // Parallax da imagem do hero (desktop e celular; desligado se o usuário pediu menos movimento)
  const heroBg = document.querySelector('.hero__bg');
  const parallaxMQ = window.matchMedia('(prefers-reduced-motion: no-preference)');
  let ticking = false;
  const updateParallax = () => {
    ticking = false;
    if (!parallaxMQ.matches) { heroBg.style.transform = ''; return; }
    const y = window.scrollY;
    if (y > window.innerHeight * 1.2) return; // hero fora da tela
    heroBg.style.transform = `translate3d(0, ${y * 0.4}px, 0)`;
  };
  if (heroBg) {
    window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(updateParallax); } }, { passive: true });
    parallaxMQ.addEventListener('change', updateParallax);
    updateParallax();
  }

  // Hero: blur radial (zoom blur) que acompanha o mouse. Os rastros saem do centro
  // da figura, na mesma direção do borrão da foto; aparece onde o mouse passa
  // (mais forte quanto mais rápido) e some aos poucos. Só com mouse (hover) e sem
  // "menos movimento". A imagem do CSS continua por baixo; o canvas só pinta o borrão.
  // Tablet e celular (sem mouse): o borrão passeia sozinho pela imagem, em trajetos aleatórios.
  const heroSec = document.querySelector('.hero');
  if (heroBg && heroSec && parallaxMQ.matches) {
    const auto = !window.matchMedia('(hover: hover) and (pointer: fine) and (min-width: 821px)').matches;
    const cv = document.createElement('canvas');
    cv.className = 'hero__blur';
    const gl = cv.getContext('webgl', { premultipliedAlpha: true, alpha: true, antialias: false });
    const img = new Image();
    if (!softGL(gl)) img.src = getComputedStyle(heroBg).backgroundImage.slice(5, -2);
    img.onload = () => {
      heroBg.appendChild(cv);
      const vs = 'attribute vec2 p; varying vec2 v; void main(){ v = p * .5 + .5; v.y = 1. - v.y; gl_Position = vec4(p, 0., 1.); }';
      const fs = `precision mediump float;
        varying vec2 v; uniform sampler2D img, mask; uniform vec2 scale, off, center;
        float h(vec2 q){ return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
        void main(){
          float m = texture2D(mask, v).r;
          m = smoothstep(.02, 1., m); m *= m;                   // borda bem suave, sem degrau
          if (m < .002) { gl_FragColor = vec4(0.); return; }
          vec2 uv = v * scale + off;                      // tela -> imagem (cover)
          vec2 d = uv - center;                           // direção radial a partir do centro
          float amt = .34 * m;                            // comprimento do rastro
          float j = h(gl_FragCoord.xy);
          vec3 c = vec3(0.);
          for (int i = 0; i < 24; i++) {
            float t = (float(i) + j) / 24.;
            c += texture2D(img, center + d * (1. - amt * t)).rgb;
          }
          c /= 24.;
          float a = clamp(m * 1.1, 0., 1.);
          gl_FragColor = vec4(c * a, a);
        }`;
      const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; };
      const pr = gl.createProgram();
      gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs));
      gl.linkProgram(pr); gl.useProgram(pr);
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      const loc = gl.getAttribLocation(pr, 'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
      const tex = (unit) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; };
      tex(0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
      tex(1);
      gl.uniform1i(gl.getUniformLocation(pr, 'img'), 0); gl.uniform1i(gl.getUniformLocation(pr, 'mask'), 1);
      gl.uniform2f(gl.getUniformLocation(pr, 'center'), .5, .4);   // centro da figura na foto
      const uScale = gl.getUniformLocation(pr, 'scale'), uOff = gl.getUniformLocation(pr, 'off');

      // Máscara em baixa resolução: pinceladas suaves onde o mouse passa, que vão apagando
      const mk = document.createElement('canvas'); const mc = mk.getContext('2d');
      let W = 0, H = 0;
      const resize = () => {
        W = heroBg.clientWidth; H = heroBg.clientHeight;
        const dpr = Math.min(window.devicePixelRatio || 1, auto ? 1 : 1.5);
        cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); gl.viewport(0, 0, cv.width, cv.height);
        mk.width = 200; mk.height = Math.max(1, Math.round(200 * H / W));
        mc.fillStyle = '#000'; mc.fillRect(0, 0, mk.width, mk.height);
        // background-size: cover; background-position: center
        const s = Math.max(W / img.width, H / img.height);
        const sx = W / (img.width * s), sy = H / (img.height * s);
        gl.uniform2f(uScale, sx, sy); gl.uniform2f(uOff, (1 - sx) / 2, (1 - sy) / 2);
      };
      resize(); window.addEventListener('resize', resize);

      let last = null, raf = 0;
      const stamp = (x, y, r, a) => {
        const g = mc.createRadialGradient(x, y, 0, x, y, r);
        g.addColorStop(0, `rgba(255,255,255,${a})`); g.addColorStop(.35, `rgba(255,255,255,${a * .7})`); g.addColorStop(.7, `rgba(255,255,255,${a * .22})`); g.addColorStop(1, 'rgba(255,255,255,0)');   // queda tipo gaussiana
        mc.fillStyle = g; mc.beginPath(); mc.arc(x, y, r, 0, 6.2832); mc.fill();
      };
      // Apaga em passos de tempo fixos (igual em 60 ou 144 Hz): ~3 s até sumir
      const FADE_STEP = 40, FADE_MS = 6000;
      let lastFade = 0, lastMove = 0, visible = true, prevT = 0;
      // Trajeto automático: um ponto que muda de rumo suavemente rumo a alvos sorteados
      const wander = { x: 0, y: 0, vx: 0, vy: 0, tx: 0, ty: 0 };
      const pick = () => { wander.tx = mk.width * (.12 + Math.random() * .76); wander.ty = mk.height * (.12 + Math.random() * .76); };
      const step = (dt) => {
        const dx = wander.tx - wander.x, dy = wander.ty - wander.y, d = Math.hypot(dx, dy);
        if (d < 12) pick();
        const k = Math.min(1, dt / 16.7);
        wander.vx += (dx / (d || 1) * .2 - wander.vx * .035) * k;
        wander.vy += (dy / (d || 1) * .2 - wander.vy * .035) * k;
        const ox = wander.x, oy = wander.y;
        wander.x += wander.vx * k; wander.y += wander.vy * k;
        const dist = Math.hypot(wander.x - ox, wander.y - oy);
        const n = Math.max(1, Math.ceil(dist / 3));
        const a = Math.min(.6, dist * .09);
        for (let i = 1; i <= n; i++) stamp(ox + (wander.x - ox) * i / n, oy + (wander.y - oy) * i / n, 62, a / Math.sqrt(n) * 2.3);
      };
      const frame = (now) => {
        if (auto) { step(prevT ? Math.min(now - prevT, 50) : 16.7); prevT = now; }
        if (now - lastFade >= FADE_STEP) {
          lastFade = now;
          mc.fillStyle = 'rgba(0,0,0,.022)'; mc.fillRect(0, 0, mk.width, mk.height);
        }
        gl.activeTexture(gl.TEXTURE1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, mk);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        if (auto ? visible : now - lastMove < FADE_MS) raf = requestAnimationFrame(frame);
        else { raf = 0; mc.fillStyle = '#000'; mc.fillRect(0, 0, mk.width, mk.height); gl.clear(gl.COLOR_BUFFER_BIT); }
      };
      if (auto) {
        wander.x = mk.width * Math.random(); wander.y = mk.height * (.2 + Math.random() * .6); pick();
        // só anima com o hero na tela e a aba visível
        const go = () => { if (visible && !document.hidden && !raf) { prevT = 0; raf = requestAnimationFrame(frame); } };
        new IntersectionObserver((en) => { visible = en[0].isIntersecting; go(); }).observe(heroSec);
        document.addEventListener('visibilitychange', go);
        go();
      } else heroSec.addEventListener('pointermove', (e) => {
        const r = heroBg.getBoundingClientRect();
        const k = mk.width / W;
        const x = (e.clientX - r.left) * k, y = (e.clientY - r.top) * k;
        if (last) {
          const dx = x - last.x, dy = y - last.y, dist = Math.hypot(dx, dy);
          const a = Math.min(.7, dist * .07);                  // mais rápido = mais borrão
          const n = Math.max(1, Math.ceil(dist / 3));
          for (let i = 1; i <= n; i++) stamp(last.x + dx * i / n, last.y + dy * i / n, 32, a / Math.sqrt(n) * 2);
          lastMove = performance.now();
          if (!raf) raf = requestAnimationFrame(frame);
        }
        last = { x, y };
      });
      if (!auto) heroSec.addEventListener('pointerleave', () => { last = null; });
    };
  }

  // Desktop: um toque na roda do mouse no hero leva direto à 2ª seção (e volta).
  // Do manifesto para baixo a rolagem é normal.
  const snapMQ = window.matchMedia('(min-width: 821px)');
  const reduceMQ = window.matchMedia('(prefers-reduced-motion: reduce)');
  const manifesto = document.querySelector('.manifesto');
  let animating = false, locked = false, unlockTimer;

  // Posição que deixa o manifesto logo abaixo do header
  const manifestoTop = () => Math.round(manifesto.getBoundingClientRect().top + window.scrollY - header.offsetHeight);
  // Libera a próxima rolagem só depois que a roda/trackpad parar (ignora a inércia)
  const release = () => { clearTimeout(unlockTimer); unlockTimer = setTimeout(() => { locked = false; }, 220); };

  const animateTo = (target) => {
    const start = window.scrollY, dist = target - start;
    if (Math.abs(dist) < 2) return false;
    if (reduceMQ.matches) { window.scrollTo(0, target); release(); return true; }
    const dur = 900, t0 = performance.now();
    const ease = (t) => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
    animating = true;
    root.style.scrollBehavior = 'auto';
    const step = (now) => {
      const p = Math.min(1, (now - t0) / dur);
      window.scrollTo(0, start + dist * ease(p));
      if (p < 1) requestAnimationFrame(step);
      else { animating = false; root.style.scrollBehavior = ''; release(); }
    };
    requestAnimationFrame(step);
    return true;
  };

  const go = (dir, e) => {
    if (!manifesto || !snapMQ.matches || root.classList.contains('nav-open')) return;
    if (locked) { e.preventDefault(); if (!animating) release(); return; }
    const y = window.scrollY, t1 = manifestoTop();
    let target = null;
    if (dir > 0 && y < t1 - 4) target = t1;          // no hero, descendo
    if (dir < 0 && y > 4 && y <= t1 + 4) target = 0;  // no início do manifesto, subindo
    if (target === null) return;
    e.preventDefault();
    locked = true;
    if (!animateTo(target)) release();
  };

  window.addEventListener('wheel', (e) => {
    if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || Math.abs(e.deltaY) < 1) return;
    go(e.deltaY > 0 ? 1 : -1, e);
  }, { passive: false });

  window.addEventListener('keydown', (e) => {
    const el = document.activeElement;
    if (e.altKey || e.ctrlKey || e.metaKey || (el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName)))) return;
    const down = ['ArrowDown', 'PageDown'].includes(e.key) || (e.key === ' ' && !e.shiftKey);
    const up = ['ArrowUp', 'PageUp'].includes(e.key) || (e.key === ' ' && e.shiftKey);
    if (down || up) go(down ? 1 : -1, e);
  });

  // “FUNCIONA.” e “SOBE A RÉGUA”: letras trocam de peso e itálico o tempo todo
  document.querySelectorAll('.morph').forEach((morph) => {
    if (reduceMQ.matches) return;
    const word = morph.textContent;
    morph.textContent = '';
    // leitor de tela lê a palavra inteira; as letras animadas ficam escondidas dele
    const sr = document.createElement('span');
    sr.className = 'visually-hidden';
    sr.textContent = word;
    morph.append(sr);
    const letters = [...word].map((ch) => {
      const span = document.createElement('span');
      span.textContent = ch;
      span.setAttribute('aria-hidden', 'true');
      span.className = 'w-light';
      morph.append(span);
      return span;
    });
    const weights = ['w-light', 'w-reg', 'w-bold', 'w-black'];
    const pick = (arr) => arr[Math.floor(Math.random() * arr.length)];
    const setStyle = (el, w, upright) => { el.className = w + (upright ? ' is-upright' : ''); };
    let tick = 0, timer = null;

    const step = () => {
      tick++;
      if (tick % 14 === 0) {
        // De tempos em tempos a palavra inteira “se alinha” num mesmo estilo
        const w = pick(weights), up = Math.random() < .5;
        letters.forEach((l) => setStyle(l, w, up));
      } else if (tick % 14 > 3) {
        // No resto do tempo, algumas letras mudam por vez (mais letras em frases maiores)
        const n = 1 + Math.floor(Math.random() * Math.max(3, letters.length / 3));
        for (let i = 0; i < n; i++) setStyle(pick(letters), pick(weights), Math.random() < .4);
      }
    };
    const start = () => { if (!timer) timer = setInterval(step, 150); };
    const stop = () => { clearInterval(timer); timer = null; };
    // Só anima enquanto a palavra está na tela
    if ('IntersectionObserver' in window) {
      new IntersectionObserver(([e]) => (e.isIntersecting ? start() : stop())).observe(morph);
    } else start();
  });

  // Imagem de “Experiência sobe a régua” (sem parallax). bgGeom() diz onde a imagem
  // está desenhada dentro da camada, conforme o background-size/position do CSS
  // (no desktop: largura total, alinhada embaixo; no celular: “cover”).
  const expSec = document.querySelector('.experience');
  const expBg = expSec && expSec.querySelector('.experience__bg');
  const bgGeom = () => {
    const W = expBg.offsetWidth, H = expBg.offsetHeight, cs = getComputedStyle(expBg);
    const s = cs.backgroundSize.startsWith('100%') ? W / 1920 : Math.max(W / 1920, H / 1080);
    const dw = 1920 * s, dh = 1080 * s;
    const px = (parseFloat(cs.backgroundPositionX) || 50) / 100, py = (parseFloat(cs.backgroundPositionY) || 50) / 100;
    return { ox: (W - dw) * px, oy: (H - dh) * py, dw, dh, s };
  };

  // Partículas que “saem” da imagem de Experiência perto do mouse (desktop com mouse).
  // Lê os pixels da própria imagem: só nasce partícula onde há poeira/terreno,
  // com o tom de cinza daquele ponto.
  const pCanvas = expSec && expSec.querySelector('.experience__particles');
  const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
  if (pCanvas && expBg && finePointer.matches && !reduceMQ.matches) {
    const ctx = pCanvas.getContext('2d');
    const IMG_W = 1920, IMG_H = 1080, SW = 480, SH = 270;   // amostra em 1/4 da resolução
    let pixels = null;
    const img = new Image();
    img.src = getComputedStyle(expBg).backgroundImage.slice(5, -2).replace(/^"|"$/g, '');
    img.onload = () => {
      const c = document.createElement('canvas'); c.width = SW; c.height = SH;
      const cx = c.getContext('2d'); cx.drawImage(img, 0, 0, SW, SH);
      try { pixels = cx.getImageData(0, 0, SW, SH).data; } catch (e) { pixels = null; }
    };

    let W = 0, H = 0, dpr = 1;
    const resize = () => {
      const r = expSec.getBoundingClientRect();
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      W = r.width; H = r.height;
      pCanvas.width = Math.round(W * dpr); pCanvas.height = Math.round(H * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    };
    resize();
    window.addEventListener('resize', resize);

    // Converte um ponto da seção no pixel correspondente da imagem (background “cover”)
    const sample = (x, y) => {
      if (!pixels) return null;
      const sec = expSec.getBoundingClientRect(), bg = expBg.getBoundingClientRect(), g = bgGeom();
      const ix = (x + sec.left - bg.left - g.ox) / g.s;
      const iy = (y + sec.top - bg.top - g.oy) / g.s;
      if (ix < 0 || iy < 0 || ix >= IMG_W || iy >= IMG_H) return null;
      const i = ((Math.floor(iy * SH / IMG_H) * SW) + Math.floor(ix * SW / IMG_W)) * 4;
      return pixels[i + 3] > 40 ? { l: (pixels[i] + pixels[i + 1] + pixels[i + 2]) / 3, a: pixels[i + 3] / 255 } : null;
    };

    const parts = [];
    let mouse = null, last = null, running = false;
    const spawn = (n) => {
      for (let k = 0; k < n * 3 && parts.length < 900; k++) {   // várias tentativas: só vale onde há imagem
        const ang = Math.random() * Math.PI * 2, rad = Math.sqrt(Math.random()) * 110;
        const x = mouse.x + Math.cos(ang) * rad, y = mouse.y + Math.sin(ang) * rad;
        const px = sample(x, y);
        if (!px) continue;
        const shade = Math.min(255, 150 + px.l * 1.2);         // clareia para destacar no preto
        const away = .4 + Math.random() * 1.2;
        parts.push({
          x, y,
          vx: Math.cos(ang) * away + .35 + Math.random() * .4,  // se afasta do mouse + vento para a direita
          vy: Math.sin(ang) * away - (.5 + Math.random() * 1.1), // e sobe
          r: 1 + Math.random() * 2,
          life: 0, max: 80 + Math.random() * 110,
          c: `${shade | 0},${shade | 0},${shade | 0}`, a: .75 + px.a * .25,
        });
      }
    };
    const frame = () => {
      ctx.clearRect(0, 0, W, H);
      if (mouse) {
        const speed = last ? Math.hypot(mouse.x - last.x, mouse.y - last.y) : 0;
        spawn(Math.min(40, 4 + speed * .9));                     // mais partículas quanto mais rápido o mouse
        last = { ...mouse };
      }
      for (let i = parts.length - 1; i >= 0; i--) {
        const p = parts[i];
        p.life++; p.x += p.vx; p.y += p.vy;
        p.vx *= .985; p.vy = p.vy * .985 - .012;                  // desacelera e continua subindo devagar
        p.vx += (Math.random() - .5) * .08;                       // leve turbulência
        const t = p.life / p.max;
        if (t >= 1) { parts.splice(i, 1); continue; }
        ctx.globalAlpha = p.a * (t < .15 ? t / .15 : 1 - (t - .15) / .85);
        ctx.fillStyle = `rgb(${p.c})`;
        ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2); ctx.fill();
      }
      ctx.globalAlpha = 1;
      if (mouse || parts.length) requestAnimationFrame(frame); else running = false;
    };
    const start = () => { if (!running) { running = true; requestAnimationFrame(frame); } };
    expSec.addEventListener('mousemove', (e) => {
      const r = expSec.getBoundingClientRect();
      mouse = { x: e.clientX - r.left, y: e.clientY - r.top };
      start();
    });
    expSec.addEventListener('mouseleave', () => { mouse = null; last = null; });
  }

  // Parallax da imagem de Experiência: a imagem anda 20% mais devagar que a página.
  // Referência: seção encaixada na tela (topo em 0) = imagem na posição original.
  // Como a seção tem 100vh, as bordas que se abrem ficam sempre fora da tela.
  if (expBg && !reduceMQ.matches) {
    let pendingExp = false;
    const moveExp = () => {
      pendingExp = false;
      const r = expSec.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < -100 || r.top > vh + 100) return;
      const y = Math.max(-vh, Math.min(vh, -r.top * 0.2));
      expBg.style.transform = `translate3d(0, ${y.toFixed(1)}px, 0)`;
    };
    const onExpScroll = () => { if (!pendingExp) { pendingExp = true; requestAnimationFrame(moveExp); } };
    window.addEventListener('scroll', onExpScroll, { passive: true });
    window.addEventListener('resize', onExpScroll);
    moveExp();
  }

  // “Buraco negro”: a imagem de Experiência é desenhada em WebGL e se deforma em volta
  // do mouse (puxa e torce para o centro, com o miolo escurecido). Só desktop com mouse;
  // sem WebGL a imagem continua como fundo CSS normal.
  if (expBg && finePointer.matches && !reduceMQ.matches) {
    const cv = document.createElement('canvas');
    cv.className = 'experience__warp';
    const gl = cv.getContext('webgl', { premultipliedAlpha: true, alpha: true });
    const src = getComputedStyle(expBg).backgroundImage.slice(5, -2).replace(/^"|"$/g, '');
    if (!softGL(gl) && src) {
      const vs = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
      const fs = `precision mediump float;
        uniform sampler2D t; uniform vec2 res, mouse, off, size; uniform float dpr, k, R;
        void main(){
          vec2 p = vec2(gl_FragCoord.x, res.y - gl_FragCoord.y) / dpr;
          vec2 d = p - mouse; float r = length(d);
          float f = k * pow(max(0., 1. - r / R), 2.);          // força: máxima no centro, 0 na borda
          float ang = f * 1.3;                                   // torção
          vec2 dr = vec2(d.x * cos(ang) - d.y * sin(ang), d.x * sin(ang) + d.y * cos(ang));
          vec2 q = mouse + dr * (1. + f * 1.6);                  // puxa a imagem para dentro
          vec2 uv = (q - off) / size;
          vec4 c = (uv.x < 0. || uv.y < 0. || uv.x > 1. || uv.y > 1.) ? vec4(0.) : texture2D(t, uv);
          c.rgb *= mix(1., smoothstep(0., R * .42, r), k * .9);  // miolo escuro
          gl_FragColor = c;
        }`;
      const sh = (type, code) => { const o = gl.createShader(type); gl.shaderSource(o, code); gl.compileShader(o); return o; };
      const prog = gl.createProgram();
      gl.attachShader(prog, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, fs));
      gl.linkProgram(prog);
      if (gl.getProgramParameter(prog, gl.LINK_STATUS)) {
        gl.useProgram(prog);
        gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
        gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
        const aLoc = gl.getAttribLocation(prog, 'a');
        gl.enableVertexAttribArray(aLoc); gl.vertexAttribPointer(aLoc, 2, gl.FLOAT, false, 0, 0);
        const U = {}; ['res', 'mouse', 'off', 'size', 'dpr', 'k', 'R'].forEach((n) => { U[n] = gl.getUniformLocation(prog, n); });

        const tex = new Image();
        tex.onload = () => {
          gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
          gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
          gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, tex);
          ['TEXTURE_WRAP_S', 'TEXTURE_WRAP_T'].forEach((w) => gl.texParameteri(gl.TEXTURE_2D, gl[w], gl.CLAMP_TO_EDGE));
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
          gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
          expBg.append(cv);
          expBg.classList.add('is-warp');
          resizeWarp(); draw();
        };
        tex.src = src;

        let L = { w: 0, h: 0 }, dprW = 1;
        const mouseT = { x: -9999, y: -9999 }, mouseC = { x: -9999, y: -9999 };
        let k = 0, kT = 0, loop = false;
        const resizeWarp = () => {
          L = { w: cv.offsetWidth, h: cv.offsetHeight };          // canvas (um pouco mais alto que a seção)
          dprW = Math.min(window.devicePixelRatio || 1, 2);
          cv.width = Math.round(L.w * dprW); cv.height = Math.round(L.h * dprW);
          gl.viewport(0, 0, cv.width, cv.height);
        };
        const draw = () => {
          const g = bgGeom();
          gl.uniform2f(U.res, cv.width, cv.height); gl.uniform1f(U.dpr, dprW);
          gl.uniform2f(U.off, g.ox, g.oy); gl.uniform2f(U.size, g.dw, g.dh);
          gl.uniform2f(U.mouse, mouseC.x, mouseC.y); gl.uniform1f(U.k, k);
          gl.uniform1f(U.R, Math.max(140, Math.min(220, L.w * .12)));
          gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
          gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
        };
        const tick = () => {
          k += (kT - k) * .08;                                  // entra/sai suave
          mouseC.x += (mouseT.x - mouseC.x) * .18;              // segue o mouse com leve atraso
          mouseC.y += (mouseT.y - mouseC.y) * .18;
          draw();
          if (kT > 0 || k > .002) requestAnimationFrame(tick); else { k = 0; draw(); loop = false; }
        };
        const startWarp = () => { if (!loop) { loop = true; requestAnimationFrame(tick); } };
        expSec.addEventListener('mousemove', (e) => {
          const r = expBg.getBoundingClientRect();
          mouseT.x = e.clientX - r.left; mouseT.y = e.clientY - r.top;
          if (kT === 0) { mouseC.x = mouseT.x; mouseC.y = mouseT.y; }
          kT = 1; startWarp();
        });
        expSec.addEventListener('mouseleave', () => { kT = 0; startWarp(); });
        window.addEventListener('resize', () => { if (cv.isConnected) { resizeWarp(); draw(); } });
      }
    }
  }

  // Título de “REMIND® de perto”: com a rolagem, a linha de cima desliza para a direita
  // e a de baixo para a esquerda (deslocamento máx. de 3% da largura da tela)
  const aboutSec = document.querySelector('.about');
  const titleLines = aboutSec ? aboutSec.querySelectorAll('.about__title span:not(small)') : [];
  if (titleLines.length === 2 && !reduceMQ.matches) {
    let pending = false;
    const slide = () => {
      pending = false;
      const r = aboutSec.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < 0 || r.top > vh) return;                        // fora da tela
      // -1 quando a seção entra por baixo, 0 no centro da tela, 1 quando sai por cima
      const p = Math.max(-1, Math.min(1, (vh / 2 - (r.top + r.height / 2)) / ((vh + r.height) / 2)));
      const d = p * window.innerWidth * 0.03;
      titleLines[0].style.transform = `translate3d(${d}px,0,0)`;
      titleLines[1].style.transform = `translate3d(${-d}px,0,0)`;
    };
    const onScroll = () => { if (!pending) { pending = true; requestAnimationFrame(slide); } };
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    slide();
  }

  // Números de “REMIND® de perto” contam de 0 até o valor quando aparecem na tela
  const counters = [...document.querySelectorAll('.stat__num span')];
  if (counters.length && !reduceMQ.matches && 'IntersectionObserver' in window) {
    counters.forEach((el) => {
      const final = el.textContent.trim();             // ex.: “50+”, “03”
      const m = final.match(/^(\d+)(.*)$/);
      if (!m) return;
      const target = parseInt(m[1], 10), digits = m[1].length, suffix = m[2];
      const fmt = (n) => String(n).padStart(digits, '0') + suffix;
      // leitores de tela leem o valor final; o número animado fica só visual
      const sr = document.createElement('span');
      sr.className = 'visually-hidden';
      sr.textContent = final;
      el.setAttribute('aria-hidden', 'true');
      el.after(sr);
      el.textContent = fmt(0);
      const run = () => {
        const dur = 1600, t0 = performance.now();
        const ease = (t) => 1 - Math.pow(1 - t, 3);
        const tick = (now) => {
          const p = Math.min(1, (now - t0) / dur);
          el.textContent = fmt(Math.round(target * ease(p)));
          if (p < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      };
      const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); run(); } }, { threshold: .4 });
      io.observe(el.closest('.stat'));
    });
  }

  // Espaço antes dos títulos (Serviços, Projetos, Clientes, Biblioteca) padronizado:
  // mede a distância entre o fim do conteúdo anterior e o topo das letras do título e
  // ajusta o padding da seção para todos ficarem iguais.
  // Desktop: 21% da largura (180–340px); celular: 160px.
  const titleGaps = [
    ['.services', '.services .section-title', '.manifesto .rule--br'],
    ['.projects', '.projects .section-title', '.services .service:last-of-type'],
    ['.clients', '.clients .section-title', '.projects__grid'],
    ['.library', '.library .section-title', '.experience'],
  ].map(([s, t, p]) => [document.querySelector(s), document.querySelector(t), document.querySelector(p)])
   .filter((x) => x.every(Boolean));
  const absTop = (el) => { let t = 0; for (let e = el; e; e = e.offsetParent) t += e.offsetTop; return t; };  // ignora transform
  const standardizeGaps = () => {
    const target = window.innerWidth > 820 ? Math.min(340, Math.max(180, window.innerWidth * .21)) : 160;
    titleGaps.forEach(([sec]) => { sec.style.paddingTop = ''; });
    const fixes = titleGaps.map(([sec, title, prev]) => {
      const rg = document.createRange(); rg.selectNodeContents(title);
      const glyph = rg.getBoundingClientRect().top - title.getBoundingClientRect().top;   // topo das letras dentro do título
      const gap = absTop(title) + glyph - (absTop(prev) + prev.offsetHeight);
      return [sec, parseFloat(getComputedStyle(sec).paddingTop) + target - gap];
    });
    fixes.forEach(([sec, pt]) => { sec.style.paddingTop = `${Math.max(0, pt).toFixed(1)}px`; });
  };
  let gapTimer;
  standardizeGaps();
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(standardizeGaps);
  window.addEventListener('load', standardizeGaps);
  window.addEventListener('resize', () => { clearTimeout(gapTimer); gapTimer = setTimeout(standardizeGaps, 120); });

  // Biblioteca: filtro por categoria (Tudo / Projeto / Artigo), também pelo endereço
  // (#projetos, #artigos), para links como “ver todos os projetos” na home
  const filterBtns = document.querySelectorAll('[data-filter]');
  if (filterBtns.length) {
    const posts = document.querySelectorAll('.post[data-cat]');
    const empty = document.querySelector('.posts__empty');
    const fromHash = { '#projetos': 'projeto', '#artigos': 'artigo', '#ferramentas': 'ferramenta', '#tudo': 'tudo' };
    const toHash = { projeto: '#projetos', artigo: '#artigos', ferramenta: '#ferramentas', tudo: '' };
    const apply = (cat, updateUrl) => {
      filterBtns.forEach((b) => { const on = b.dataset.filter === cat; b.classList.toggle('is-active', on); b.setAttribute('aria-pressed', String(on)); });
      let n = 0;
      posts.forEach((p) => { const show = cat === 'tudo' || p.dataset.cat === cat; p.hidden = !show; if (show) n++; });
      if (empty) empty.hidden = n > 0;
      if (updateUrl) history.replaceState(null, '', toHash[cat] || location.pathname + location.search);
    };
    filterBtns.forEach((b) => b.addEventListener('click', () => apply(b.dataset.filter, true)));
    const fromUrl = () => apply(fromHash[location.hash] || 'tudo', false);
    window.addEventListener('hashchange', fromUrl);
    fromUrl();
  }

  // Case: modal “o que é?” do Brand Reminder
  document.querySelectorAll('[data-dialog]').forEach((btn) => {
    const dlg = document.getElementById(btn.dataset.dialog);
    if (!dlg || typeof dlg.showModal !== 'function') return;
    btn.addEventListener('click', () => dlg.showModal());
    dlg.addEventListener('click', (ev) => { if (ev.target === dlg) dlg.close(); });   // clicar fora fecha
  });

  // Post: copiar link
  document.querySelectorAll('[data-copy]').forEach((btn) => btn.addEventListener('click', async () => {
    const url = document.querySelector('link[rel="canonical"]')?.href || location.href;
    try { await navigator.clipboard.writeText(url); } catch (e) { return; }
    btn.classList.add('is-copied');
    setTimeout(() => btn.classList.remove('is-copied'), 1800);
  }));

  // Post: capa com parallax dentro da moldura (a imagem tem 40% de sobra na altura)
  const artCover = document.querySelector('.art-cover:not(.case-cover) img');   // capa dos projetos fica estática
  if (artCover && parallaxMQ.matches) {
    let pending = false;
    const move = () => {
      pending = false;
      const r = artCover.parentElement.getBoundingClientRect(), vh = window.innerHeight;
      if (r.bottom < 0 || r.top > vh) return;
      const k = Math.max(-1, Math.min(1, (r.top + r.height / 2 - vh / 2) / vh));   // -1 (acima) … 1 (abaixo)
      artCover.style.transform = `translate3d(0, ${(-k * r.height * 0.18).toFixed(1)}px, 0)`;
    };
    window.addEventListener('resize', move);
    window.addEventListener('scroll', () => { if (!pending) { pending = true; requestAnimationFrame(move); } }, { passive: true });
    move();
  }

  // Biblioteca: o título some com fade conforme o conteúdo sobe por cima dele
  const libHero = document.querySelector('.lib-hero');
  if (libHero) {
    let pendingLib = false;
    const fadeTitle = () => {
      pendingLib = false;
      const h = libHero.offsetHeight;
      const o = Math.max(0, Math.min(1, 1 - window.scrollY / (h * 1.1)));
      libHero.style.opacity = o.toFixed(3);
      libHero.style.visibility = o === 0 ? 'hidden' : '';
    };
    window.addEventListener('scroll', () => { if (!pendingLib) { pendingLib = true; requestAnimationFrame(fadeTitle); } }, { passive: true });
    window.addEventListener('resize', fadeTitle);
    fadeTitle();
  }

  // Animação de entrada dos blocos
  const items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) { items.forEach((el) => el.classList.add('is-visible')); return; }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) { entry.target.classList.add('is-visible'); io.unobserve(entry.target); }
    });
  }, { rootMargin: '0px 0px -10% 0px' });
  items.forEach((el) => io.observe(el));
})();

/* Título do projeto: sempre em 1 linha — reduz a fonte se o nome não couber */
(() => {
  const t = document.querySelector('.case-title');
  if (!t) return;
  const fit = () => {
    t.style.fontSize = '';
    const w = t.parentElement.clientWidth;
    if (t.scrollWidth > w) t.style.fontSize = (parseFloat(getComputedStyle(t).fontSize) * w / t.scrollWidth * .98) + 'px';
  };
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(fit);
  addEventListener('resize', fit);
})();

/* Case: gráficos crescem quando entram na tela (fatias, números e réguas) */
(() => {
  const box = document.querySelector('.case-cards');
  if (!box || !('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const pcts = [...box.querySelectorAll('.rd-pct[data-v]')];
  const fmt = (v) => (Math.round(v * 10) / 10).toFixed(1).replace('.', ',').replace(',0', '') + '%';
  pcts.forEach((t) => { t.textContent = fmt(0); });
  box.classList.add('is-anim');
  const io = new IntersectionObserver((entries) => {
    if (!entries.some((en) => en.isIntersecting)) return;
    io.disconnect();
    requestAnimationFrame(() => box.classList.add('is-in'));
    const t0 = performance.now(), DUR = 1800;
    const tick = (now) => {
      const k = Math.min(1, (now - t0) / DUR), e = 1 - Math.pow(1 - k, 3);
      pcts.forEach((t) => { t.textContent = fmt(parseFloat(t.dataset.v) * e); });
      if (k < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }, { threshold: 0.3 });
  io.observe(box);
})();
