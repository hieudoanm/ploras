'use client';

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import type { FC } from 'react';
import * as d3 from 'd3';

type NodeRow = [string, string, boolean, number, string];
interface GraphData {
  nodes: NodeRow[];
  edges: [number, number][];
}

interface SimNode extends d3.SimulationNodeDatum {
  idx: number;
  row: NodeRow;
  seed: boolean;
  cited: number;
  r: number;
}

interface SimLink extends d3.SimulationLinkDatum<SimNode> {
  source: SimNode;
  target: SimNode;
}

// Level 0: PLORAS publications + citation edges among them.
// Level 1: the full seed + direct-reference graph.
const buildView = (
  data: GraphData,
  level: 0 | 1,
): { nodes: NodeRow[]; edges: [number, number][] } => {
  if (level === 1) return { nodes: data.nodes, edges: data.edges };
  const remap = new Map<number, number>();
  const nodes: NodeRow[] = [];
  data.nodes.forEach((row, i) => {
    if (row[2]) {
      remap.set(i, nodes.length);
      nodes.push(row);
    }
  });
  const edges: [number, number][] = [];
  for (const [a, b] of data.edges) {
    const na = remap.get(a);
    const nb = remap.get(b);
    if (na !== undefined && nb !== undefined) edges.push([na, nb]);
  }
  return { nodes, edges };
};

const BASE = process.env.NODE_ENV === 'production' ? '/ploras' : '';
const DATA_URL = `${BASE}/data/graph.json`;

const CitationGraph: FC = () => {
  const wrapRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const gRef = useRef<SVGGElement>(null);
  const nodesRef = useRef<SimNode[]>([]);
  const zoomRef = useRef<d3.ZoomBehavior<SVGSVGElement, unknown> | null>(null);

  const [status, setStatus] = useState('Loading citation graph…');
  const [level, setLevel] = useState<0 | 1>(0);
  const [data, setData] = useState<GraphData | null>(null);
  const [hover, setHover] = useState<{
    x: number;
    y: number;
    row: NodeRow;
    seed: boolean;
  } | null>(null);
  const [query, setQuery] = useState('');
  const [matches, setMatches] = useState<SimNode[]>([]);

  const stats = useMemo(() => {
    if (!data) return { nodes: 0, edges: 0, seeds: 0 };
    const view = buildView(data, level);
    return {
      nodes: view.nodes.length,
      edges: view.edges.length,
      seeds: view.nodes.filter((r) => r[2]).length,
    };
  }, [data, level]);

  // Fetch once.
  useEffect(() => {
    let cancelled = false;
    (async () => {
      const res = await fetch(DATA_URL);
      if (!res.ok) throw new Error(`graph.json: HTTP ${res.status}`);
      const json: GraphData = await res.json();
      if (!cancelled) setData(json);
    })().catch((e) => {
      if (!cancelled) setStatus(`Failed to load graph: ${e}`);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  const fitViewToNodes = useCallback((nodes: SimNode[]) => {
    const svgEl = svgRef.current;
    const zb = zoomRef.current;
    if (!svgEl || !zb || nodes.length === 0) return;
    let minX = Infinity,
      minY = Infinity,
      maxX = -Infinity,
      maxY = -Infinity;
    for (const n of nodes) {
      const x = n.x ?? 0;
      const y = n.y ?? 0;
      minX = Math.min(minX, x);
      minY = Math.min(minY, y);
      maxX = Math.max(maxX, x);
      maxY = Math.max(maxY, y);
    }
    const w = svgEl.clientWidth;
    const h = svgEl.clientHeight;
    const pad = 80;
    const k = Math.min(
      (w - pad * 2) / (maxX - minX || 1),
      (h - pad * 2) / (maxY - minY || 1),
      3,
    );
    const t = d3.zoomIdentity
      .translate(w / 2 - ((minX + maxX) / 2) * k, h / 2 - ((minY + maxY) / 2) * k)
      .scale(k);
    d3.select(svgEl).transition().duration(600).call(zb.transform, t);
  }, []);

  // (Re)build simulation + SVG elements when data or level changes.
  useEffect(() => {
    const svgEl = svgRef.current;
    const gEl = gRef.current;
    if (!data || !svgEl || !gEl) return;

    const view = buildView(data, level);
    const nodes: SimNode[] = view.nodes.map((row, i) => {
      const seed = row[2];
      const cited = row[3];
      const ang = Math.random() * Math.PI * 2;
      const rad = seed ? Math.random() * 60 : 100 + Math.random() * 700;
      return {
        idx: i,
        row,
        seed,
        cited,
        r: seed ? 5 : 2 + Math.min(5, Math.log10(cited + 1) * 1.5),
        x: Math.cos(ang) * rad,
        y: Math.sin(ang) * rad,
      };
    });
    nodesRef.current = nodes;

    const links: SimLink[] = view.edges.map(([a, b]) => ({
      source: nodes[a],
      target: nodes[b],
    }));

    const adj: number[][] = nodes.map(() => []);
    for (const l of links) {
      adj[l.source.idx].push(l.target.idx);
      adj[l.target.idx].push(l.source.idx);
    }

    const g = d3.select(gEl);
    g.selectAll('*').remove();

    const linkSel = g
      .append('g')
      .attr('class', 'links')
      .selectAll<SVGLineElement, SimLink>('line')
      .data(links)
      .join('line')
      .attr('stroke', 'rgba(127,127,127,0.12)')
      .attr('stroke-width', 0.6)
      .style('pointer-events', 'none');

    const nodeSel = g
      .append('g')
      .attr('class', 'nodes')
      .selectAll<SVGCircleElement, SimNode>('circle')
      .data(nodes)
      .join('circle')
      .attr('class', 'sim-node')
      .attr('r', (d) => d.r)
      .attr(
        'fill',
        (d) =>
          `var(${d.seed ? '--color-primary' : '--color-info'}, ${
            d.seed ? '#8B5CF6' : '#6FA8F5'
          })`,
      )
      .attr('stroke', (d) => (d.seed ? 'var(--color-primary, #8B5CF6)' : 'none'))
      .attr('stroke-width', (d) => (d.seed ? 1.2 : 0))
      .attr('opacity', 0.9)
      .style('cursor', 'pointer');

    let hot: Set<number> | null = null;
    const applyHot = () => {
      if (!hot) {
        linkSel.attr('stroke', 'rgba(127,127,127,0.12)').attr('opacity', 1);
        nodeSel.attr('opacity', 0.9);
        return;
      }
      linkSel
        .attr('stroke', (d) =>
          hot!.has(d.source.idx) && hot!.has(d.target.idx)
            ? 'var(--color-primary, #8B5CF6)'
            : 'rgba(127,127,127,0.12)',
        )
        .attr('opacity', (d) =>
          hot!.has(d.source.idx) || hot!.has(d.target.idx) ? 1 : 0.15,
        );
      nodeSel.attr('opacity', (d) => (hot!.has(d.idx) ? 1 : 0.2));
    };

    nodeSel
      .on('mouseover', (event, d) => {
        hot = new Set([d.idx, ...adj[d.idx]]);
        applyHot();
        const wrap = wrapRef.current;
        if (wrap) {
          const rect = wrap.getBoundingClientRect();
          setHover({
            x: event.clientX - rect.left,
            y: event.clientY - rect.top,
            row: d.row,
            seed: d.seed,
          });
        }
      })
      .on('mousemove', (event) => {
        const wrap = wrapRef.current;
        if (wrap) {
          const rect = wrap.getBoundingClientRect();
          setHover((h) =>
            h
              ? { ...h, x: event.clientX - rect.left, y: event.clientY - rect.top }
              : h,
          );
        }
      })
      .on('mouseout', () => {
        hot = null;
        applyHot();
        setHover(null);
      });

    const sim = d3
      .forceSimulation<SimNode>(nodes)
      .force(
        'link',
        d3
          .forceLink<SimNode, SimLink>(links)
          .id((d) => d.idx)
          .distance((d) => (d.source.seed || d.target.seed ? 70 : 110))
          .strength(0.5),
      )
      .force('charge', d3.forceManyBody<SimNode>().strength(-120).distanceMax(500))
      .force('collide', d3.forceCollide<SimNode>().radius((d) => d.r + 2))
      .force('center', d3.forceCenter(0, 0).strength(0.04))
      .alphaDecay(0.025)
      .on('tick', () => {
        linkSel
          .attr('x1', (d) => d.source.x ?? 0)
          .attr('y1', (d) => d.source.y ?? 0)
          .attr('x2', (d) => d.target.x ?? 0)
          .attr('y2', (d) => d.target.y ?? 0);
        nodeSel.attr('cx', (d) => d.x ?? 0).attr('cy', (d) => d.y ?? 0);
      })
      .on('end', () => setStatus(''));

    // Drag nodes (event.x/y are already in sim coordinates — d3.pointer
    // inverts the ancestor zoom transform).
    nodeSel.call(
      d3
        .drag<SVGCircleElement, SimNode>()
        .on('start', (event) => {
          if (!event.active) sim.alphaTarget(0.3).restart();
          event.subject.fx = event.subject.x ?? 0;
          event.subject.fy = event.subject.y ?? 0;
        })
        .on('drag', (event) => {
          event.subject.fx = event.x;
          event.subject.fy = event.y;
        })
        .on('end', (event) => {
          if (!event.active) sim.alphaTarget(0);
          event.subject.fx = null;
          event.subject.fy = null;
        }),
    );

    const raf = requestAnimationFrame(() => setStatus('Laying out…'));
    const fitTimer = window.setTimeout(() => {
      fitViewToNodes(nodes);
    }, 1500);

    return () => {
      cancelAnimationFrame(raf);
      window.clearTimeout(fitTimer);
      sim.stop();
      g.selectAll('*').remove();
    };
  }, [data, level, fitViewToNodes]);

  // Zoom behavior — attached once.
  useEffect(() => {
    const svgEl = svgRef.current;
    const gEl = gRef.current;
    if (!svgEl || !gEl) return;
    const zb = d3
      .zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.05, 12])
      .filter((event) => {
        const t = event.target as Element;
        return !event.ctrlKey && event.button === 0 && t.tagName !== 'circle';
      })
      .on('zoom', (event) => {
        d3.select(gEl).attr('transform', event.transform.toString());
      });
    zoomRef.current = zb;
    d3.select(svgEl).call(zb);
    return () => {
      d3.select(svgEl).on('.zoom', null);
      zoomRef.current = null;
    };
  }, []);

  const onSearch = (q: string) => {
    setQuery(q);
    if (!q.trim()) {
      setMatches([]);
      return;
    }
    const needle = q.toLowerCase();
    setMatches(
      nodesRef.current
        .filter((n) => n.row[1].toLowerCase().includes(needle))
        .slice(0, 8),
    );
  };

  const focusNode = (node: SimNode) => {
    const svgEl = svgRef.current;
    const zb = zoomRef.current;
    if (!svgEl || !zb || node.x == null || node.y == null) return;
    const w = svgEl.clientWidth;
    const h = svgEl.clientHeight;
    const k = Math.max(1.5, d3.zoomTransform(svgEl).k);
    const t = d3.zoomIdentity
      .translate(w / 2 - node.x * k, h / 2 - node.y * k)
      .scale(k);
    d3.select(svgEl).transition().duration(500).call(zb.transform, t);
    setQuery('');
    setMatches([]);
  };

  const resetView = () => {
    setHover(null);
    if (nodesRef.current.length) fitViewToNodes(nodesRef.current);
  };

  const onLevelChange = (checked: boolean) => {
    setLevel(checked ? 1 : 0);
    setQuery('');
    setMatches([]);
    setHover(null);
  };

  return (
    <div ref={wrapRef} className="relative h-[75vh] w-full overflow-hidden">
      <svg ref={svgRef} className="h-full w-full">
        <g ref={gRef} />
      </svg>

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
        <label className="flex cursor-pointer items-center gap-2 pt-1">
          <input
            type="checkbox"
            className="toggle toggle-primary toggle-xs"
            checked={level === 1}
            onChange={(e) => onLevelChange(e.target.checked)}
          />
          <span className="text-base-content/70">
            Show cited references ({(data?.nodes.length ?? 0).toLocaleString()})
          </span>
        </label>
        <div className="flex gap-2">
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
            {matches.map((n) => (
              <li key={n.row[0]}>
                <button
                  type="button"
                  onClick={() => focusNode(n)}
                  className="text-primary hover:bg-base-200 block w-full truncate rounded px-1.5 py-1 text-left text-[11px]">
                  {n.row[1] || n.row[0]}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      {status && (
        <div className="text-base-content/60 pointer-events-none absolute inset-0 flex items-center justify-center text-sm">
          {status}
        </div>
      )}

      {hover && (
        <div
          className="border-base-300 bg-base-100 pointer-events-none absolute z-10 max-w-xs rounded-xl border p-3 text-xs shadow-lg"
          style={{ left: hover.x + 14, top: hover.y + 14 }}>
          <div className="text-base-content font-semibold leading-snug">
            {hover.row[1] || hover.row[0]}
          </div>
          {hover.row[4] && (
            <div className="text-base-content/60 mt-0.5 truncate">
              {hover.row[4]}
            </div>
          )}
          <div className="text-base-content/50 mt-1 flex items-center gap-2">
            {hover.seed && (
              <span className="bg-primary/15 text-primary rounded px-1.5 py-0.5 text-[10px] font-bold">
                PLORAS
              </span>
            )}
            <span>{hover.row[3].toLocaleString()} citations</span>
          </div>
          <div className="text-base-content/40 mt-1 truncate font-mono text-[10px]">
            {hover.row[0]}
          </div>
        </div>
      )}
    </div>
  );
};

export default CitationGraph;
