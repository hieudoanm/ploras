import type { Metadata } from 'next';
import type { FC } from 'react';
import {
  PiBrain,
  PiChartLineUp,
  PiConfetti,
  PiPulse,
  PiShieldCheck,
  PiStack,
} from 'react-icons/pi';

import Features, { type Feature } from '@/components/molecules/Features';
import Hero from '@/components/molecules/Hero';
import CTA from '@/components/molecules/CTA';

export const metadata: Metadata = {
  alternates: { canonical: '/' },
};

const GITHUB = 'https://github.com/hieudoanm/ploras';
const UCL_PLORAS = 'https://www.ucl.ac.uk/brain-sciences/ploras';

const FEATURES: Feature[] = [
  {
    title: 'Individualised prognosis',
    body: 'Predicting how a patient will recover — not just whether — from lesion characteristics and early measurements.',
    icon: PiBrain,
  },
  {
    title: 'Calibrated confidence',
    body: 'Recovery predictions expressed as probability bands: “7 in 10 patients like this recover by week N.”',
    icon: PiChartLineUp,
  },
  {
    title: 'Recovery trajectories',
    body: 'Modeling the shape and pace of recovery over time, from baseline severity to plateau.',
    icon: PiPulse,
  },
  {
    title: 'Transparent models',
    body: 'Making prediction models explainable to clinicians and patients, not just accurate on a leaderboard.',
    icon: PiShieldCheck,
  },
  {
    title: 'Research corpus',
    body: 'A structured pipeline turning the PLORAS publication record into a queryable Markdown corpus.',
    icon: PiStack,
  },
  {
    title: 'Open exploration',
    body: 'Direction under exploration — ideas range from prognosis simulators to lesion–deficit atlases.',
    icon: PiConfetti,
  },
];

const Home: FC = () => (
  <>
    <main id="top">
      <Hero
        title="Predicting recovery, one patient at a time."
        description="ploras is a research platform exploring individualised prognosis — forecasting recovery trajectories from lesion characteristics and early measurements, with calibrated confidence. Inspired by the UCL PLORAS project, which predicts language recovery after stroke for 3,000+ volunteers."
        primary={{ label: 'Source on GitHub', href: GITHUB, external: true }}
        secondary={{
          label: 'About UCL PLORAS',
          href: UCL_PLORAS,
          external: true,
        }}
        stats={[
          { value: '3,000+', label: 'PLORAS volunteers' },
          { value: '1 yr', label: 'recovery window' },
          { value: '∅', label: 'patient data yet' },
        ]}
      />

      <Features
        title="Early days — direction open."
        description="The scaffold is in place; the product idea is still being explored. These are the themes the project is organised around."
        features={FEATURES}
      />

      <CTA
        title="Follow the research."
        description="The publication corpus pipeline lives under packages/data/publication — papers converted to structured Markdown for analysis."
        primary={{ label: 'GitHub', href: GITHUB, external: true }}
        secondary={{ label: 'UCL PLORAS', href: UCL_PLORAS, external: true }}
      />
    </main>
  </>
);

export default Home;
