import type { MetadataRoute } from 'next';

export const dynamic = 'force-static';

const SITE_URL = 'https://hieudoanm.github.io/ploras/';

const sitemap = (): MetadataRoute.Sitemap => [
  { url: `${SITE_URL}`, changeFrequency: 'weekly', priority: 1 },
  { url: `${SITE_URL}graph/`, changeFrequency: 'monthly', priority: 0.8 },
];

export default sitemap;
