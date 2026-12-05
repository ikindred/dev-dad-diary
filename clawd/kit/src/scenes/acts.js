// acts.js: the Clawd act library for AI Dad Hacks. Clawd alone, no background (render with --alpha), centred.
// Six 8-second acts back to back: act i runs from 8*i to 8*i+8. Each act opens with its beat in the first ~3 s and
// then settles into a living idle (feel() keeps moving), so it can sit under scenes of any length up to 8 s.
//   0 wave    hop in, wave hello, happy idle
//   1 droop   bored → sad → dizzy (energy running out)
//   2 think   thinking (looking up-right) → idea → excited hop
//   3 read    reading a book (happy) → page turn → starstruck → love
//   4 sleepy  sleepy, settling lower, zzz
//   5 cheer   waving goodbye → proud
(() => {
  const X = 960, G = 1000, u = 60, LEN = 8;
  const ACTS = ['wave', 'droop', 'think', 'read', 'sleepy', 'cheer'];

  const book = (lt) => (u0, sw) => {
    const uu = u0 * 1.4, k = ease(seg(lt, 2.2, 2.65));
    paint([[0, 0], [uu * 1.7, -uu * .5], [uu * 1.7, uu * 1.6], [0, uu * 2.1]], { wash: PAL.cream, fill: '#FFE9B8', fillOp: 90, ink: PAL.ink, sw });
    paint([[0, 0], [-uu * 1.7, -uu * .5], [-uu * 1.7, uu * 1.6], [0, uu * 2.1]], { wash: PAL.cream, fill: '#FFE9B8', fillOp: 90, ink: PAL.ink, sw });
    if (k > 0 && k < 1) {
      const x = lerp(uu * 1.7, -uu * 1.7, k), lift = Math.sin(k * Math.PI) * uu * 1.1;
      paint([[0, 0], [x, -uu * .5 - lift], [x, uu * 1.6 - lift], [0, uu * 2.1]], { wash: '#FFF8E8', ink: PAL.ink, sw: sw * .8 });
    }
    for (let i = 0; i < 3; i++) for (const s of [-1, 1]) inkLine([[s * uu * .35, uu * (.25 + i * .45)], [s * uu * 1.4, uu * (i * .45)]], sw * .5, '#B49A7A', 'inkfine', 0);
  };

  const ACT = {
    wave(t) {
      const mood = emotions(t, [[0, 'excited'], [2.6, 'happy']]), hop = jump(t, .15, .7, 2.2);
      return [mood, { dy: hop.dy, sq: hop.sq, aL: t > .9 && t < 3.4 ? 1.2 + .5 * Math.sin((t - .9) * 12) : (mood.aL ?? .2) }];
    },
    droop(t) {
      const mood = emotions(t, [[0, 'bored', { lookX: -.4 }], [1.6, 'sad'], [3.2, 'dizzy']]);
      return [mood, { aL: -.6, aR: -.6, dy: .3 * seg(t, 1.6, 3.2) }];
    },
    think(t) {
      const mood = emotions(t, [[0, 'thinking', { lookX: .8, lookY: -.3 }], [2.4, 'idea', { lookX: .6 }], [3.2, 'excited', { lookX: .6 }]]), hop = jump(t, 3.15, 3.6, 1.4);
      return [mood, { view: 'q', dy: hop.dy, sq: hop.sq, aR: t > 3.2 ? 1.3 : .3 }];
    },
    read(t) {
      const mood = emotions(t, [[0, 'happy', { lookX: .6, lookY: .4 }], [3.0, 'starstruck', { lookX: .5, lookY: .2 }], [4.6, 'love']]);
      return [mood, { view: 'q', aR: .7, armR: book(t), dy: t < 3 ? .12 * Math.sin(t * 5) : 0 }];
    },
    sleepy(t) {
      const mood = emotions(t, [[0, 'sleepy']]);
      return [mood, { aL: -.4, aR: -.4, sq: .08 * seg(t, 0, 1.5) }];
    },
    cheer(t) {
      const mood = emotions(t, [[0, 'happy'], [2.6, 'proud']]);
      return [mood, { aL: t < 2.6 ? 1.2 + .5 * Math.sin(t * 11) : (mood.aL ?? .4) }];
    },
  };

  function act(t, lt) {
    const name = ACTS[Math.min(ACTS.length - 1, Math.floor(t / LEN))], at = t - Math.floor(t / LEN) * LEN;
    const [mood, pose] = ACT[name](at);
    clawd(X, G, u, { ...mood, ...pose, dy: (mood.dy || 0) + (pose.dy || 0), sq: (mood.sq || 0) + (pose.sq || 0) });
  }
  shots([[0, act]]);
})();
