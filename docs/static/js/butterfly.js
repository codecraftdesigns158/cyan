/**
 * CYAN DEMI-FINE JEWELRY — 3D Living Butterfly Flight Engine
 * ==========================================================
 * • Natural, slow, synchronized descent:
 *     - The page slowly moves with the butterfly at an unhurried, majestic pace.
 *     - Phase 1 (0.0s – 1.3s): Butterfly lifts off and climbs in Hero (page stays at top).
 *     - Phase 2 (1.3s – 5.6s): Butterfly swoops down along S-curve; page slowly scrolls
 *       down in continuous lockstep with the butterfly.
 *     - Phase 3 (5.6s – 6.2s): Butterfly glides in and lands softly on top of the black neck stand.
 * • Zero animation while scrolling back: 100% natural, frictionless normal page scroll.
 * • Authentic biological flutter-and-glide wing kinematics.
 */

(function () {
  'use strict';

  function init() {
    const heroSection    = document.getElementById('hero-section');
    const pendantSection = document.getElementById('pendant-showcase-section');
    const rootEl         = document.getElementById('butterfly-3d');
    const rigEl          = document.getElementById('butterfly-rig');
    const wingLeftEl     = document.getElementById('wing-bracket-left');
    const wingRightEl    = document.getElementById('wing-bracket-right');
    const surfaceLeft    = document.getElementById('wing-surface-left');
    const surfaceRight   = document.getElementById('wing-surface-right');
    const bodyEl         = document.getElementById('butterfly-body');
    const landTarget     = document.getElementById('butterfly-land-target');
    const exploreBtn     = document.querySelector('.btn-explore');

    if (!rootEl || !wingLeftEl || !wingRightEl) {
      return;
    }

    /* ─── Screen Dimensions & Responsive Offsets ─── */
    let W = window.innerWidth;
    let H = window.innerHeight;
    let halfW = (W <= 768) ? 60 : 82;
    let halfH = (W <= 768) ? 53 : 73;

    function onResize() {
      W = window.innerWidth;
      H = window.innerHeight;
      halfW = (W <= 768) ? 60 : 82;
      halfH = (W <= 768) ? 53 : 73;
    }
    window.addEventListener('resize', onResize, { passive: true });

    /* Target scroll position centering the pendant showcase in view */
    function getTargetScroll() {
      if (!pendantSection) return H;
      const pTop = pendantSection.offsetTop;
      const pHeight = pendantSection.offsetHeight;
      return Math.max(100, Math.round(pTop - Math.max(0, (H - pHeight) / 2)));
    }

    /* ─── S-Curve Flight Path Waypoints (from user reference sketch) ─── */
    const WAYPOINTS = [
      { x: 0.67, y: 0.44 }, // [0] Perched on orchid flower near lady in hero
      { x: 0.73, y: 0.28 }, // [1] Liftoff: climbs upward and slightly right
      { x: 0.86, y: 0.21 }, // [2] High right glide across hero
      { x: 0.93, y: 0.38 }, // [3] Deep arc around right margin
      { x: 0.78, y: 0.52 }, // [4] Sweeping downward across center
      { x: 0.48, y: 0.60 }, // [5] Cuts across center toward left
      { x: 0.22, y: 0.70 }, // [6] Deep curve into lower-left
      { x: 0.17, y: 0.82 }, // [7] Loop around bottom-left
      { x: 0.34, y: 0.88 }, // [8] Turning back toward center
      { x: 0.50, y: 0.85 }, // [9] Aligning with center landing axis
    ];

    function catmullRom(p0, p1, p2, p3, t) {
      const t2 = t * t;
      const t3 = t2 * t;
      return {
        x: 0.5 * ((2 * p1.x) + (-p0.x + p2.x) * t + (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t2 + (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t3),
        y: 0.5 * ((2 * p1.y) + (-p0.y + p2.y) * t + (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t2 + (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t3),
      };
    }

    const LUT = [];
    const LUT_SIZE = 400;
    (function buildLUT() {
      const pts = [WAYPOINTS[0], ...WAYPOINTS, WAYPOINTS[WAYPOINTS.length - 1]];
      const segs = pts.length - 3;
      const perSeg = Math.floor(LUT_SIZE / segs);
      for (let s = 0; s < segs; s++) {
        for (let i = 0; i < perSeg; i++) {
          LUT.push(catmullRom(pts[s], pts[s + 1], pts[s + 2], pts[s + 3], i / perSeg));
        }
      }
      LUT.push(WAYPOINTS[WAYPOINTS.length - 1]);
    })();

    function getSplinePos(t) {
      const clamped = Math.max(0, Math.min(1, t));
      const idx = Math.min(LUT.length - 1, Math.floor(clamped * (LUT.length - 1)));
      return LUT[idx];
    }

    function getSplineTangent(t) {
      const dt = 0.02;
      const a = getSplinePos(Math.max(0, t - dt));
      const b = getSplinePos(Math.min(1, t + dt));
      return Math.atan2((b.y - a.y) * H, (b.x - a.x) * W) * (180 / Math.PI);
    }

    /* ─── Story Journey & Flight State Machine ───
       States: 'hero' | 'flying-down' | 'landed'
       (Zero animation on scroll-up: 100% natural native scrolling!) */
    let state = (window.scrollY > 200) ? 'landed' : 'hero';
    let flightProgress = (state === 'landed') ? 1.0 : 0.0;
    let flightStartTime = 0;
    // 6.2 seconds: serene, slow, dreamlike tempo where page glides with butterfly
    const FLIGHT_DURATION = 6200;

    let timeInFlight = 0.0;
    let currentX = W * 0.67;
    let currentY = H * 0.44;

    function triggerFlyDown() {
      if (state === 'flying-down' || state === 'landed') return;
      state = 'flying-down';
      flightStartTime = performance.now();
      timeInFlight = 0.0;
    }

    /* ─── Scroll & Gesture Coordination ───
       Only scrolling DOWN from the very top triggers the synchronized flight.
       Scrolling back up has ZERO animation — completely natural native scroll! */
    let touchStartY = 0;

    window.addEventListener('wheel', function (e) {
      if (state === 'hero' && window.scrollY <= 20 && e.deltaY > 0) {
        e.preventDefault();
        triggerFlyDown();
        return;
      }
      if (state === 'flying-down') {
        e.preventDefault();
        return;
      }
      // When landed: zero interception, completely normal scroll everywhere!
    }, { passive: false });

    window.addEventListener('touchstart', function (e) {
      if (e.touches.length > 0) {
        touchStartY = e.touches[0].clientY;
      }
    }, { passive: true });

    window.addEventListener('touchmove', function (e) {
      if (e.touches.length === 0) return;
      const touchY = e.touches[0].clientY;
      const deltaY = touchStartY - touchY;

      if (state === 'hero' && window.scrollY <= 20 && deltaY > 15) {
        e.preventDefault();
        triggerFlyDown();
      } else if (state === 'flying-down') {
        e.preventDefault();
      }
    }, { passive: false });

    window.addEventListener('keydown', function (e) {
      if (['ArrowDown', 'PageDown', ' '].includes(e.key) && state === 'hero' && window.scrollY <= 20) {
        e.preventDefault();
        triggerFlyDown();
      }
    });

    if (exploreBtn) {
      exploreBtn.addEventListener('click', function (e) {
        if (state === 'hero') {
          e.preventDefault();
          triggerFlyDown();
        }
      });
    }

    /* Passive scroll listener for normal page navigation and scrolling back up */
    window.addEventListener('scroll', function () {
      if (state === 'flying-down') return;

      const targetScroll = getTargetScroll();
      if (window.scrollY <= 40) {
        state = 'hero';
        flightProgress = 0.0;
      } else if (window.scrollY >= targetScroll * 0.75) {
        state = 'landed';
        flightProgress = 1.0;
      }
    }, { passive: true });

    /* ─── Main Animation Loop (GPU-Accelerated 60/120fps) ─── */
    let lastTime = performance.now();

    function render(now) {
      const deltaMs = Math.min(32, now - lastTime);
      const dt = deltaMs / 1000;
      lastTime = now;

      const targetScroll = getTargetScroll();

      /* 1. Advance Downward Flight & Slowly Scroll Page in Unison with Butterfly */
      if (state === 'flying-down') {
        timeInFlight += dt;
        const elapsed = now - flightStartTime;
        const rawT = Math.min(1.0, elapsed / FLIGHT_DURATION);

        // Smooth cubic progress curve for butterfly
        flightProgress = rawT * rawT * (3 - 2 * rawT);

        /* CHOREOGRAPHY:
           • Phase 1 (rawT: 0.00 -> 0.20, ~1.2s):
             Butterfly lifts off and climbs upward in Hero. Page stays at top (scrollY = 0).
           • Phase 2 (rawT: 0.20 -> 0.90, ~4.3s):
             Butterfly swoops down along S-curve.
             Page slowly moves down continuously with the butterfly!
           • Phase 3 (rawT: 0.90 -> 1.00, ~0.7s):
             Page arrives smoothly at pendant showcase.
             Butterfly glides in and lands softly on top of black neck stand! */
        if (rawT < 0.20) {
          window.scrollTo(0, 0);
        } else if (rawT < 0.90) {
          const scrollProgress = (rawT - 0.20) / (0.90 - 0.20);
          // Ultra-smooth continuous slow descent
          const scrollEase = scrollProgress * scrollProgress * (3 - 2 * scrollProgress);
          window.scrollTo(0, Math.round(targetScroll * scrollEase));
        } else {
          window.scrollTo(0, targetScroll);
        }

        if (rawT >= 1.0) {
          state = 'landed';
          flightProgress = 1.0;
          window.scrollTo(0, targetScroll);
        }
      }

      /* 2. Read Exact Live Position of Top Rim of Black Neck Stand */
      let neckTopX = W * 0.5;
      let neckTopY = H * 0.42;
      if (landTarget) {
        const r = landTarget.getBoundingClientRect();
        neckTopX = r.left + r.width / 2;
        neckTopY = r.top + r.height / 2;
      }

      /* 3. Biological Wing Kinematics: Organic Flutter-and-Glide */
      const isResting = (state === 'hero');
      const isLanded  = (state === 'landed');
      const inFlight  = (state === 'flying-down');

      let wingFold  = 54; // Angle in degrees: 0 = flat spread, +70 = folded up towards viewer
      let bodyLift  = 0;  // Vertical aerodynamic lift bobbing (px)
      let aeroTwist = 0;  // Aeroelastic tip flex

      if (isResting) {
        // Peaceful breathing perched on hero orchid flower
        const breath = Math.sin(now * 0.0018);
        wingFold = 56 + breath * 7;
        bodyLift = breath * 1.5;
        aeroTwist = 0;
      } else if (isLanded) {
        // Peaceful breathing perched on top of the black neck stand
        const breath = Math.sin(now * 0.0018);
        wingFold = 54 + breath * 6;
        bodyLift = breath * 1.5;
        aeroTwist = 0;
      } else {
        /* IN FLIGHT: Authentic burst-and-glide flight pattern
           • Period = 1.35s
           • 0.00s -> 0.70s: Active flutter burst (2 light wing beats, generates lift)
           • 0.70s -> 1.35s: Effortless aerodynamic glide (wings in dihedral V-shape) */
        const burstPeriod = 1.35;
        const cycleTime = timeInFlight % burstPeriod;

        if (cycleTime < 0.70) {
          // FLUTTER: 2 light, lively wing beats
          const beatPhase = (cycleTime / 0.70) * Math.PI * 4;
          const stroke = (1 - Math.cos(beatPhase)) * 0.5;
          wingFold = -4 + stroke * 66; // folds up to +62° on upstroke, dips to -4° on downstroke
          bodyLift = -Math.sin(beatPhase) * 12; // 12px vertical lift bobbing
          aeroTwist = Math.cos(beatPhase) * 9;
        } else {
          // GLIDE: Floating serenely on air currents
          const glideP = (cycleTime - 0.70) / 0.65;
          wingFold = 25 + Math.sin(glideP * Math.PI) * 5; // soft dihedral V-angle
          bodyLift = Math.sin(glideP * Math.PI) * 4;
          aeroTwist = 1.5;
        }

        // Deceleration flare upon touchdown approach
        if (flightProgress > 0.88) {
          const landBrake = (flightProgress - 0.88) / 0.12;
          wingFold = wingFold * (1 - landBrake) + 54 * landBrake;
          bodyLift *= (1 - landBrake);
        }
      }

      /* Apply Correct 3D Wing Transforms (Folds UP Towards Viewer) */
      wingLeftEl.style.transform  = `rotateY(${-wingFold.toFixed(2)}deg)`;
      wingRightEl.style.transform = `rotateY(${wingFold.toFixed(2)}deg)`;

      // Dynamic Aeroelastic Tip Flexing
      surfaceLeft.style.transform  = `rotateZ(${(-wingFold * 0.07).toFixed(2)}deg) rotateX(${aeroTwist.toFixed(2)}deg)`;
      surfaceRight.style.transform = `rotateZ(${(wingFold * 0.07).toFixed(2)}deg) rotateX(${aeroTwist.toFixed(2)}deg)`;

      // Center Anatomical Body Heave & Micro-bobbing
      bodyEl.style.transform = `translateX(-50%) translateY(${bodyLift.toFixed(2)}px)`;

      /* 4. Trajectory & Atmospheric Micro-Drift Calculation */
      let targetX = W * 0.67;
      let targetY = H * 0.44;

      if (isResting) {
        // Resting on hero orchid flower (moves naturally with hero scroll)
        targetX = W * 0.67;
        targetY = (H * 0.44) - (window.scrollY * 0.9);
      } else if (isLanded) {
        // Perched securely on top of the black neck stand!
        // Moves naturally with neck stand if user scrolls further down
        targetX = neckTopX;
        targetY = neckTopY;
      } else {
        // S-Curve Flight Path
        const splinePt = getSplinePos(flightProgress);
        const flightX = splinePt.x * W;
        const flightY = splinePt.y * H;

        // Organic atmospheric air drift
        const microDriftX = Math.sin(timeInFlight * 2.5) * 8 + Math.cos(timeInFlight * 4.2) * 4;
        const microDriftY = Math.sin(timeInFlight * 2.0) * 6 + bodyLift;

        if (flightProgress < 0.72) {
          targetX = flightX + microDriftX;
          targetY = flightY + microDriftY;
        } else {
          // Smooth glide approach into neck stand collar rim
          const blendT = (flightProgress - 0.72) / 0.28;
          const ease = blendT * blendT * (3 - 2 * blendT); // smoothstep
          const fromX = flightX + microDriftX * (1 - ease);
          const fromY = flightY + microDriftY * (1 - ease);
          targetX = fromX + (neckTopX - fromX) * ease;
          targetY = fromY + (neckTopY - fromY) * ease;
        }
      }

      // Smooth position interpolation with physical inertia
      const followRate = inFlight ? 0.09 : 0.16;
      currentX += (targetX - currentX) * followRate;
      currentY += (targetY - currentY) * followRate;

      rootEl.style.transform = `translate3d(${(currentX - halfW).toFixed(2)}px, ${(currentY - halfH).toFixed(2)}px, 0)`;

      /* 5. Spatial Attitude (Heading, Banking, Dynamic Pitch) */
      let heading = 0;
      let bank    = 0;
      let pitch   = 0;
      let scale   = 0.82;

      if (inFlight) {
        const tangent = getSplineTangent(flightProgress);
        heading = (tangent - 90) * 0.32;
        bank    = Math.sin(flightProgress * Math.PI * 2.5) * 14;
        const climbAngle = Math.min(12, Math.max(-10, (targetY - currentY) * 0.6));
        pitch = climbAngle + (bodyLift * 0.4);
        scale = 0.80 + flightProgress * 0.14;
      } else if (isLanded) {
        heading = -4;
        bank    = 0;
        pitch   = 4;
        scale   = 0.72; // Resting calmly on top of the black neck stand
      } else {
        heading = 6;
        bank    = -3;
        pitch   = -2;
        scale   = 0.82; // Resting calmly on hero orchid
      }

      rigEl.style.transform = `rotateZ(${(heading + bank).toFixed(2)}deg) rotateX(${pitch.toFixed(2)}deg) scale(${scale.toFixed(2)})`;

      requestAnimationFrame(render);
    }

    requestAnimationFrame(render);
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
