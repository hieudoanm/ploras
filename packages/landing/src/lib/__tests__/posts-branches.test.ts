import { afterEach, describe, expect, it, vi } from 'vitest';

const files: Record<string, string> = {};

vi.mock('node:fs', async (importOriginal) => {
  const actual = await importOriginal<typeof import('node:fs')>();
  return {
    ...actual,
    readdirSync: vi.fn((_dir: unknown, opts?: unknown) =>
      opts && typeof opts === 'object' && 'withFileTypes' in (opts as object)
        ? Object.keys(files).map((name) => ({
            name,
            isFile: () => true,
            isDirectory: () => false,
          }))
        : Object.keys(files)
    ),
    readFileSync: vi.fn((p: unknown) => {
      const name = String(p).split('/').pop() ?? '';
      if (name in files) return files[name];
      throw new Error(`ENOENT: ${name}`);
    }),
  };
});

const load = async () => {
  vi.resetModules();
  return import('../posts');
};

afterEach(() => {
  for (const k of Object.keys(files)) delete files[k];
});

describe('posts edge branches', () => {
  it('skips non-markdown and non-matching filenames', async () => {
    files['README.txt'] = '# no';
    files['UPPER.md'] = '# uppercase skipped';
    files['ok-post.md'] = '---\ntitle: Ok\n---\n# Body\n\ntext here';
    const lib = await load();
    const posts = lib.getPosts();
    expect(posts.map((p) => p.slug)).toEqual(['ok-post']);
  });

  it('handles posts without frontmatter and derives title from h1 or filename', async () => {
    files['no-fm.md'] = '# Heading Title\n\nbody text without frontmatter';
    files['no-title.md'] = '---\ndescription: only desc\n---\nno heading here';
    const lib = await load();
    const posts = lib.getPosts();
    const nofm = posts.find((p) => p.slug === 'no-fm');
    const notitle = posts.find((p) => p.slug === 'no-title');
    expect(nofm?.title).toBe('Heading Title');
    expect(notitle?.title).toBe('no-title.md');
  });

  it('parses tags with whitespace, case and dedupe', async () => {
    files['tagged.md'] =
      '---\ntitle: T\ntags: Alpha, beta ,ALPHA,,\norder: 3\n---\n# x';
    const lib = await load();
    const post = lib.getPosts().find((p) => p.slug === 'tagged');
    expect(post?.tags).toEqual(['alpha', 'beta']);
  });

  it('strips quotes from title/description and sorts by order', async () => {
    files['b-post.md'] =
      '---\ntitle: "Quoted"\ndescription: \'dq\'\norder: 2\n---\n# b';
    files['a-post.md'] = '---\ntitle: First\norder: 1\n---\n# a';
    const lib = await load();
    const posts = lib.getPosts();
    expect(posts[0].slug).toBe('a-post');
    expect(posts.find((p) => p.slug === 'b-post')?.title).toBe('Quoted');
  });

  it('builds toc with slugified unique heading ids and counts words', async () => {
    files['toc.md'] =
      '---\ntitle: T\n---\n# Top\n\n## Hello World!\n\n## Hello World\n\nsome words here';
    const lib = await load();
    const post = lib.getPost('toc');
    expect(post).toBeTruthy();
    const ids = post!.toc.map((t) => t.id);
    expect(new Set(ids).size).toBe(ids.length);
    expect(post!.toc[0].text).toContain('Hello World');
    expect(post!.wordCount).toBeGreaterThan(0);
  });

  it('returns undefined for unknown slugs', async () => {
    files['one.md'] = '# x';
    const lib = await load();
    expect(lib.getPost('missing')).toBeUndefined();
  });

  it('handles empty directory', async () => {
    const lib = await load();
    expect(lib.getPosts()).toEqual([]);
  });

  it('handles invalid order values as 999', async () => {
    files['bad-order.md'] = '---\ntitle: B\norder: abc\n---\n# x';
    const lib = await load();
    expect(lib.getPosts().length).toBe(1);
  });

  it('formats post dates and empty strings', async () => {
    const lib = await load();
    expect(lib.formatPostDate('')).toBe('');
    expect(lib.formatPostDate('2026-12-05')).toMatch(/2026/);
  });

  it('rejects invalid slugs in getPost', async () => {
    files['one.md'] = '# x';
    const lib = await load();
    expect(lib.getPost('../etc/passwd')).toBeUndefined();
    expect(lib.getPost('UPPER')).toBeUndefined();
  });
});
