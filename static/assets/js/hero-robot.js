/**
 * 3D Mini Robot for the MediSaaS Landing Page Hero Letters
 * Runs, jogs, jumps, sits, and sleeps directly above the hero <h1> letters.
 */
(function () {
  "use strict";

  const THREE_CDN = "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js";

  function loadThree(callback) {
    if (window.THREE) {
      callback(window.THREE);
      return;
    }
    const script = document.createElement("script");
    script.src = THREE_CDN;
    script.async = true;
    script.onload = () => {
      if (window.THREE) callback(window.THREE);
    };
    script.onerror = () => {
      // Silently abort if CDN is unreachable
    };
    document.head.appendChild(script);
  }

  function initHeroRobot(THREE) {
    const heroContent = document.querySelector("#hero .hero-content");
    const heading = heroContent ? heroContent.querySelector("h1") : null;
    if (!heroContent || !heading) return;

    // Ensure heroContent is a positioning context
    const computedPos = window.getComputedStyle(heroContent).position;
    if (computedPos === "static") {
      heroContent.style.position = "relative";
    }

    // Create transparent WebGL canvas overlay above/around the heading
    const canvas = document.createElement("canvas");
    canvas.id = "heroRobotCanvas";
    canvas.setAttribute("aria-hidden", "true");
    canvas.style.position = "absolute";
    canvas.style.pointerEvents = "none";
    canvas.style.zIndex = "10";
    canvas.style.display = "block";
    heroContent.appendChild(canvas);

    // Renderer
    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({
        canvas: canvas,
        alpha: true,
        antialias: true,
        powerPreference: "high-performance",
      });
    } catch (e) {
      canvas.remove();
      return;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setClearColor(0x000000, 0);

    // Scene & Camera
    const scene = new THREE.Scene();
    const FOV = 34;
    const CAM_Z = 520;
    const camera = new THREE.PerspectiveCamera(FOV, 1, 10, 2000);
    camera.position.set(0, 0, CAM_Z);
    camera.lookAt(0, 0, 0);

    // Lighting
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.95);
    scene.add(ambientLight);

    const keyLight = new THREE.DirectionalLight(0xffffff, 1.35);
    keyLight.position.set(120, 220, 260);
    scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0x38bdf8, 0.75);
    rimLight.position.set(-160, 80, -100);
    scene.add(rimLight);

    const fillLight = new THREE.DirectionalLight(0xe0f2fe, 0.5);
    fillLight.position.set(0, -120, 140);
    scene.add(fillLight);

    // Read theme accent color from CSS
    function getAccentHex() {
      const val = window.getComputedStyle(document.body).getPropertyValue("--accent-color").trim();
      return val || "#175cdd";
    }

    // ── Build Articulated 3D Mini Robot ────────────────────────────────────
    const accentColor = new THREE.Color(getAccentHex());
    const whiteMat = new THREE.MeshStandardMaterial({
      color: 0xf8fafc,
      roughness: 0.22,
      metalness: 0.15,
    });
    const accentMat = new THREE.MeshStandardMaterial({
      color: accentColor,
      roughness: 0.28,
      metalness: 0.25,
    });
    const jointMat = new THREE.MeshStandardMaterial({
      color: 0x475569,
      roughness: 0.4,
      metalness: 0.5,
    });
    const visorMat = new THREE.MeshStandardMaterial({
      color: 0x0f172a,
      roughness: 0.1,
      metalness: 0.4,
    });
    const eyeMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
    const antennaTipMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });
    const heartMat = new THREE.MeshBasicMaterial({ color: 0x22d3ee });

    const robotRoot = new THREE.Group();
    scene.add(robotRoot);

    // Pelvis / body pivot (feet sit at y = 0 in robotRoot local space)
    const pelvisGroup = new THREE.Group();
    pelvisGroup.position.set(0, 13, 0);
    robotRoot.add(pelvisGroup);

    // Torso
    const torsoGroup = new THREE.Group();
    pelvisGroup.add(torsoGroup);

    const torsoMesh = new THREE.Mesh(new THREE.BoxGeometry(14, 15, 11), whiteMat);
    torsoMesh.position.set(0, 7.5, 0);
    torsoGroup.add(torsoMesh);

    // Chest accent plate
    const chestPlate = new THREE.Mesh(new THREE.BoxGeometry(10, 9, 1.5), accentMat);
    chestPlate.position.set(0, 8, 5.4);
    torsoGroup.add(chestPlate);

    // Mini medical cross / glowing core on chest
    const crossH = new THREE.Mesh(new THREE.BoxGeometry(4.5, 1.5, 0.8), heartMat);
    crossH.position.set(0, 8, 6.2);
    torsoGroup.add(crossH);
    const crossV = new THREE.Mesh(new THREE.BoxGeometry(1.5, 4.5, 0.8), heartMat);
    crossV.position.set(0, 8, 6.2);
    torsoGroup.add(crossV);

    // Cute backpack
    const backpack = new THREE.Mesh(new THREE.BoxGeometry(9, 10, 4), accentMat);
    backpack.position.set(0, 8, -6.8);
    torsoGroup.add(backpack);

    // Head Group
    const headGroup = new THREE.Group();
    headGroup.position.set(0, 16.5, 0);
    torsoGroup.add(headGroup);

    const neck = new THREE.Mesh(new THREE.CylinderGeometry(2.5, 2.8, 3, 12), jointMat);
    neck.position.set(0, 0.5, 0);
    headGroup.add(neck);

    const headMesh = new THREE.Mesh(new THREE.BoxGeometry(17, 13, 13), whiteMat);
    headMesh.position.set(0, 7.5, 0);
    headGroup.add(headMesh);

    // Ear pods
    const earGeo = new THREE.CylinderGeometry(2.8, 2.8, 2.4, 14);
    earGeo.rotateZ(Math.PI / 2);
    const leftEar = new THREE.Mesh(earGeo, accentMat);
    leftEar.position.set(-9.2, 7.5, 0);
    headGroup.add(leftEar);
    const rightEar = new THREE.Mesh(earGeo, accentMat);
    rightEar.position.set(9.2, 7.5, 0);
    headGroup.add(rightEar);

    // Visor
    const visor = new THREE.Mesh(new THREE.BoxGeometry(13.5, 7.5, 1.4), visorMat);
    visor.position.set(0, 7.5, 6.2);
    headGroup.add(visor);

    // Eyes
    const leftEye = new THREE.Mesh(new THREE.BoxGeometry(3.2, 3.2, 0.8), eyeMat);
    leftEye.position.set(-3.2, 7.8, 6.9);
    headGroup.add(leftEye);

    const rightEye = new THREE.Mesh(new THREE.BoxGeometry(3.2, 3.2, 0.8), eyeMat);
    rightEye.position.set(3.2, 7.8, 6.9);
    headGroup.add(rightEye);

    // Antenna
    const antennaStem = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.8, 5.5, 8), jointMat);
    antennaStem.position.set(0, 16.5, 0);
    headGroup.add(antennaStem);

    const antennaTip = new THREE.Mesh(new THREE.SphereGeometry(1.8, 12, 12), antennaTipMat);
    antennaTip.position.set(0, 19.8, 0);
    headGroup.add(antennaTip);

    // Arms
    function makeArm(side) {
      const armPivot = new THREE.Group();
      armPivot.position.set(side * 9.2, 13, 0);

      const shoulder = new THREE.Mesh(new THREE.SphereGeometry(2.2, 10, 10), jointMat);
      armPivot.add(shoulder);

      const armMesh = new THREE.Mesh(new THREE.BoxGeometry(3.6, 9.5, 3.6), whiteMat);
      armMesh.position.set(0, -5, 0);
      armPivot.add(armMesh);

      const handMesh = new THREE.Mesh(new THREE.SphereGeometry(2.1, 10, 10), accentMat);
      handMesh.position.set(0, -10.2, 0);
      armPivot.add(handMesh);

      return armPivot;
    }

    const leftArm = makeArm(-1);
    const rightArm = makeArm(1);
    torsoGroup.add(leftArm);
    torsoGroup.add(rightArm);

    // Legs (hip at y = 13 in robotRoot, foot bottom reaches y = 0)
    function makeLeg(side) {
      const legPivot = new THREE.Group();
      legPivot.position.set(side * 3.8, 0, 0);

      const hip = new THREE.Mesh(new THREE.SphereGeometry(2.1, 10, 10), jointMat);
      legPivot.add(hip);

      const shin = new THREE.Mesh(new THREE.BoxGeometry(4.2, 9.5, 4.4), whiteMat);
      shin.position.set(0, -5.2, 0);
      legPivot.add(shin);

      const foot = new THREE.Mesh(new THREE.BoxGeometry(4.8, 3.2, 6.8), accentMat);
      foot.position.set(0, -11.4, 1.1);
      legPivot.add(foot);

      return legPivot;
    }

    const leftLeg = makeLeg(-1);
    const rightLeg = makeLeg(1);
    pelvisGroup.add(leftLeg);
    pelvisGroup.add(rightLeg);

    // Ground shadow sprite on the letter surface
    function createShadowTexture() {
      const c = document.createElement("canvas");
      c.width = 64;
      c.height = 64;
      const ctx = c.getContext("2d");
      const grad = ctx.createRadialGradient(32, 32, 2, 32, 32, 30);
      grad.addColorStop(0, "rgba(15, 23, 42, 0.35)");
      grad.addColorStop(1, "rgba(15, 23, 42, 0)");
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 64, 64);
      return new THREE.CanvasTexture(c);
    }
    const shadowMat = new THREE.MeshBasicMaterial({
      map: createShadowTexture(),
      transparent: true,
      depthWrite: false,
    });
    const shadowMesh = new THREE.Mesh(new THREE.PlaneGeometry(24, 10), shadowMat);
    shadowMesh.rotation.x = -Math.PI / 2;
    scene.add(shadowMesh);

    // Floating "Zzz" sprites for sleeping & sparkle particles for jumping
    function createZTexture() {
      const c = document.createElement("canvas");
      c.width = 64;
      c.height = 64;
      const ctx = c.getContext("2d");
      ctx.font = "bold 42px Montserrat, sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillStyle = getAccentHex();
      ctx.fillText("Z", 32, 34);
      return new THREE.CanvasTexture(c);
    }
    const zTex = createZTexture();
    const zParticles = [];

    function spawnZ(wx, wy) {
      const mat = new THREE.SpriteMaterial({ map: zTex, transparent: true, opacity: 0.95 });
      const sprite = new THREE.Sprite(mat);
      sprite.position.set(wx + (Math.random() - 0.5) * 8, wy + 18, 12);
      const baseScale = 10 + Math.random() * 6;
      sprite.scale.set(baseScale, baseScale, 1);
      scene.add(sprite);
      zParticles.push({
        sprite,
        vx: 10 + Math.random() * 8,
        vy: 24 + Math.random() * 10,
        age: 0,
        life: 1.5,
        baseScale,
      });
    }

    const dustParticles = [];
    const dustGeo = new THREE.SphereGeometry(1.5, 6, 6);
    function spawnDust(wx, wy, count) {
      for (let i = 0; i < count; i++) {
        const mat = new THREE.MeshBasicMaterial({
          color: 0x38bdf8,
          transparent: true,
          opacity: 0.75,
        });
        const m = new THREE.Mesh(dustGeo, mat);
        m.position.set(wx + (Math.random() - 0.5) * 10, wy + 2, (Math.random() - 0.5) * 6);
        scene.add(m);
        dustParticles.push({
          mesh: m,
          vx: (Math.random() - 0.5) * 45,
          vy: 15 + Math.random() * 30,
          age: 0,
          life: 0.45 + Math.random() * 0.25,
        });
      }
    }

    // ── Canvas & Letter Surface Measurement ────────────────────────────────
    let canvasWidth = 1;
    let canvasHeight = 1;
    let worldWidth = 1;
    let worldHeight = 1;
    let lines = []; // Array of arrays of { char, px, py, lineIdx }

    const PAD_TOP = 92;
    const PAD_SIDE = 36;
    const PAD_BOTTOM = 28;

    function pixelToWorld(px, py) {
      const wx = ((px / canvasWidth) - 0.5) * worldWidth;
      const wy = (0.5 - (py / canvasHeight)) * worldHeight;
      return { wx, wy };
    }

    function measureLetters() {
      const contentRect = heroContent.getBoundingClientRect();
      const h1Rect = heading.getBoundingClientRect();
      if (h1Rect.width === 0 || h1Rect.height === 0) return;

      const left = h1Rect.left - contentRect.left - PAD_SIDE;
      const top = h1Rect.top - contentRect.top - PAD_TOP;
      canvasWidth = Math.max(100, Math.round(h1Rect.width + PAD_SIDE * 2));
      canvasHeight = Math.max(120, Math.round(h1Rect.height + PAD_TOP + PAD_BOTTOM));

      canvas.style.left = `${left}px`;
      canvas.style.top = `${top}px`;
      canvas.style.width = `${canvasWidth}px`;
      canvas.style.height = `${canvasHeight}px`;

      renderer.setSize(canvasWidth, canvasHeight, false);
      camera.aspect = canvasWidth / canvasHeight;
      camera.updateProjectionMatrix();

      worldHeight = 2 * CAM_Z * Math.tan(THREE.MathUtils.degToRad(FOV / 2));
      worldWidth = worldHeight * (canvasWidth / canvasHeight);

      // Scale robot gracefully with heading font size
      const fontSize = parseFloat(window.getComputedStyle(heading).fontSize) || 56;
      const robotScale = THREE.MathUtils.clamp(fontSize / 52, 0.68, 1.15);
      robotRoot.scale.set(robotScale, robotScale, robotScale);

      // Walk text nodes inside h1 to get exact character bounding boxes
      const canvasViewportLeft = h1Rect.left - PAD_SIDE;
      const canvasViewportTop = h1Rect.top - PAD_TOP;

      const walker = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT, null);
      const rawChars = [];
      const range = document.createRange();
      let node;
      while ((node = walker.nextNode())) {
        const text = node.textContent;
        for (let i = 0; i < text.length; i++) {
          const ch = text[i];
          if (/\s/.test(ch)) continue;
          range.setStart(node, i);
          range.setEnd(node, i + 1);
          const r = range.getBoundingClientRect();
          if (r.width === 0 || r.height === 0) continue;

          // Estimate visual top of the letter (tall/ascender vs x-height)
          const isTall = /[A-Z0-9bdfhklt]/.test(ch);
          const isDot = /[ij]/.test(ch);
          const isPunct = /[.,;:]/.test(ch);
          let topOffsetRatio = 0.31;
          if (isTall) topOffsetRatio = 0.16;
          else if (isDot) topOffsetRatio = 0.21;
          else if (isPunct) topOffsetRatio = 0.62;

          rawChars.push({
            char: ch,
            px: (r.left + r.width * 0.5) - canvasViewportLeft,
            py: (r.top + r.height * topOffsetRatio) - canvasViewportTop,
            rawTop: r.top,
            lineHeight: r.height,
          });
        }
      }

      // Group into lines
      const grouped = [];
      for (const item of rawChars) {
        let targetLine = grouped.find(
          (ln) => Math.abs(ln[0].rawTop - item.rawTop) < item.lineHeight * 0.55
        );
        if (!targetLine) {
          targetLine = [];
          grouped.push(targetLine);
        }
        targetLine.push(item);
      }
      grouped.forEach((ln, idx) => {
        ln.sort((a, b) => a.px - b.px);
        ln.forEach((c) => {
          c.lineIdx = idx;
        });
      });
      lines = grouped;
    }

    // Helper to get interpolated surface Y at a given px on a line
    function getSurfacePy(lineIdx, px) {
      const ln = lines[lineIdx];
      if (!ln || ln.length === 0) return canvasHeight * 0.5;
      if (px <= ln[0].px) return ln[0].py;
      if (px >= ln[ln.length - 1].px) return ln[ln.length - 1].py;

      for (let i = 0; i < ln.length - 1; i++) {
        const a = ln[i];
        const b = ln[i + 1];
        if (px >= a.px && px <= b.px) {
          const span = b.px - a.px;
          if (span < 1) return a.py;
          const t = (px - a.px) / span;
          return a.py + (b.py - a.py) * t;
        }
      }
      return ln[0].py;
    }

    // ── Robot Choreography & State Machine ─────────────────────────────────
    // States: "run", "jog", "jump", "sit", "sleep"
    const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const state = {
      mode: prefersReducedMotion ? "sit" : "run",
      lineIdx: 0,
      px: 0,
      py: 0,
      dir: 1, // 1 = right, -1 = left
      modeTimer: 0,
      modeDuration: 2.5,
      animTime: 0,
      blinkTimer: 2.0,
      zSpawnTimer: 0,
      // Jump arc data
      jumpStartPx: 0,
      jumpStartPy: 0,
      jumpEndPx: 0,
      jumpEndPy: 0,
      jumpEndLine: 0,
      jumpArcHeight: 42,
      jumpElapsed: 0,
      jumpDuration: 0.6,
      nextModeAfterJump: "run",
      // Choreography script index
      stepIdx: 0,
    };

    function getLetterPx(lineIdx, frac) {
      const ln = lines[lineIdx] || lines[0];
      if (!ln || ln.length === 0) return canvasWidth * 0.5;
      const idx = Math.min(ln.length - 1, Math.max(0, Math.round(frac * (ln.length - 1))));
      return ln[idx].px;
    }

    // Looping choreography across the hero letters
    const choreography = [
      { mode: "run", duration: 1.9 },
      { mode: "jump", arcHeight: 46, duration: 0.55, hopDist: 75 },
      { mode: "jog", duration: 2.2 },
      { mode: "sit", duration: 3.4 },
      { mode: "jump", arcHeight: 52, duration: 0.62, switchLine: true },
      { mode: "run", duration: 2.0 },
      { mode: "jump", arcHeight: 44, duration: 0.55, hopDist: 70 },
      { mode: "sleep", duration: 4.4 },
      { mode: "jump", arcHeight: 38, duration: 0.45, hopDist: 35 }, // wake-up hop!
      { mode: "jog", duration: 2.0 },
      { mode: "jump", arcHeight: 54, duration: 0.65, switchLine: true },
    ];

    function advanceChoreography() {
      if (prefersReducedMotion || lines.length === 0) return;

      state.stepIdx = (state.stepIdx + 1) % choreography.length;
      const step = choreography[state.stepIdx];

      if (step.mode === "jump") {
        startJump(step);
      } else {
        state.mode = step.mode;
        state.modeTimer = 0;
        state.modeDuration = step.duration;
        state.zSpawnTimer = 0.2;
      }
    }

    function startJump(step) {
      const currentLine = lines[state.lineIdx] || lines[0];
      if (!currentLine || currentLine.length === 0) return;

      state.mode = "jump";
      state.jumpElapsed = 0;
      state.jumpDuration = step.duration || 0.58;
      state.jumpArcHeight = step.arcHeight || 46;
      state.jumpStartPx = state.px;
      state.jumpStartPy = state.py;

      let targetLineIdx = state.lineIdx;
      let targetPx = state.px + state.dir * (step.hopDist || 65);

      if (step.switchLine && lines.length > 1) {
        targetLineIdx = (state.lineIdx + 1) % lines.length;
        const targetLn = lines[targetLineIdx];
        const minPx = targetLn[0].px;
        const maxPx = targetLn[targetLn.length - 1].px;
        // Clamp onto target line & flip direction if near edge
        targetPx = THREE.MathUtils.clamp(state.px + state.dir * 35, minPx + 12, maxPx - 12);
        if (targetPx > (minPx + maxPx) * 0.65) state.dir = -1;
        else if (targetPx < (minPx + maxPx) * 0.35) state.dir = 1;
      } else {
        const minPx = currentLine[0].px;
        const maxPx = currentLine[currentLine.length - 1].px;
        if (targetPx > maxPx - 8) {
          state.dir = -1;
          targetPx = Math.max(minPx + 8, state.px - (step.hopDist || 65));
        } else if (targetPx < minPx + 8) {
          state.dir = 1;
          targetPx = Math.min(maxPx - 8, state.px + (step.hopDist || 65));
        }
      }

      state.jumpEndLine = targetLineIdx;
      state.jumpEndPx = targetPx;
      state.jumpEndPy = getSurfacePy(targetLineIdx, targetPx);

      const { wx, wy } = pixelToWorld(state.px, state.py);
      spawnDust(wx, wy, 5);
    }

    // Initialize position on Line 0
    measureLetters();
    if (lines.length > 0 && lines[0].length > 0) {
      state.lineIdx = 0;
      state.px = getLetterPx(0, 0.08);
      state.py = getSurfacePy(0, state.px);
    }

    // Re-measure on resize, font load, and AOS completion
    let resizeTimer;
    window.addEventListener("resize", () => {
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(measureLetters, 120);
    });
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(measureLetters);
    }
    setTimeout(measureLetters, 500);
    setTimeout(measureLetters, 1200);

    // ── Animation Loop ─────────────────────────────────────────────────────
    let lastTime = performance.now();
    let rafId = null;

    function updatePose(dt) {
      if (lines.length === 0) return;

      state.animTime += dt;
      state.modeTimer += dt;

      // Eye blinking
      state.blinkTimer -= dt;
      let isBlinking = false;
      if (state.blinkTimer <= 0) {
        isBlinking = true;
        if (state.blinkTimer <= -0.13) {
          state.blinkTimer = 2.4 + Math.random() * 2.5;
        }
      }

      const currentLn = lines[state.lineIdx] || lines[0];
      const minPx = currentLn[0].px;
      const maxPx = currentLn[currentLn.length - 1].px;

      // Reset default limb/body transforms
      let targetRotY = state.dir > 0 ? Math.PI * 0.42 : -Math.PI * 0.42;
      let pelvisY = 13;
      let pelvisRotZ = 0;
      let pelvisRotX = 0;
      let torsoRotX = 0;
      let torsoRotZ = 0;
      let headRotX = 0;
      let headRotY = 0;
      let leftArmRotX = 0;
      let rightArmRotX = 0;
      let leftArmRotZ = 0.12;
      let rightArmRotZ = -0.12;
      let leftLegRotX = 0;
      let rightLegRotX = 0;
      let eyeScaleY = isBlinking ? 0.15 : 1.0;
      let eyeColorHex = 0x38bdf8;
      let airHeightPx = 0;

      if (state.mode === "run" || state.mode === "jog") {
        const isRun = state.mode === "run";
        const speedPx = isRun ? 135 : 75;
        const freq = isRun ? 15 : 9.5;
        const stride = isRun ? 0.95 : 0.58;

        state.px += state.dir * speedPx * dt;

        // Bounce off line ends or trigger a jump over spaces
        if (state.px >= maxPx - 6) {
          state.px = maxPx - 6;
          state.dir = -1;
        } else if (state.px <= minPx + 6) {
          state.px = minPx + 6;
          state.dir = 1;
        }

        state.py = getSurfacePy(state.lineIdx, state.px);

        const phase = state.animTime * freq;
        const bounce = Math.abs(Math.sin(phase)) * (isRun ? 3.5 : 2.2);
        pelvisY = 13 + bounce;
        torsoRotX = isRun ? 0.24 : 0.1;
        leftLegRotX = Math.sin(phase) * stride;
        rightLegRotX = -Math.sin(phase) * stride;
        leftArmRotX = -Math.sin(phase) * (stride * 0.9);
        rightArmRotX = Math.sin(phase) * (stride * 0.9);
        headRotX = isRun ? -0.12 : -0.05;

        if (state.modeTimer >= state.modeDuration) {
          advanceChoreography();
        }
      } else if (state.mode === "jump") {
        state.jumpElapsed += dt;
        const t = Math.min(1, state.jumpElapsed / state.jumpDuration);

        state.px = THREE.MathUtils.lerp(state.jumpStartPx, state.jumpEndPx, t);
        const basePy = THREE.MathUtils.lerp(state.jumpStartPy, state.jumpEndPy, t);
        airHeightPx = 4 * state.jumpArcHeight * t * (1 - t);
        state.py = basePy - airHeightPx;

        // Mid-air tuck & joyful arms
        const mid = Math.sin(t * Math.PI);
        torsoRotX = -0.12 * mid;
        leftArmRotX = -2.2 * mid;
        rightArmRotX = -2.2 * mid;
        leftArmRotZ = 0.45 * mid;
        rightArmRotZ = -0.45 * mid;
        leftLegRotX = -0.65 * mid;
        rightLegRotX = 0.45 * mid;
        eyeColorHex = 0x4ade80;

        if (t >= 1) {
          state.lineIdx = state.jumpEndLine;
          state.px = state.jumpEndPx;
          state.py = getSurfacePy(state.lineIdx, state.px);
          const { wx, wy } = pixelToWorld(state.px, state.py);
          spawnDust(wx, wy, 4);
          advanceChoreography();
        }
      } else if (state.mode === "sit") {
        state.py = getSurfacePy(state.lineIdx, state.px);
        targetRotY = 0.22 * state.dir; // Face mostly toward viewer
        pelvisY = 4.2; // Seated right on top of the letter
        torsoRotX = -0.08 + Math.sin(state.animTime * 2) * 0.04;
        // Legs bent forward dangling over the letter edge
        leftLegRotX = -Math.PI * 0.46 + Math.sin(state.animTime * 4.2) * 0.18;
        rightLegRotX = -Math.PI * 0.46 - Math.sin(state.animTime * 4.2) * 0.18;
        // Hands resting on lap/sides
        leftArmRotX = -0.35;
        rightArmRotX = -0.35;
        leftArmRotZ = 0.28;
        rightArmRotZ = -0.28;
        // Look around curiously
        headRotY = Math.sin(state.animTime * 1.6) * 0.35;
        headRotX = Math.sin(state.animTime * 2.3) * 0.08;

        if (state.modeTimer >= state.modeDuration) {
          advanceChoreography();
        }
      } else if (state.mode === "sleep") {
        state.py = getSurfacePy(state.lineIdx, state.px);
        targetRotY = 0.18;
        // Lie down horizontally on top of the letters
        pelvisY = 6.5;
        pelvisRotZ = Math.PI * 0.48;
        pelvisRotX = 0.15;
        // Gentle breathing motion
        const breath = Math.sin(state.animTime * 2.2);
        torsoRotX = breath * 0.04;
        leftArmRotX = -0.6;
        rightArmRotX = -0.9;
        leftArmRotZ = 0.4;
        rightArmRotZ = -0.2;
        leftLegRotX = 0.18;
        rightLegRotX = -0.12;
        headRotZ_sleep(breath);
        eyeScaleY = 0.12;
        eyeColorHex = 0x94a3b8;

        // Spawn floating Zzz
        state.zSpawnTimer -= dt;
        if (state.zSpawnTimer <= 0) {
          const { wx, wy } = pixelToWorld(state.px, state.py);
          spawnZ(wx, wy);
          state.zSpawnTimer = 0.95;
        }

        if (state.modeTimer >= state.modeDuration) {
          advanceChoreography();
        }
      }

      function headRotZ_sleep(breath) {
        headGroup.rotation.z = 0.12 + breath * 0.03;
      }
      if (state.mode !== "sleep") {
        headGroup.rotation.z = THREE.MathUtils.lerp(headGroup.rotation.z, 0, 0.18);
      }

      // Smoothly interpolate robot transforms
      const lerpAmt = 1 - Math.exp(-14 * dt);
      robotRoot.rotation.y = THREE.MathUtils.lerp(robotRoot.rotation.y, targetRotY, lerpAmt);
      pelvisGroup.position.y = THREE.MathUtils.lerp(pelvisGroup.position.y, pelvisY, lerpAmt);
      pelvisGroup.rotation.z = THREE.MathUtils.lerp(pelvisGroup.rotation.z, pelvisRotZ, lerpAmt);
      pelvisGroup.rotation.x = THREE.MathUtils.lerp(pelvisGroup.rotation.x, pelvisRotX, lerpAmt);
      torsoGroup.rotation.x = THREE.MathUtils.lerp(torsoGroup.rotation.x, torsoRotX, lerpAmt);
      torsoGroup.rotation.z = THREE.MathUtils.lerp(torsoGroup.rotation.z, torsoRotZ, lerpAmt);
      headGroup.rotation.x = THREE.MathUtils.lerp(headGroup.rotation.x, headRotX, lerpAmt);
      headGroup.rotation.y = THREE.MathUtils.lerp(headGroup.rotation.y, headRotY, lerpAmt);
      leftArm.rotation.x = THREE.MathUtils.lerp(leftArm.rotation.x, leftArmRotX, lerpAmt);
      rightArm.rotation.x = THREE.MathUtils.lerp(rightArm.rotation.x, rightArmRotX, lerpAmt);
      leftArm.rotation.z = THREE.MathUtils.lerp(leftArm.rotation.z, leftArmRotZ, lerpAmt);
      rightArm.rotation.z = THREE.MathUtils.lerp(rightArm.rotation.z, rightArmRotZ, lerpAmt);
      leftLeg.rotation.x = THREE.MathUtils.lerp(leftLeg.rotation.x, leftLegRotX, lerpAmt);
      rightLeg.rotation.x = THREE.MathUtils.lerp(rightLeg.rotation.x, rightLegRotX, lerpAmt);

      leftEye.scale.y = THREE.MathUtils.lerp(leftEye.scale.y, eyeScaleY, 0.35);
      rightEye.scale.y = THREE.MathUtils.lerp(rightEye.scale.y, eyeScaleY, 0.35);
      eyeMat.color.setHex(eyeColorHex);
      antennaTipMat.color.setHex(
        state.mode === "sleep" ? 0x64748b : state.mode === "jump" ? 0x4ade80 : 0x38bdf8
      );

      // Position robot in world space
      const worldPos = pixelToWorld(state.px, state.py);
      robotRoot.position.set(worldPos.wx, worldPos.wy, 0);

      // Position ground shadow on the letter surface
      const groundPy = state.mode === "jump" ? state.py + airHeightPx : state.py;
      const groundWorld = pixelToWorld(state.px, groundPy);
      const shadowScale = Math.max(0.35, 1 - airHeightPx / 85);
      shadowMesh.position.set(groundWorld.wx, groundWorld.wy + 0.5, -2);
      shadowMesh.scale.set(shadowScale * robotRoot.scale.x, shadowScale * robotRoot.scale.x, 1);
      shadowMat.opacity = 0.65 * shadowScale;
    }

    function updateParticles(dt) {
      for (let i = zParticles.length - 1; i >= 0; i--) {
        const p = zParticles[i];
        p.age += dt;
        const t = p.age / p.life;
        if (t >= 1) {
          scene.remove(p.sprite);
          p.sprite.material.dispose();
          zParticles.splice(i, 1);
          continue;
        }
        p.sprite.position.x += p.vx * dt;
        p.sprite.position.y += p.vy * dt;
        const sc = p.baseScale * (0.7 + t * 0.6);
        p.sprite.scale.set(sc, sc, 1);
        p.sprite.material.opacity = Math.sin(t * Math.PI) * 0.95;
      }

      for (let i = dustParticles.length - 1; i >= 0; i--) {
        const p = dustParticles[i];
        p.age += dt;
        const t = p.age / p.life;
        if (t >= 1) {
          scene.remove(p.mesh);
          p.mesh.material.dispose();
          dustParticles.splice(i, 1);
          continue;
        }
        p.mesh.position.x += p.vx * dt;
        p.mesh.position.y += p.vy * dt;
        p.mesh.scale.setScalar(1 - t * 0.7);
        p.mesh.material.opacity = (1 - t) * 0.75;
      }
    }

    function animate(now) {
      rafId = requestAnimationFrame(animate);
      const dt = Math.min(0.05, (now - lastTime) / 1000);
      lastTime = now;

      updatePose(dt);
      updateParticles(dt);
      renderer.render(scene, camera);
    }

    // Pause animation when tab is hidden
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        if (rafId) cancelAnimationFrame(rafId);
        rafId = null;
      } else {
        lastTime = performance.now();
        if (!rafId) rafId = requestAnimationFrame(animate);
      }
    });

    rafId = requestAnimationFrame(animate);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => loadThree(initHeroRobot));
  } else {
    loadThree(initHeroRobot);
  }
})();
