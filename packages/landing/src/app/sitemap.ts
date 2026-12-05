import type { MetadataRoute } from 'next';
import { getPosts } from '@/lib/posts';

export const dynamic = 'force-static';

const SITE_URL = 'https://hieudoanm.github.io/ploras/';

const sitemap = (): MetadataRoute.Sitemap => [
  { url: `${SITE_URL}`, changeFrequency: 'weekly', priority: 1 },
  { url: `${SITE_URL}graph/`, changeFrequency: 'monthly', priority: 0.8 },
  { url: `${SITE_URL}blog/`, changeFrequency: 'weekly', priority: 0.7 },
  ...getPosts().map((post) => ({
    url: `${SITE_URL}blog/${post.slug}/`,
    changeFrequency: 'monthly' as const,
    priority: 0.6,
  })),
];

export default sitemap;
