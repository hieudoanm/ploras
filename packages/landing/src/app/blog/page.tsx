import type { Metadata } from 'next';
import Link from 'next/link';
import type { FC } from 'react';
import { formatPostDate, getPosts } from '@/lib/posts';
import type { Post } from '@/lib/posts';

export const metadata: Metadata = {
  title: 'Blog',
  description:
    'Research write-ups from the ploras project — stroke recovery prediction, open datasets, and the pipelines behind them.',
  alternates: { canonical: '/blog/' },
};

const PostRow: FC<{ post: Post }> = ({ post }) => (
  <Link
    href={`/blog/${post.slug}/`}
    className="group hover:bg-base-200/50 -mx-3 flex flex-col gap-1 rounded-xl px-3 py-4 transition-colors">
    <span className="flex flex-wrap items-baseline gap-x-3">
      <span className="group-hover:text-primary text-base font-bold">
        {post.title}
      </span>
      {post.date && (
        <time className="text-base-content/60 text-sm">
          {formatPostDate(post.date)}
        </time>
      )}
    </span>
    {post.description && (
      <span className="text-base-content/60 text-sm">{post.description}</span>
    )}
    {post.tags.length > 0 && (
      <span className="mt-1 flex gap-2">
        {post.tags.slice(0, 4).map((tag) => (
          <span
            key={tag}
            className="border-base-300 text-base-content/60 rounded-md border px-1.5 py-0.5 text-xs">
            {tag}
          </span>
        ))}
      </span>
    )}
  </Link>
);

const BlogPage: FC = () => {
  const posts = getPosts();
  return (
    <main className="mx-auto w-full max-w-3xl px-5 py-16">
      <header className="mb-10">
        <p className="text-primary text-sm font-semibold tracking-wider uppercase">
          Blog
        </p>
        <h1 className="mt-2 text-3xl font-bold">Research notes</h1>
        <p className="text-base-content/60 mt-3">
          Write-ups from the ploras project — open-data stroke-recovery
          modelling, lesion analysis, and the pipelines behind the work.
        </p>
      </header>
      {posts.length === 0 ? (
        <p className="text-base-content/60">No posts yet.</p>
      ) : (
        <ul className="divide-base-300 divide-y">
          {posts.map((post) => (
            <li key={post.slug}>
              <PostRow post={post} />
            </li>
          ))}
        </ul>
      )}
    </main>
  );
};

export default BlogPage;
