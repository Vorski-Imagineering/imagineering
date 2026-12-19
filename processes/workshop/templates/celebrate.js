/* {{The workshop's name}}: its celebration, on the last slide. Only choices live here; the animation is
   celebrate-engine.js beside the page, copied unchanged. plan-workshop writes this file for each closing
   workshop: never a copy of another workshop's, never a library.

   Points swirl in and draw the logo, it turns once, then it bursts into the motif behind the words.
   Freeze a moment for a screenshot with ?cele-t=<seconds> in the address. */
WS_CELEBRATE({
  // The logo: a picture beside the page (the theme's or the project's), drawn by its inked pixels.
  logo: '{{logo}}',
  colors: {
    // The logo's points: the theme's ink, or the logo's own colour.
    mark: '{{mark colour}}',
    // One point in five, and the motif's highlights: the theme's accent.
    accent: '{{accent colour}}'
  },
  // What the logo bursts into, drawn from the workshop's subject: 'spiral' (golden-angle, a growing thing),
  // 'orbits' (three tilted rings, people or parts moving together), or a short function of its own:
  //   function (i, n, rng) { return [x, y, z]; }   // where point i of n settles, about -2 to 2
  motif: {{motif}},
  // A number of its own, so this workshop's scatter is not another's.
  seed: {{seed, a number such as the workshop's date, 20261218}}
});
