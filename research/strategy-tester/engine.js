/* Opening range breakout engine for the Strategy stress tester.
   Works in the browser (window.ORB) and in Node (module.exports).
   Prices are Int32 in 0.01-point units, 390 one-minute bars per day from 9:30 New York time. */
(function (root) {
  const NB = 390;
  function h32(x) { x |= 0; x = Math.imul(x ^ (x >>> 16), 0x7feb352d); x = Math.imul(x ^ (x >>> 15), 0x846ca68b); return (x ^ (x >>> 16)) >>> 0; }
  function rnd(seed, day, k) { return h32(h32(Math.imul(seed + 1, 0x9E3779B1) ^ day) ^ Math.imul(k + 1, 0x85ebca6b)) / 4294967296; }

  // Box size per day for a given box length (cents), and 20-day trailing median (previous days only).
  const boxCache = new Map();
  function boxInfo(bars, nDays, box) {
    if (boxCache.has(box)) return boxCache.get(box);
    const size = new Float64Array(nDays), hi = new Float64Array(nDays), lo = new Float64Array(nDays), med = new Float64Array(nDays);
    for (let d = 0; d < nDays; d++) {
      let H = -Infinity, L = Infinity, o = d * NB * 4;
      for (let i = 0; i < box; i++) { const b = o + i * 4; if (bars[b + 1] > H) H = bars[b + 1]; if (bars[b + 2] < L) L = bars[b + 2]; }
      hi[d] = H; lo[d] = L; size[d] = H - L;
      if (d >= 20) { const w = Array.from(size.subarray(d - 20, d)).sort((a, b) => a - b); med[d] = (w[9] + w[10]) / 2; } else med[d] = NaN;
    }
    const r = { size, hi, lo, med }; boxCache.set(box, r); return r;
  }

  // Which days pass the day filters (box size ratio, first-Friday skip). Returns Uint8Array.
  function eligible(data, p, from, to) {
    const { bars, days } = data, bi = boxInfo(bars, days.length, p.box), ok = new Uint8Array(days.length);
    for (let d = from; d < to; d++) {
      if (bi.size[d] <= 0) continue;
      const m = bi.med[d];
      if (!isNaN(m) && m > 0) {
        const r = bi.size[d] / m;
        if (p.minBox > 0 && r < p.minBox) continue;
        if (p.maxBox < 4 && r > p.maxBox) continue;
      }
      if (p.skipNFP && days[d].wd === 4 && +days[d].d.slice(8, 10) <= 7) continue;
      ok[d] = 1;
    }
    return ok;
  }

  // Simulate one trade. mode: null = breakout rules; {dir, at} = random baseline entry at bar `at` open.
  function tradeDay(data, p, d, bi, rand) {
    const B = data.bars, o0 = d * NB * 4, H = bi.hi[d], L = bi.lo[d], size = bi.size[d];
    const slip = Math.round(p.slip * 100 * p.costMult), spread = p.spread * 100 * p.costMult, buf = p.buf * 100;
    const start = Math.max(p.box, p.obeyOpen ? 15 : 0), cut = Math.min(p.cutoff, NB - 1), exitAt = Math.min(p.exitMin, NB) - 1;
    let dir = 0, i = -1, entry = 0;
    if (!rand) {
      const up = H + buf, dn = L - buf;
      for (let k = start; k < cut && k <= exitAt; k++) {
        const b = o0 + k * 4, op = B[b], hh = B[b + 1], ll = B[b + 2];
        const u = p.dir !== -1 && hh >= up, w = p.dir !== 1 && ll <= dn;
        if (!u && !w) continue;
        if (u && w) dir = (op >= up) ? 1 : (op <= dn) ? -1 : (up - op <= op - dn ? 1 : -1);
        else dir = u ? 1 : -1;
        i = k; entry = dir === 1 ? Math.max(op, up) + slip : Math.min(op, dn) - slip;
        break;
      }
      if (i < 0) return null;
    } else {
      if (rand.at > exitAt) return null;
      dir = rand.dir; i = rand.at; entry = B[o0 + i * 4] + dir * slip;
    }
    const stopDist = p.stopFrac * size;
    let stop = rand ? entry - dir * stopDist : (dir === 1 ? H - stopDist : L + stopDist);
    let risk = dir * (entry - stop);
    if (risk <= 0) { risk = Math.max(1, stopDist); stop = entry - dir * risk; }
    const tgt = p.target > 0 ? entry + dir * p.target * risk : NaN;
    let exit = NaN, why = '';
    // entry bar: only the stop is checked (worst case)
    { const b = o0 + i * 4, ll = B[b + 2], hh = B[b + 1];
      if ((dir === 1 && ll <= stop) || (dir === -1 && hh >= stop)) { exit = stop - dir * slip; why = 'stop'; } }
    for (let k = i + 1; isNaN(exit) && k <= exitAt; k++) {
      const b = o0 + k * 4, op = B[b], hh = B[b + 1], ll = B[b + 2];
      if (dir === 1 ? op <= stop : op >= stop) { exit = op - dir * slip; why = 'gap'; break; }
      if (dir === 1 ? ll <= stop : hh >= stop) { exit = stop - dir * slip; why = 'stop'; break; }
      if (!isNaN(tgt) && (dir === 1 ? hh >= tgt : ll <= tgt)) { exit = tgt; why = 'target'; break; }
    }
    if (isNaN(exit)) { exit = B[o0 + exitAt * 4 + 3] - dir * slip; why = 'time'; }
    const pts = dir * (exit - entry) - spread;
    return { d, dir, i, r: pts / risk, pts: pts / 100, risk: risk / 100, why };
  }

  function stats(trades) {
    let gw = 0, gl = 0, w = 0, cum = 0, peak = 0, dd = 0, streak = 0, ws = 0, pts = 0;
    for (const t of trades) {
      if (t.r > 0) { gw += t.r; w++; streak = 0; } else { gl -= t.r; streak++; if (streak > ws) ws = streak; }
      cum += t.r; pts += t.pts; if (cum > peak) peak = cum; if (peak - cum > dd) dd = peak - cum;
    }
    const n = trades.length;
    return { n, win: n ? w / n * 100 : 0, pf: gl > 0 ? gw / gl : (gw > 0 ? 99 : 0), totR: cum, avgR: n ? cum / n : 0, ddR: dd, maxLoss: ws, pts };
  }

  function run(data, p, from, to) {
    const bi = boxInfo(data.bars, data.days.length, p.box), ok = eligible(data, p, from, to), trades = [];
    for (let d = from; d < to; d++) if (ok[d]) { const t = tradeDay(data, p, d, bi, null); if (t) trades.push(t); }
    const byYear = {};
    for (const t of trades) { const y = data.days[t.d].d.slice(0, 4); (byYear[y] = byYear[y] || []).push(t); }
    const years = {}; for (const y in byYear) years[y] = stats(byYear[y]);
    const why = {}; for (const t of trades) why[t.why] = (why[t.why] || 0) + 1;
    return { trades, s: stats(trades), years, why, ok };
  }

  // Random-entry baseline: same days traded, random side and random entry minute, same stop size, target and exit.
  function baseline(data, p, res, seeds) {
    const bi = boxInfo(data.bars, data.days.length, p.box), start = Math.max(p.box, p.obeyOpen ? 15 : 0);
    const cut = Math.min(p.cutoff, NB - 1), span = Math.max(1, cut - start), pfs = [], tots = [], curves = [];
    const days = res.trades.map(t => t.d);
    for (let s = 0; s < seeds; s++) {
      const tr = [], curve = new Float64Array(days.length); let c = 0;
      days.forEach((d, j) => {
        const dir = p.dir !== 0 ? p.dir : (rnd(s, d, 0) < 0.5 ? 1 : -1);
        const t = tradeDay(data, p, d, bi, { dir, at: start + Math.floor(rnd(s, d, 1) * span) });
        if (t) { tr.push(t); c += t.r; } curve[j] = c;
      });
      const st = stats(tr); pfs.push(st.pf); tots.push(st.totR); curves.push(curve);
    }
    const real = res.s.pf, beat = pfs.filter(x => x < real).length / seeds * 100;
    const band = days.map((_, j) => { const col = curves.map(c => c[j]).sort((a, b) => a - b); return [col[Math.floor(0.05 * (seeds - 1))], col[Math.floor(0.5 * (seeds - 1))], col[Math.floor(0.95 * (seeds - 1))]]; });
    const sp = pfs.slice().sort((a, b) => a - b);
    return { beat, pfMed: sp[Math.floor(seeds / 2)], pf95: sp[Math.floor(0.95 * (seeds - 1))], band };
  }

  const api = { NB, run, baseline, stats, boxInfo, eligible, tradeDay, clearCache: () => boxCache.clear() };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.ORB = api;
})(typeof self !== 'undefined' ? self : this);
