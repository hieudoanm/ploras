import type { Metadata } from 'next';
import type { FC } from 'react';
import CitationGraph from '@/components/CitationGraph';

export const metadata: Metadata = {
  title: 'Citation graph',
  description:
    'Interactive map of the PLORAS publication corpus — the selected publications and their direct references, built from the Crossref API.',
  alternates: { canonical: '/graph/' },
};

const GraphPage: FC = () => (
  <main className="mx-auto w-full max-w-7xl px-5 pt-10 pb-16">
    <div className="mb-6 max-w-2xl">
      <h1 className="text-base-content text-3xl font-bold tracking-tight">
        Citation graph
      </h1>
      <p className="text-base-content/60 mt-3">
        Every work cited by the PLORAS selected publications, resolved through
        Crossref — 2,610 papers, ~19,500 citation links.{' '}
        <span className="text-primary font-semibold">Purple nodes</span> are
        the PLORAS-listed publications themselves; blue nodes are the papers
        they cite. Node size reflects citation count.
      </p>
    </div>
    <CitationGraph />
  </main>
);

export default GraphPage;
