/* eslint-disable react-hooks/immutability -- imperative canvas force-sim:
   simState is mutated every animation frame by design */
'use client';

import { useCallback, useEffect, useState } from 'react';
import type { FC } from 'react';

type NodeRow = [string, string, boolean, number, string];
interface GraphData {
  nodes: NodeRow[];
  edges: [number, number][];
}

interface SimNode {
  x: number;
  y: number;
  vx: number;
  vy: number;
  r: number;
  seed: boolean;
  cited: number;
}

interface SimState {
  nodes: SimNode[];
  rows: NodeRow[];
  edges: [number, number][];
  adj: number[][];
  scale: number;
  tx: number;
  ty: number;
  hoverIdx: number;
  focusIdx: number;
  itersDone: number;
  colors: {
    seed: string;
    ref: string;
    edge: string;
    edgeHot: string;
  } | null;
}

// Module-level mutable sim state — the canvas loop mutates it every frame,
// so it must not live in React state or refs.
let simState: SimState | null = null;

const ITERATIONS = 140;
const REPULSE = 14000;
const SPRING_K = 0.015;
const REST = 110;
const GRAVITY = 0.015;
const COOLING = 0.99;

const BASE = process.env.NODE_ENV === 'production' ? '/ploras' : '';
const DATA_URL = `${BASE}/data/graph.json`;

const cssVar = (name: string, fallback: string) =>
  getComputedStyle(document.documentElement)
    .getPropertyValue(name)
    .trim() || fallback;

const readColors = () => ({
  seed: cssVar('--color-primary', '#8B5CF6'),
  ref: cssVar('--color-info', '#6FA8F5'),
  edge: 'rgba(127,127,127,0.10)',
  edgeHot: cssVar('--color-primary', '#8B5CF6'),
});

const CitationGraph: FC = () => {
  const canvasRef = useCallback((el: HTMLCanvasElement | null) => {
    canvasRefCb(el);
  }, []);
  const wrapRef = useCallback((el: HTMLDivElement | null) => {
    wrapRefCb(el);
  }, []);
  const [status, setStatus] = useState('Loading citation graph…');
  const [stats, setStats] = useState({ nodes: 0, edges: 0, seeds: 0 });
  const [rows, setRows] = useState<NodeRow[]>([]);
  const [hover, setHover] = useState<{
    x: number;
    y: number;
    node: NodeRow;
  } | null>(null);
  const [query, setQuery] = useState('');
  const [matches, setMatches] = useState<number[]>([]);

  const toScreen = useCallback((wx: number, wy: number): [number, number] => {
    const s = simState;
    if (!s) return [0, 0];
    return [wx * s.scale + s.tx, wy * s.scale + s.ty];
  }, []);

  const draw = useCallback(() => {
    const canvas = canvasEl;
    const s = simState;
    if (!canvas || !s?.colors) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    const dpr = window.devicePixelRatio || 1;
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const { scale, tx, ty } = s;
    const hi = s.hoverIdx;
    const fi = s.focusIdx;
    const hot = new Set<number>();
    if (hi >= 0) {
      hot.add(hi);
      for (const j of s.adj[hi]) hot.add(j);
    }
    if (fi >= 0) {
      hot.add(fi);
      for (const j of s.adj[fi]) hot.add(j);
    }
    const anyHot = hi >= 0 || fi >= 0;

    ctx.lineWidth = 0.6;
    for (const [a, b] of s.edges) {
      const na = s.nodes[a];
      const nb = s.nodes[b];
      const dim = anyHot && !hot.has(a) && !hot.has(b);
      ctx.strokeStyle = dim ? s.colors.edge : s.colors.edgeHot;
      ctx.globalAlpha = dim ? 0.3 : 0.55;
      ctx.beginPath();
      ctx.moveTo(na.x * scale + tx, na.y * scale + ty);
      ctx.lineTo(nb.x * scale + tx, nb.y * scale + ty);
      ctx.stroke();
    }
    ctx.globalAlpha = 1;

    for (let i = 0; i < s.nodes.length; i++) {
      const n = s.nodes[i];
      const [sx, sy] = toScreen(n.x, n.y);
      if (sx < -20 || sy < -20 || sx > w + 20 || sy > h + 20) continue;
      const isHot = hot.has(i);
      const dimmed = anyHot && !isHot;
      ctx.globalAlpha = dimmed ? 0.2 : 1;
      ctx.fillStyle = n.seed ? s.colors.seed : s.colors.ref;
      ctx.beginPath();
      ctx.arc(sx, sy, Math.max(1.6, n.r * Math.sqrt(scale)), 0, Math.PI * 2);
      ctx.fill();
      if (n.seed || isHot) {
        ctx.strokeStyle = s.colors.seed;
        ctx.lineWidth = n.seed ? 1 : 1.6;
        ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;
  }, [toScreen]);

  const step = useCallback(() => {
    const s = simState;
    if (!s) return;
    const n = s.nodes.length;
    const alpha = Math.pow(COOLING, s.itersDone);

    for (let i = 0; i < n; i++) {
      const a = s.nodes[i];
      for (let j = i + 1; j < n; j++) {
        const b = s.nodes[j];
        let dx = a.x - b.x;
        let dy = a.y - b.y;
        let d2 = dx * dx + dy * dy;
        if (d2 < 1) {
          dx = Math.random() - 0.5;
          dy = Math.random() - 0.5;
          d2 = 1;
        }
        const f = (REPULSE * alpha) / d2;
        const d = Math.sqrt(d2);
        const fx = (dx / d) * f;
        const fy = (dy / d) * f;
        a.vx += fx;
        a.vy += fy;
        b.vx -= fx;
        b.vy -= fy;
      }
    }
    for (const [a, b] of s.edges) {
      const na = s.nodes[a];
      const nb = s.nodes[b];
      const dx = nb.x - na.x;
      const dy = nb.y - na.y;
      const d = Math.max(Math.sqrt(dx * dx + dy * dy), 0.01);
      const f = ((d - REST) / d) * SPRING_K * alpha;
      na.vx += dx * f;
      na.vy += dy * f;
      nb.vx -= dx * f;
      nb.vy -= dy * f;
    }
    for (const nd of s.nodes) {
      nd.vx -= nd.x * GRAVITY * alpha;
      nd.vy -= nd.y * GRAVITY * alpha;
      nd.vx *= 0.82;
      nd.vy *= 0.82;
      nd.x += nd.vx;
      nd.y += nd.vy;
    }
    s.itersDone++;
  }, []);

  const fitView = useCallback(() => {
    const s = simState;
    if (!s || !canvasEl) return;
    let minX = Infinity,
      minY = Infinity,
      maxX = -Infinity,
      maxY = -Infinity;
    for (const nd of s.nodes) {
      minX = Math.min(minX, nd.x);
      minY = Math.min(minY, nd.y);
      maxX = Math.max(maxX, nd.x);
      maxY = Math.max(maxY, nd.y);
    }
    const pad = 60;
    const w = canvasEl.clientWidth - pad * 2;
    const h = canvasEl.clientHeight - pad * 2;
    s.scale = Math.min(w / (maxX - minX || 1), h / (maxY - minY || 1));
    s.tx = canvasEl.clientWidth / 2 - ((minX + maxX) / 2) * s.scale;
    s.ty = canvasEl.clientHeight / 2 - ((minY + maxY) / 2) * s.scale;
  }, []);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      const res = await fetch(DATA_URL);
      if (!res.ok) throw new Error(`graph.json: HTTP ${res.status}`);
      const data: GraphData = await res.json();
      if (cancelled) return;

      const sims: SimNode[] = data.nodes.map((r) => {
        const seed = r[2];
        const cited = r[3];
        const ang = Math.random() * Math.PI * 2;
        const rad = seed ? Math.random() * 60 : 100 + Math.random() * 700;
        return {
          x: Math.cos(ang) * rad,
          y: Math.sin(ang) * rad,
          vx: 0,
          vy: 0,
          r: seed ? 4.5 : 1.8 + Math.min(5.5, Math.log10(cited + 1) * 1.6),
          seed,
          cited,
        };
      });
      const adj: number[][] = data.nodes.map(() => []);
      for (const [a, b] of data.edges) {
        adj[a].push(b);
        adj[b].push(a);
      }
      simState = {
        nodes: sims,
        rows: data.nodes,
        edges: data.edges,
        adj,
        scale: 1,
        tx: 0,
        ty: 0,
        hoverIdx: -1,
        focusIdx: -1,
        itersDone: 0,
        colors: readColors(),
      };
      setRows(data.nodes);
      setStats({
        nodes: data.nodes.length,
        edges: data.edges.length,
        seeds: data.nodes.filter((r) => r[2]).length,
      });

      const CHUNK = 4;
      const loop = () => {
        const s = simState;
        if (!s || cancelled) return;
        for (let i = 0; i < CHUNK && s.itersDone < ITERATIONS; i++) step();
        draw();
        if (s.itersDone < ITERATIONS) {
          requestAnimationFrame(loop);
        } else {
          fitView();
          draw();
          setStatus('');
        }
      };
      requestAnimationFrame(loop);
    })().catch((e) => {
      if (!cancelled) setStatus(`Failed to load graph: ${e}`);
    });
    return () => {
      cancelled = true;
    };
  }, [draw, step, fitView]);

  // interactions — attached once, read simState lazily
  useEffect(() => {
    const canvas = canvasEl;
    const wrap = wrapEl;
    if (!canvas || !wrap) return;

    let dragging = false;
    let lastX = 0;
    let lastY = 0;

    const pick = (mx: number, my: number): number => {
      const s = simState;
      if (!s) return -1;
      const rect = canvas.getBoundingClientRect();
      const px = mx - rect.left;
      const py = my - rect.top;
      let best = -1;
      let bestD = 14;
      for (let i = 0; i < s.nodes.length; i++) {
        const n = s.nodes[i];
        const [sx, sy] = toScreen(n.x, n.y);
        const d = Math.hypot(sx - px, sy - py) - n.r;
        if (d < bestD) {
          bestD = d;
          best = i;
        }
      }
      return best;
    };

    const onMove = (e: MouseEvent) => {
      const s = simState;
      if (!s) return;
      if (dragging) {
        s.tx += e.clientX - lastX;
        s.ty += e.clientY - lastY;
        lastX = e.clientX;
        lastY = e.clientY;
        draw();
        return;
      }
      const idx = pick(e.clientX, e.clientY);
      s.hoverIdx = idx;
      if (idx >= 0) {
        setHover({
          x: e.clientX - wrap.getBoundingClientRect().left,
          y: e.clientY - wrap.getBoundingClientRect().top,
          node: s.rows[idx],
        });
      } else {
        setHover(null);
      }
      draw();
    };
    const onDown = (e: MouseEvent) => {
      dragging = true;
      lastX = e.clientX;
      lastY = e.clientY;
    };
    const onUp = () => {
      dragging = false;
    };
    const onWheel = (e: WheelEvent) => {
      const s = simState;
      if (!s) return;
      e.preventDefault();
      const rect = canvas.getBoundingClientRect();
      const px = e.clientX - rect.left;
      const py = e.clientY - rect.top;
      const factor = e.deltaY < 0 ? 1.12 : 1 / 1.12;
      const ns = Math.min(Math.max(s.scale * factor, 0.05), 12);
      const k = ns / s.scale;
      s.tx = px - (px - s.tx) * k;
      s.ty = py - (py - s.ty) * k;
      s.scale = ns;
      draw();
    };
    const onLeave = () => {
      const s = simState;
      if (s) s.hoverIdx = -1;
      setHover(null);
      draw();
    };

    canvas.addEventListener('mousemove', onMove);
    canvas.addEventListener('mousedown', onDown);
    window.addEventListener('mouseup', onUp);
    canvas.addEventListener('wheel', onWheel, { passive: false });
    canvas.addEventListener('mouseleave', onLeave);
    return () => {
      canvas.removeEventListener('mousemove', onMove);
      canvas.removeEventListener('mousedown', onDown);
      window.removeEventListener('mouseup', onUp);
      canvas.removeEventListener('wheel', onWheel);
      canvas.removeEventListener('mouseleave', onLeave);
    };
  }, [draw, toScreen]);

  // re-resolve colors when theme changes
  useEffect(() => {
    const obs = new MutationObserver(() => {
      if (simState) {
        simState.colors = readColors();
        draw();
      }
    });
    obs.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme'],
    });
    return () => obs.disconnect();
  }, [draw]);

  const onSearch = (q: string) => {
    setQuery(q);
    if (!q.trim() || !simState) {
      setMatches([]);
      return;
    }
    const needle = q.toLowerCase();
    const found: number[] = [];
    simState.rows.forEach((r, i) => {
      if (found.length < 8 && r[1].toLowerCase().includes(needle)) found.push(i);
    });
    setMatches(found);
  };

  const focusNode = (idx: number) => {
    const s = simState;
    if (!s || !canvasEl) return;
    s.focusIdx = idx;
    const n = s.nodes[idx];
    const [sx, sy] = toScreen(n.x, n.y);
    s.tx = canvasEl.clientWidth / 2 - sx * s.scale;
    s.ty = canvasEl.clientHeight / 2 - sy * s.scale;
    setQuery('');
    setMatches([]);
    draw();
  };

  const resetView = () => {
    const s = simState;
    if (!s) return;
    s.focusIdx = -1;
    s.hoverIdx = -1;
    setHover(null);
    fitView();
    draw();
  };

  return (
    <div ref={wrapRef} className="relative h-[75vh] w-full overflow-hidden">
      <canvas
        ref={canvasRef}
        className="absolute inset-0 h-full w-full cursor-grab active:cursor-grabbing"
      />

      <div className="border-base-300 bg-base-100/85 absolute top-4 left-4 flex flex-col gap-2 rounded-xl border p-3 text-xs backdrop-blur">
        <div className="text-base-content font-semibold">
          {stats.nodes.toLocaleString()} works · {stats.edges.toLocaleString()}{' '}
          citations
        </div>
        <div className="flex items-center gap-2">
          <span className="bg-primary inline-block h-2.5 w-2.5 rounded-full" />
          <span className="text-base-content/70">
            PLORAS publications ({stats.seeds})
          </span>
        </div>
        <div className="flex items-center gap-2">
          <span className="bg-info inline-block h-2.5 w-2.5 rounded-full opacity-70" />
          <span className="text-base-content/70">
            Cited references — size = citation count
          </span>
        </div>
        <div className="flex gap-2 pt-1">
          <input
            type="search"
            value={query}
            onChange={(e) => onSearch(e.target.value)}
            placeholder="Search papers…"
            className="input input-bordered input-xs w-44"
          />
          <button type="button" onClick={resetView} className="btn btn-ghost btn-xs">
            Reset
          </button>
        </div>
        {matches.length > 0 && (
          <ul className="max-h-40 w-64 overflow-auto">
            {matches.map((i) => {
              const row = rows[i];
              if (!row) return null;
              return (
                <li key={row[0]}>
                  <button
                    type="button"
                    onClick={() => focusNode(i)}
                    className="text-primary hover:bg-base-200 block w-full truncate rounded px-1.5 py-1 text-left text-[11px]">
                    {row[1] || row[0]}
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>

      {status && (
        <div className="text-base-content/60 absolute inset-0 flex items-center justify-center text-sm">
          {status}
        </div>
      )}

      {hover && (
        <div
          className="border-base-300 bg-base-100 pointer-events-none absolute z-10 max-w-xs rounded-xl border p-3 text-xs shadow-lg"
          style={{ left: hover.x + 14, top: hover.y + 14 }}>
          <div className="text-base-content font-semibold leading-snug">
            {hover.node[1] || hover.node[0]}
          </div>
          {hover.node[4] && (
            <div className="text-base-content/60 mt-0.5 truncate">
              {hover.node[4]}
            </div>
          )}
          <div className="text-base-content/50 mt-1 flex items-center gap-2">
            {hover.node[2] && (
              <span className="bg-primary/15 text-primary rounded px-1.5 py-0.5 text-[10px] font-bold">
                PLORAS
              </span>
            )}
            <span>{hover.node[3].toLocaleString()} citations</span>
          </div>
          <div className="text-base-content/40 mt-1 truncate font-mono text-[10px]">
            {hover.node[0]}
          </div>
        </div>
      )}
    </div>
  );
};

// DOM element handles — assigned by callback refs, read lazily by the sim.
let canvasEl: HTMLCanvasElement | null = null;
let wrapEl: HTMLDivElement | null = null;
const canvasRefCb = (el: HTMLCanvasElement | null) => {
  canvasEl = el;
};
const wrapRefCb = (el: HTMLDivElement | null) => {
  wrapEl = el;
};

export default CitationGraph;
