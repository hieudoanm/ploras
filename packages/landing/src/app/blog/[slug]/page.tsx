import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import type { FC } from 'react';
import { formatPostDate, getPost, getPosts } from '@/lib/posts';

interface PostPageProps {
  params: Promise<{ slug: string }>;
}

export function generateStaticParams(): { slug: string }[] {
  return getPosts().map((post) => ({ slug: post.slug }));
}

export async function generateMetadata({
  params,
}: PostPageProps): Promise<Metadata> {
  const { slug } = await params;
  const post = getPost(slug);
  if (!post) return {};
  return {
    title: post.title,
    description: post.description,
    alternates: { canonical: `/blog/${post.slug}/` },
    openGraph: {
      title: `${post.title} — ploras`,
      description: post.description,
      type: 'article',
    },
  };
}

const PostPage: FC<PostPageProps> = async ({ params }) => {
  const { slug } = await params;
  const post = getPost(slug);
  if (!post) notFound();

  return (
    <>
      <div className="border-base-300 border-b">
        <div className="text-base-content/60 mx-auto flex w-full max-w-3xl flex-wrap items-center gap-x-2 gap-y-1 px-5 pt-8 pb-4 text-sm">
          <Link href="/blog/" className="text-primary hover:underline">
            Blog
          </Link>
          <span aria-hidden="true">/</span>
          <span>{post.title}</span>
          {post.date && (
            <>
              <span aria-hidden="true">·</span>
              <time>{formatPostDate(post.date)}</time>
            </>
          )}
          <span aria-hidden="true">·</span>
          <span>
            {post.wordCount.toLocaleString('en-US')} words ·{' '}
            {Math.max(1, Math.round(post.wordCount / 200))} min read
          </span>
        </div>
        <header className="mx-auto w-full max-w-3xl px-5 pb-6">
          <h1 className="text-2xl font-bold">{post.title}</h1>
          {post.description && (
            <p className="text-base-content/60 mt-2 text-sm">
              {post.description}
            </p>
          )}
          {post.tags.length > 0 && (
            <p className="mt-3 flex gap-2">
              {post.tags.map((tag) => (
                <span
                  key={tag}
                  className="border-base-300 text-base-content/60 rounded-md border px-1.5 py-0.5 text-xs">
                  {tag}
                </span>
              ))}
            </p>
          )}
        </header>
      </div>
      <div className="mx-auto grid w-full max-w-5xl gap-10 px-5 py-12 sm:px-8 lg:grid-cols-[minmax(0,1fr)_16rem]">
        {post.toc.length > 0 && (
          <nav
            aria-label="On this page"
            className="not-prose order-first lg:col-start-2 lg:row-start-1 lg:self-start lg:sticky lg:top-24">
            <h2 className="text-base-content/80 mb-3 text-sm font-semibold tracking-wider uppercase">
              On this page
            </h2>
            <ul className="space-y-1.5 text-sm">
              {post.toc.map((h) => (
                <li key={h.id} style={{ paddingLeft: `${(h.level - 2) * 12}px` }}>
                  <a
                    href={`#${h.id}`}
                    className="text-base-content/60 hover:text-primary transition-colors">
                    {h.text}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        )}
        <article className="prose order-last w-full max-w-3xl lg:col-start-1 lg:row-start-1">
          <div dangerouslySetInnerHTML={{ __html: post.html }} />
        </article>
      </div>
    </>
  );
};

export default PostPage;
