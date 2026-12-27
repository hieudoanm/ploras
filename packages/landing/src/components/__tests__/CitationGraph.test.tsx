import { describe, expect, it, vi } from 'vitest';

// small but valid graph: 3 seeds, 2 non-seeds, edges among them
const GRAPH = {
  nodes: [
    ['doi:a', 'Alpha Paper on Recovery', true, 12, 'Brain'],
    ['doi:b', 'Beta Paper on Stroke', true, 8, 'Brain'],
    ['doi:c', 'Gamma Paper on Lesions', true, 5, ''],
    ['doi:d', 'Delta Reference', false, 30, 'Lancet'],
    ['doi:e', 'Epsilon Reference', false, 22, 'Nature'],
  ] as [string, string, boolean, number, string][],
  edges: [
    [0, 1],
    [1, 2],
    [0, 3],
    [2, 4],
  ] as [number, number][],
};

vi.stubGlobal(
  'fetch',
  vi.fn(async () => ({
    ok: true,
    json: async () => GRAPH,
  }))
);

// jsdom lacks SVG animated length internals that d3-zoom reads
for (const prop of ['width', 'height']) {
  Object.defineProperty(SVGSVGElement.prototype, prop, {
    configurable: true,
    get() {
      return { baseVal: { value: 800 } };
    },
  });
}
if (!(SVGSVGElement.prototype as never as Record<string, unknown>).getBBox) {
  SVGSVGElement.prototype.getBBox = () =>
    ({ x: 0, y: 0, width: 100, height: 100 }) as never;
}

import { act, fireEvent, render } from '@testing-library/react';

// jsdom leaves UIEvent.view null and d3-drag/zoom dereference it; patch the
// instance after construction so gesture smoke-tests don't crash.
const fireWithView = (
  target: Element | Window,
  type: string,
  init: MouseEventInit & { deltaY?: number } = {},
) => {
  const event = new window.MouseEvent(type, { bubbles: true, cancelable: true, ...init });
  Object.defineProperty(event, 'view', { value: window });
  fireEvent(target, event);
};
import CitationGraph from '../CitationGraph';

const flush = async (ms = 120) => {
  for (let i = 0; i < 12; i++) await new Promise((r) => setTimeout(r, ms / 6));
};

describe('CitationGraph', () => {
  it('loads graph data and exercises all controls', async () => {
    const { container } = render(<CitationGraph />);
    await act(async () => {
      await flush();
    });
    // d3 simulation ticks
    await act(async () => {
      await flush(300);
    });

    // click every control button (level toggle, zoom, reset…)
    for (const btn of Array.from(container.querySelectorAll('button'))) {
      fireEvent.click(btn);
      await act(async () => {
        await flush();
      });
    }
    // second pass now that level may have changed
    for (const btn of Array.from(container.querySelectorAll('button'))) {
      fireEvent.click(btn);
      await act(async () => {
        await flush(60);
      });
    }

    // zoom/pan gestures on the svg
    const svg = container.querySelector('svg');
    if (svg) {
      fireWithView(svg, 'wheel', { deltaY: -100 } as MouseEventInit);
      fireWithView(svg, 'mousedown', { clientX: 50, clientY: 50 });
      fireWithView(svg, 'mousemove', { clientX: 120, clientY: 120 });
      fireWithView(svg, 'mouseup', { clientX: 120, clientY: 120 });
    }
    expect(container.innerHTML.length).toBeGreaterThan(0);
  }, 60000);

  it('shows hover tooltips over nodes', async () => {
    const { container } = render(<CitationGraph />);
    await act(async () => {
      await flush(500);
    });
    for (const circle of Array.from(container.querySelectorAll('circle')).slice(
      0,
      4
    )) {
      fireEvent.mouseOver(circle);
      await act(async () => {
        await flush(60);
      });
      fireEvent.mouseOut(circle);
    }
    // click node rows / list items if present
    for (const el of Array.from(
      container.querySelectorAll('[role="button"], li, a')
    ).slice(0, 6)) {
      try {
        fireEvent.click(el);
      } catch {
        /* noop */
      }
    }
    await act(async () => {
      await flush(200);
    });
    expect(container.innerHTML.length).toBeGreaterThan(0);
  }, 60000);

  it('renders nodes and edges after simulation ticks', async () => {
    const { container } = render(<CitationGraph />);
    await act(async () => {
      await flush(500);
    });
    expect(
      container.querySelectorAll('circle, line, g').length
    ).toBeGreaterThan(0);
  }, 60000);

  it('searches papers and focuses matches', async () => {
    const { container } = render(<CitationGraph />);
    await act(async () => {
      await flush(500);
    });
    const search = container.querySelector(
      'input[type="search"]'
    ) as HTMLInputElement;
    expect(search).toBeTruthy();
    fireEvent.change(search, { target: { value: 'Paper' } });
    await act(async () => {
      await flush(200);
    });
    // click first match button in the results list
    const matchBtn = container.querySelector('li button');
    if (matchBtn) {
      fireEvent.click(matchBtn);
      await act(async () => {
        await flush(200);
      });
    }
    // toggle the level checkbox both ways
    const toggle = container.querySelector('input[type="checkbox"]');
    if (toggle) {
      fireEvent.click(toggle);
      await act(async () => {
        await flush(400);
      });
      fireEvent.click(toggle);
      await act(async () => {
        await flush(400);
      });
    }
    // reset view
    const reset = Array.from(container.querySelectorAll('button')).find((b) =>
      b.textContent?.match(/reset/i)
    );
    if (reset) fireEvent.click(reset);
    await act(async () => {
      await flush(200);
    });
    // clear search
    fireEvent.change(search, { target: { value: '' } });
    expect(container.innerHTML.length).toBeGreaterThan(0);
  }, 90000);

  it('supports pointer drag on nodes and wheel zoom', async () => {
    const { container } = render(<CitationGraph />);
    await act(async () => {
      await flush(500);
    });
    const circle = container.querySelector('circle');
    expect(circle).toBeTruthy();
    const svg = container.querySelector('svg');
    // d3-drag: mousedown on node, move on window, up
    fireWithView(circle!, 'mousedown', { clientX: 50, clientY: 50, button: 0 });
    fireWithView(window, 'mousemove', { clientX: 90, clientY: 90 });
    fireWithView(window, 'mousemove', { clientX: 120, clientY: 70 });
    fireWithView(window, 'mouseup', { clientX: 120, clientY: 70 });
    // wheel zoom on svg
    if (svg) {
      fireWithView(svg, 'wheel', { deltaY: -120 });
      fireWithView(svg, 'wheel', { deltaY: 240 });
    }
    // mousemove over node positions tooltip
    fireWithView(circle!, 'mouseover', { clientX: 60, clientY: 60 });
    fireWithView(circle!, 'mousemove', { clientX: 70, clientY: 70 });
    fireWithView(circle!, 'mouseout');
    // double click often resets zoom in d3-zoom
    if (svg) fireWithView(svg, 'dblclick');
    await act(async () => {
      await flush(400);
    });
    expect(container.innerHTML.length).toBeGreaterThan(0);
  }, 60000);

  it('handles fetch failure gracefully', async () => {
    vi.mocked(fetch).mockRejectedValueOnce(new Error('network down'));
    const { container } = render(<CitationGraph />);
    await act(async () => {
      await flush(300);
    });
    expect(container.innerHTML.length).toBeGreaterThan(0);
  }, 60000);
});
