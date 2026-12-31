import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import type { FC, ReactNode } from 'react';
import Footer from '@/components/molecules/Footer';
import Navbar from '@/components/molecules/Navbar';
import './globals.css';

const THEME_INIT_SCRIPT = `(function(){try{var t=localStorage.getItem('ploras-theme');if(!t){t='ploras-light';}document.documentElement.setAttribute('data-theme',t);}catch(e){}})();`;

const inter = Inter({ subsets: ['latin'] });

const GITHUB = 'https://github.com/hieudoanm/ploras';
const BASE = process.env.NODE_ENV === 'production' ? '/ploras' : '';
const LOGO =
  process.env.NODE_ENV === 'production' ? '/ploras/logo.svg' : '/logo.svg';

const NAV_LINKS = [
  { label: 'Blog', href: '/blog/' },
  { label: 'Graph', href: '/graph/' },
];

const SITE_URL = 'https://hieudoanm.github.io/ploras';

export const metadata: Metadata = {
  metadataBase: new URL(SITE_URL),
  title: {
    default: 'ploras — recovery prognosis research',
    template: '%s — ploras',
  },
  description:
    'Research platform exploring individualised prognosis — predicting recovery trajectories from lesion characteristics and early measurements, inspired by the UCL PLORAS project.',
  manifest: `${BASE}/manifest.json`,
  icons: {
    icon: [
      { url: `${BASE}/favicon.ico`, sizes: 'any' },
      { url: `${BASE}/favicon.svg`, type: 'image/svg+xml' },
    ],
  },
  keywords: [
    'stroke',
    'aphasia',
    'prognosis',
    'recovery prediction',
    'neuroscience',
    'PLORAS',
  ],
  authors: [{ name: 'hieudoan', url: 'https://github.com/hieudoanm/ploras' }],
  category: 'science',
  openGraph: {
    title: 'ploras — recovery prognosis research',
    description:
      'Individualised recovery prediction, inspired by UCL PLORAS. Early scaffold — direction under exploration.',
    images: ['/og.png'],
  },
  twitter: { card: 'summary_large_image', images: ['/og.png'] },
};

const JSON_LD = {
  '@context': 'https://schema.org',
  '@graph': [
    {
      '@type': 'WebSite',
      name: 'ploras',
      url: 'https://hieudoanm.github.io/ploras/',
      description:
        'Research platform exploring individualised prognosis — predicting recovery trajectories from lesion characteristics and early measurements, inspired by the UCL PLORAS project.',
    },
  ],
};

const RootLayout: FC<{ children: ReactNode }> = ({ children }) => {
  return (
    <html
      lang="en"
      data-theme="ploras-light"
      suppressHydrationWarning
      className={`h-full scroll-smooth antialiased motion-reduce:scroll-auto ${inter.className}`}>
      <body className="flex min-h-full flex-col">
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(JSON_LD) }}
        />
        <Navbar
          name="ploras"
          logoSrc={LOGO}
          links={NAV_LINKS}
          githubUrl={GITHUB}
        />
        {children}
        <Footer
          name="ploras"
          tagline="Recovery prognosis research · MIT"
          githubUrl={GITHUB}
        />
      </body>
    </html>
  );
};

export default RootLayout;
