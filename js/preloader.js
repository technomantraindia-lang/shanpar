/* Shan Par Scientific Molecular Preloader
   Drives Scene 1 (floating particles + proximity links), Scene 2 (3D glass coordination lattice),
   Scene 4 (real-readiness progress bar), and Scene 5 (smooth exit on actual page readiness). */
(function () {
  'use strict';

  var root = document.getElementById('sp-preloader');
  var canvas = document.getElementById('sp-preloader-canvas');
  var bar = document.getElementById('sp-preloader-bar');
  if (!root || !canvas) return;

  var reduceMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var ctx = canvas.getContext('2d');
  var rafId = 0;
  var stopped = false;
  var exiting = false;

  /* ---------- Scene 4 & 5: Real-Readiness Progress & Smooth Exit ---------- */
  var progress = 10;
  var targetProgress = document.readyState === 'complete' ? 100 : (document.readyState === 'interactive' ? 60 : 28);

  function setBar(val) {
    progress = Math.max(progress, Math.min(100, val));
    if (bar) bar.style.transform = 'scaleX(' + (progress / 100).toFixed(4) + ')';
  }

  function finishExit() {
    if (stopped) return;
    stopped = true;
    if (rafId) cancelAnimationFrame(rafId);
    window.removeEventListener('resize', resize);
    root.hidden = true;
    root.style.display = 'none';
    if (canvas) {
      canvas.width = 0;
      canvas.height = 0;
    }
  }

  function startExit(immediate) {
    if (exiting || stopped) return;
    exiting = true;
    targetProgress = 100;
    setBar(100);

    var delay = immediate ? 30 : 180;
    window.setTimeout(function () {
      root.classList.add('is-exiting');
      root.addEventListener('transitionend', function onEnd(e) {
        if (e.target === root) {
          root.removeEventListener('transitionend', onEnd);
          finishExit();
        }
      });
      window.setTimeout(finishExit, 760);
    }, delay);
  }

  /* Track genuine browser readiness milestones (no arbitrary fixed delay) */
  if (document.readyState === 'complete') {
    setBar(100);
    window.requestAnimationFrame(function () {
      startExit(true);
    });
  } else {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', function () {
        targetProgress = Math.max(targetProgress, 64);
      }, { once: true });
    }
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () {
        targetProgress = Math.max(targetProgress, 86);
      });
    }
    window.addEventListener('load', function () {
      startExit(false);
    }, { once: true });

    /* Safety cap so a stalled third-party/media request never blocks access */
    window.setTimeout(function () {
      startExit(false);
    }, 3400);
  }

  if (!ctx) return;

  /* ---------- Scene 1 & 2: Ambient Particles + 3D Glass Molecular Lattice ---------- */
  var W = 0;
  var H = 0;
  var DPR = 1;
  var startTime = performance.now();

  var PALETTE = {
    purple: [73, 53, 181],   /* #4935B5 */
    blue: [22, 139, 210],    /* #168BD2 */
    cyan: [110, 200, 245],   /* subtle cyan highlight */
    navy: [21, 22, 47]       /* #15162F */
  };

  /* Build ambient scientific particles (Scene 1) */
  var particles = [];
  var PARTICLE_COUNT = 34;
  for (var p = 0; p < PARTICLE_COUNT; p++) {
    var angle = (p / PARTICLE_COUNT) * Math.PI * 2;
    var colorChoice = p % 3 === 0 ? PALETTE.purple : (p % 3 === 1 ? PALETTE.blue : PALETTE.cyan);
    particles.push({
      x: Math.random(),
      y: Math.random(),
      vx: Math.cos(angle) * (0.00008 + Math.random() * 0.00014),
      vy: Math.sin(angle) * (0.00008 + Math.random() * 0.00014),
      r: 1.5 + (p % 4) * 0.55,
      color: colorChoice,
      phase: p * 0.7
    });
  }

  /* Build elegant 3D coordination crystal lattice (Scene 2) — open ring around center hero */
  var NODES = [];
  var EDGES = [];

  (function buildLattice() {
    var ringCount = 12;
    for (var i = 0; i < ringCount; i++) {
      var a = (i / ringCount) * Math.PI * 2;
      var elev = Math.sin(a * 2) * 0.42;
      var rad = 1.0 + (i % 2 === 0 ? 0.14 : -0.1);
      var col = i % 3 === 0 ? PALETTE.purple : (i % 3 === 1 ? PALETTE.blue : PALETTE.cyan);
      NODES.push({
        x: Math.cos(a) * rad,
        y: Math.sin(a) * rad * 0.82,
        z: elev,
        size: i % 2 === 0 ? 11.5 : 8.5,
        color: col,
        phase: i * 0.52
      });
    }

    /* Inner secondary coordination nodes */
    var innerCount = 6;
    for (var j = 0; j < innerCount; j++) {
      var b = (j / innerCount) * Math.PI * 2 + 0.35;
      NODES.push({
        x: Math.cos(b) * 0.68,
        y: Math.sin(b) * 0.58,
        z: (j % 2 === 0 ? 0.64 : -0.64),
        size: 7.2,
        color: j % 2 === 0 ? PALETTE.blue : PALETTE.purple,
        phase: j * 1.05
      });
    }

    /* Connect outer ring & inner polyhedral coordination bonds */
    for (var m = 0; m < ringCount; m++) {
      EDGES.push([m, (m + 1) % ringCount]);
      if (m % 2 === 0) EDGES.push([m, (m + 2) % ringCount]);
      EDGES.push([m, ringCount + (Math.floor(m / 2) % innerCount)]);
    }
    for (var n = 0; n < innerCount; n++) {
      EDGES.push([ringCount + n, ringCount + ((n + 1) % innerCount)]);
    }
  })();

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth || 1280;
    H = window.innerHeight || 720;
    canvas.width = Math.round(W * DPR);
    canvas.height = Math.round(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
  }

  function rgba(rgb, a) {
    return 'rgba(' + rgb[0] + ',' + rgb[1] + ',' + rgb[2] + ',' + a.toFixed(3) + ')';
  }

  function drawGlassSphere(x, y, radius, rgb, alpha, depthNorm) {
    if (radius <= 0.5 || alpha <= 0.01) return;

    /* Outer soft ambient glow */
    var halo = ctx.createRadialGradient(x, y, radius * 0.2, x, y, radius * 2.1);
    halo.addColorStop(0, rgba(rgb, alpha * 0.22));
    halo.addColorStop(1, rgba(rgb, 0));
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(x, y, radius * 2.1, 0, Math.PI * 2);
    ctx.fill();

    /* Translucent 3D glass sphere body with realistic light falloff */
    var hx = x - radius * 0.34;
    var hy = y - radius * 0.34;
    var grad = ctx.createRadialGradient(hx, hy, radius * 0.08, x, y, radius);
    grad.addColorStop(0, 'rgba(255, 255, 255,' + Math.min(0.95, alpha * 0.96).toFixed(3) + ')');
    grad.addColorStop(0.28, rgba(PALETTE.cyan, alpha * 0.55));
    grad.addColorStop(0.66, rgba(rgb, alpha * (0.68 + depthNorm * 0.16)));
    grad.addColorStop(1, rgba(PALETTE.navy, alpha * 0.42));

    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(x, y, radius, 0, Math.PI * 2);
    ctx.fill();

    /* Crisp subtle glass rim highlight */
    ctx.strokeStyle = 'rgba(255, 255, 255,' + (alpha * 0.48).toFixed(3) + ')';
    ctx.lineWidth = 0.8;
    ctx.stroke();
  }

  function render(now) {
    if (stopped) return;

    var elapsed = now - startTime;
    if (!exiting) {
      setBar(progress + (targetProgress - progress) * 0.08);
    }

    ctx.clearRect(0, 0, W, H);

    var scene1T = Math.min(1, elapsed / 420);
    var scene2T = reduceMotion ? 1 : Math.min(1, Math.max(0, (elapsed - 120) / 720));
    var tSec = reduceMotion ? 0.8 : elapsed * 0.001;

    /* 1. Floating ambient particles + proximity molecular bonds */
    var maxLinkDist = Math.min(145, Math.max(85, Math.min(W, H) * 0.17));
    var ptsPx = [];

    for (var i = 0; i < particles.length; i++) {
      var pt = particles[i];
      if (!reduceMotion) {
        pt.x += pt.vx;
        pt.y += pt.vy;
        if (pt.x < -0.05) pt.x = 1.05;
        if (pt.x > 1.05) pt.x = -0.05;
        if (pt.y < -0.05) pt.y = 1.05;
        if (pt.y > 1.05) pt.y = -0.05;
      }
      var sx = pt.x * W;
      var sy = pt.y * H;
      ptsPx.push(sx, sy);

      var pulse = 0.65 + 0.35 * Math.sin(tSec * 1.4 + pt.phase);
      ctx.fillStyle = rgba(pt.color, scene1T * 0.48 * pulse);
      ctx.beginPath();
      ctx.arc(sx, sy, pt.r, 0, Math.PI * 2);
      ctx.fill();
    }

    ctx.lineWidth = 0.85;
    for (var a = 0; a < particles.length; a++) {
      var ax = ptsPx[a * 2];
      var ay = ptsPx[a * 2 + 1];
      for (var b = a + 1; b < particles.length; b++) {
        var bx = ptsPx[b * 2];
        var by = ptsPx[b * 2 + 1];
        var dx = ax - bx;
        var dy = ay - by;
        var d2 = dx * dx + dy * dy;
        if (d2 < maxLinkDist * maxLinkDist) {
          var dist = Math.sqrt(d2);
          var linkA = (1 - dist / maxLinkDist) * 0.14 * scene1T;
          ctx.strokeStyle = rgba(PALETTE.purple, linkA);
          ctx.beginPath();
          ctx.moveTo(ax, ay);
          ctx.lineTo(bx, by);
          ctx.stroke();
        }
      }
    }

    /* 2. 3D rotating molecular crystal structure */
    var cx = W * 0.5;
    var cy = H * 0.5;
    var latticeRadius = Math.min(W * 0.42, H * 0.39, 310);
    if (W < 640) latticeRadius = Math.min(W * 0.44, H * 0.32, 185);
    var scale = latticeRadius * (0.88 + 0.12 * scene2T);

    var rotY = tSec * 0.24;
    var rotX = 0.28 + Math.sin(tSec * 0.18) * 0.12;
    var cosY = Math.cos(rotY), sinY = Math.sin(rotY);
    var cosX = Math.cos(rotX), sinX = Math.sin(rotX);

    var projected = new Array(NODES.length);
    for (var n = 0; n < NODES.length; n++) {
      var node = NODES[n];
      var nx = node.x;
      var ny = node.y + Math.sin(tSec * 0.9 + node.phase) * 0.035;
      var nz = node.z;

      var x1 = nx * cosY - nz * sinY;
      var z1 = nx * sinY + nz * cosY;
      var y2 = ny * cosX - z1 * sinX;
      var z2 = ny * sinX + z1 * cosX;

      var persp = 3.2 / (3.2 - z2);
      projected[n] = {
        sx: cx + x1 * scale * persp,
        sy: cy + y2 * scale * persp,
        z: z2,
        persp: persp,
        node: node
      };
    }

    /* Draw thin connecting chemical bonds sorted by average depth */
    var sortedEdges = EDGES.slice().sort(function (e1, e2) {
      return (projected[e1[0]].z + projected[e1[1]].z) - (projected[e2[0]].z + projected[e2[1]].z);
    });

    for (var ei = 0; ei < sortedEdges.length; ei++) {
      var p1 = projected[sortedEdges[ei][0]];
      var p2 = projected[sortedEdges[ei][1]];
      var avgZ = (p1.z + p2.z) * 0.5;
      var depthFactor = Math.max(0.2, Math.min(1, (avgZ + 1.1) / 2.2));
      var edgeAlpha = scene2T * (0.09 + depthFactor * 0.22);

      var bondGrad = ctx.createLinearGradient(p1.sx, p1.sy, p2.sx, p2.sy);
      bondGrad.addColorStop(0, rgba(PALETTE.purple, edgeAlpha));
      bondGrad.addColorStop(0.5, rgba(PALETTE.blue, edgeAlpha * 1.15));
      bondGrad.addColorStop(1, rgba(PALETTE.purple, edgeAlpha));

      ctx.strokeStyle = bondGrad;
      ctx.lineWidth = 0.9 + depthFactor * 0.85;
      ctx.beginPath();
      ctx.moveTo(p1.sx, p1.sy);
      ctx.lineTo(p2.sx, p2.sy);
      ctx.stroke();
    }

    /* Draw translucent 3D spheres sorted back-to-front */
    var sortedNodes = projected.slice().sort(function (aNode, bNode) {
      return aNode.z - bNode.z;
    });

    var sizeScale = W < 640 ? 0.72 : 1;
    for (var ni = 0; ni < sortedNodes.length; ni++) {
      var item = sortedNodes[ni];
      var depthN = Math.max(0, Math.min(1, (item.z + 1.1) / 2.2));
      var sphereR = item.node.size * item.persp * sizeScale * (0.7 + 0.3 * scene2T);
      var sphereA = scene2T * (0.34 + depthN * 0.52);
      drawGlassSphere(item.sx, item.sy, sphereR, item.node.color, sphereA, depthN);
    }

    if (!reduceMotion && !stopped) {
      rafId = requestAnimationFrame(render);
    }
  }

  resize();
  window.addEventListener('resize', resize, { passive: true });
  render(performance.now());
})();
