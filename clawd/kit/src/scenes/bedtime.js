// bedtime.js: AI Dad Hacks #1 clip. Clawd reads a glowing bedtime book; a story spark drifts to the window moon;
// Clawd gets sleepy. 6 s, one shot. All action sits inside x 480..1440 so a centre-square crop keeps it.
(() => {
  const WALL = '#2A2F63', FLOOR = '#3B3570', WARM = '#FFD27A', MOON = '#E9A23B';
  const G = 900, u = 40, CX = 860;
  const tTurn = 1.6, tIdea = 2.1, tRise = 2.7, tHome = 3.8, tLove = 4.4, tSleep = 5.0;
  const moonAt = [1290, 260];

  function room(t, moonK) {
    boilSeed('wall');
    paint(rectPts(-300, -300, W + 600, H + 600), { wash: WALL, ink: null });
    paint(ellPts(620, 520, 480, 400, 30, 8), { fill: '#46407E', fillOp: 120, bleed: .25, tex: .5, ink: null });   // lamp-lit wall
    boilSeed('lamp');
    glow(470, 470, 300, WARM, .55 + .05 * Math.sin(t * 2));
    paint(rectPts(455, 520, 30, 380, 1), { wash: '#6B5A8E', ink: PAL.ink, sw: .9 });                              // lamp pole
    paint([[380, 520], [560, 520], [520, 420], [420, 420]], { wash: '#F2C27A', fill: WARM, fillOp: 90, ink: PAL.ink, sw: 1 });  // shade
    boilSeed('window');
    paint(ellPts(...moonAt, 150, 150, 34, 1.5), { wash: '#1B1F48', fill: '#26306A', fillOp: 120, ink: PAL.ink, sw: 1.4 });
    inkLine([[moonAt[0] - 150, moonAt[1]], [moonAt[0] + 150, moonAt[1]]], .9, PAL.ink, 'ink', 0);
    inkLine([[moonAt[0], moonAt[1] - 150], [moonAt[0], moonAt[1] + 150]], .9, PAL.ink, 'ink', 0);
    for (let i = 0; i < 6; i++) {   // stars in the window, each on its own clock
      boilSeed('wstar' + i);
      const a = hash(i) * TAU, r = 40 + 95 * hash(i + 9), tw = .6 + .4 * Math.sin(t * (2 + hash(i + 3) * 2) + i) + 1.2 * moonK * Math.exp(-(((t - tHome) * 3) ** 2));
      paint(starPts(moonAt[0] + Math.cos(a) * r, moonAt[1] + Math.sin(a) * r, 5 * tw, .35, 4), { wash: PAL.cream, washOp: Math.min(255, 140 + 90 * tw), ink: null });
    }
    boilSeed('moon');
    glow(moonAt[0] + 20, moonAt[1] - 10, 120 + 160 * moonK, '#FFE0A0', .35 + .65 * moonK);
    const rock = .08 * Math.sin(t * 1.6);
    push(); translate(moonAt[0] + 20, moonAt[1] - 10); rotate(rock);
    paint([...through([[-10, -70], [-60, -30], [-62, 30], [-20, 70], [40, 72]]), ...through([[40, 72], [-8, 40], [-18, 0], [-6, -40], [-10, -70]]).slice(1)],
          { wash: MOON, fill: '#FFD27A', fillOp: 60 + 120 * moonK, ink: PAL.ink, sw: 1 });
    inkLine([[-48, 4], [-38, 12], [-28, 6]], .8, PAL.ink, 'ink', .6);   // its sleepy eye
    pop();
    boilSeed('floor');
    paint(rectPts(-300, G - 30, W + 600, 500, 3), { wash: FLOOR, fill: '#2C2858', fillOp: 120, bleed: .06, tex: .6, ink: null });
    inkLine([[-200, G - 28], [W / 2, G - 34], [W + 200, G - 26]], 1, PAL.ink, 'ink', .5);
    boilSeed('rug');
    paint(ellPts(CX + 40, G + 30, 420, 70, 30, 2), { wash: '#C96B5A', fill: '#E2735A', fillOp: 80, ink: PAL.ink, sw: .8 });
  }

  // the book, drawn at the right arm tip; open → page turns at tTurn
  function book(t) {
    return (u0, sw) => {
      const uu = u0 * 1.5;
      const k = ease(seg(t, tTurn, tTurn + .45));
      glow(uu * 1.6, -uu * .4, uu * (4.2 + .4 * Math.sin(t * 5)) * (1 + .5 * Math.exp(-(((t - tTurn - .4) * 4) ** 2))), WARM, .9);
      paint([[0, 0], [uu * 1.7, -uu * .5], [uu * 1.7, uu * 1.6], [0, uu * 2.1]], { wash: PAL.cream, fill: '#FFE9B8', fillOp: 90, ink: PAL.ink, sw });   // left page
      paint([[0, 0], [-uu * 1.7, -uu * .5], [-uu * 1.7, uu * 1.6], [0, uu * 2.1]], { wash: PAL.cream, fill: '#FFE9B8', fillOp: 90, ink: PAL.ink, sw });  // right page
      if (k > 0 && k < 1) {   // the turning page sweeps over the spine on an arc
        const x = lerp(uu * 1.7, -uu * 1.7, k), lift = Math.sin(k * Math.PI) * uu * 1.1;
        paint([[0, 0], [x, -uu * .5 - lift], [x, uu * 1.6 - lift], [0, uu * 2.1]], { wash: '#FFF8E8', ink: PAL.ink, sw: sw * .8 });
      }
      for (let i = 0; i < 3; i++) for (const s of [-1, 1]) inkLine([[s * uu * .35, uu * (.25 + i * .45)], [s * uu * 1.4, uu * (i * .45)]], sw * .5, '#B49A7A', 'inkfine', 0);   // lines of text, unreadable
    };
  }

  function shot(t, lt, dur) {
    const moonK = seg(t, tHome - .1, tHome + .35) * (1 - .4 * seg(t, tHome + .8, dur));
    camBegin(CX + 120 * seg(t, tRise, tHome) * .5, kf(t, [[0, 600], [tRise, 590], [tHome, 520], [tLove, 560]]), kf(t, [[0, 1.02], [tRise, 1.06], [tHome, 1.0], [dur, 1.08]]));
    room(t, moonK);

    // Clawd: reading (happy) → idea → watching the spark go (eyes lead) → love → sleepy yawn
    const mood = emotions(t, [[0, 'happy', { lookX: .6, lookY: .4 }], [tIdea, 'idea', { lookX: .5, lookY: .1 }],
                              [tRise + .15, 'hopeful', { lookX: .6, lookY: -.6 }], [tLove, 'love', { lookX: .5, lookY: -.5 }],
                              [tSleep, 'sleepy']]);
    const nod = t < tIdea ? .15 * Math.sin(t * 5) : 0;   // a little reading bob
    const reach = t > tRise && t < tLove ? .5 * ease(seg(t, tRise, tRise + .4)) * (1 - ease(seg(t, tHome + .3, tLove))) : 0;
    const armR = lerp(.55, .95, ease(seg(t, tRise, tRise + .4))) - .4 * ease(seg(t, tSleep, tSleep + .5));
    clawd(CX, G, u, { ...mood, view: 'q', dy: (mood.dy || 0) + nod * .2, aR: armR, aL: (mood.aL ?? .2) + reach, armR: book(t) });

    // the spark: lifts out of the book on an arc to the moon, trailing tiny sparkles
    if (t > tRise - .1 && t < tHome + .05) {
      boilSeed('spark');
      const from = [CX + u * 7.2, G - u * 8.2], k = easeOut(seg(t, tRise - .1, tHome)), p = arcPt(from, [moonAt[0] - 10, moonAt[1] + 20], 220, k);
      for (let i = 1; i < 7; i++) { const q = arcPt(from, [moonAt[0] - 10, moonAt[1] + 20], 220, Math.max(0, k - i * .05)); paint(starPts(q[0] + jit(3), q[1], 9 - i, .3, 4), { wash: PAL.cream, washOp: 200 - i * 25, ink: null }); }
      glow(p[0], p[1], 110, WARM, 1);
      paint(starPts(p[0], p[1], 34, .45, 5, t * 4), { wash: '#FFE27A', fill: PAL.cream, fillOp: 90, ink: PAL.ink, sw: .8 });
    }
    camEnd();
    if (lt < .6) iris(W / 2, H / 2 + 40, lerp(0, 1300, easeIn(lt / .6)), PAL.night);
    boilSeed('fadeout');
    if (lt > dur - .35) paint(rectPts(-60, -60, W + 120, H + 120), { wash: PAL.night, washOp: 255 * ease(seg(lt, dur - .35, dur)), ink: null });
  }

  shots([[0, shot]]);
})();
