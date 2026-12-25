// The drawings on the cover, 560 by 400. references/fields.json says which drawing and color a field gets.
const COVERS = (() => {
  const K = '#141312', W = '#fff';
  const box = (x, y, w, h, fill, more = '') => `<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${fill}" ${more}/>`;
  const dot = (x, y, r, fill, more = '') => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${more}/>`;
  const path = (d, fill = 'none', more = '') => `<path d="${d}" fill="${fill}" ${more}/>`;
  const pen = (w = 9) => `stroke="${K}" stroke-width="${w}"`;
  const times = (n, f) => Array.from({ length: n }, (_, k) => f(k)).join('');

  return {
    // Two columns of blocks, linked. One block has no link.
    links: () => {
      const y = n => 18 + n * 76;
      return [0, 1, 0, 2, 4].map((a, b) => path(`M168 ${y(a) + 30}C280 ${y(a) + 30} 280 ${y(b) + 30} 392 ${y(b) + 30}`, 'none', pen())).join('') +
        times(5, k => k === 3 ? box(2, y(k) + 2, 166, 56, 'none', pen(4)) : box(0, y(k), 170, 60, K)) +
        times(5, k => box(390, y(k), 170, 60, W));
    },
    // Two people talking, one line at a time.
    speech: () =>
      path('M0 20H350V190H110L60 240V190H0Z', K) +
      box(36, 62, 210, 20, W) + box(36, 98, 270, 20, W) + box(36, 134, 130, 20, W) +
      path('M210 216H560V350H500V396L450 350H210Z', W) +
      box(246, 254, 270, 20, K) + box(246, 290, 170, 20, K),
    // A table with a place for everyone, one still free.
    table: () =>
      times(8, k => {
        const a = (k * 45 - 90) * Math.PI / 180, x = 280 + 158 * Math.cos(a), y = 200 + 158 * Math.sin(a);
        return k === 1 ? dot(x, y, 35, 'none', pen(5)) : dot(x, y, 38, k % 2 ? W : K);
      }) + dot(280, 200, 92, K) + dot(280, 200, 40, W),
    // The basic shapes, and what you build with them.
    shapes: () =>
      box(0, 220, 180, 180, K) + path('M0 220L90 40L180 220Z', W) +
      path('M200 400V310A90 90 0 0 1 380 310V400Z', W) + dot(290, 130, 70, K) +
      box(404, 44, 152, 152, 'none', pen()) + path('M404 196L556 44', 'none', pen()) +
      box(400, 220, 160, 80, K) + box(400, 320, 160, 80, W),
    // Orbits around one centre.
    orbits: () =>
      [60, 118, 176].map(r => dot(280, 200, r, 'none', pen(r === 118 ? 5 : 9))).join('') + dot(280, 200, 30, K) +
      dot(322, 158, 17, W) + dot(178, 259, 25, W) + dot(404, 76, 36, W) + dot(128, 112, 22, K) + dot(300, 375, 15, K),
    // Books on a shelf, one leaning.
    books: () =>
      box(0, 380, 560, 20, K) + box(20, 90, 70, 290, K) + box(98, 40, 52, 340, W) + box(158, 130, 84, 250, K) +
      box(250, 70, 40, 310, W) + box(298, 110, 64, 270, K) + `<g transform="rotate(-17 372 380)">${box(388, 96, 62, 284, W)}</g>` +
      box(36, 130, 38, 12, W) + box(36, 152, 38, 12, W) + box(174, 180, 52, 60, W) + box(98, 90, 52, 14, K) + box(98, 320, 52, 14, K),
  };
})();
