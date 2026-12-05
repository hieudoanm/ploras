import { marked } from 'marked';
import { readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';

const POSTS_DIR = path.join(process.cwd(), 'posts');
// Must match basePath in next.config.ts (GitHub Pages project site).
// Markdown image/link URLs are raw HTML, so basePath is not applied automatically.
const BASE_PATH = process.env.NODE_ENV === 'production' ? '/ploras' : '';
const FILE_PATTERN = /^[a-z0-9-]+\.md$/;

export interface PostHeading {
  /** Anchor id added by addHeadingIds */
  id: string;
  /** Heading text with HTML tags stripped */
  text: string;
  /** Heading level 1–6 */
  level: number;
}

export interface Post {
  /** URL slug, e.g. "arc-lesion-geometry" */
  slug: string;
  title: string;
  description: string;
  /** ISO date string from frontmatter, e.g. "2026-12-05" */
  date: string;
  tags: string[];
  /** Rendered HTML */
  html: string;
  /** h2+ headings for the "On this page" TOC */
  toc: PostHeading[];
  /** Word count of the rendered body text */
  wordCount: number;
}

interface Frontmatter {
  title?: string;
  description?: string;
  date?: string;
  order: number;
  tags: string[];
  body: string;
}

const FRONTMATTER = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?/;

const unquote = (value: string): string => value.replace(/^['"]+|['"]+$/g, '');

const parseTags = (value: string | undefined): string[] => {
  if (!value) return [];
  const trimmed = value.trim();
  const list =
    trimmed.startsWith('[') && trimmed.endsWith(']')
      ? trimmed.slice(1, -1).split(',')
      : trimmed.split(',');
  return Array.from(
    new Set(
      list
        .map((tag) => unquote(tag.trim()))
        .filter(Boolean)
        .map((tag) => tag.toLowerCase()),
    ),
  );
};

const parseFrontmatter = (markdown: string): Frontmatter => {
  const m = markdown.match(FRONTMATTER);
  if (!m) {
    return { order: 999, tags: [], body: markdown };
  }
  const meta = m[1];
  const get = (key: string): string | undefined =>
    meta.match(new RegExp(`^${key}:\\s*(.+)$`, 'm'))?.[1].trim();
  const order = Number(meta.match(/^order:\s*(\d+)/m)?.[1] ?? 999);
  return {
    title: get('title') && unquote(get('title')!),
    description: get('description') && unquote(get('description')!),
    date: get('date'),
    order: Number.isNaN(order) ? 999 : order,
    tags: parseTags(get('tags')),
    body: markdown.slice(m[0].length),
  };
};

const titleFor = (fm: Frontmatter, markdown: string, file: string): string => {
  if (fm.title) return fm.title;
  const m = fm.body.match(/^#\s+(.+)$/m);
  return m ? m[1].trim() : file;
};

/** Prefix site-absolute asset URLs (`src="/..."`) with the basePath. */
const rewriteAssets = (html: string): string => {
  if (!BASE_PATH) return html;
  return html.replace(/(src|href)="\//g, `$1="${BASE_PATH}/`);
};

/** GitHub-style heading slug: lowercase, spaces→dashes, drop punctuation. */
const slugify = (text: string): string => {
  return text
    .toLowerCase()
    .replace(/<[^>]+>/g, '')
    .replace(/\{#[^}]+\}/g, '')
    .replace(/[^\p{L}\p{N}\s_-]/gu, '')
    .trim()
    .replace(/[\s_]+/g, '-');
};

/** Add id attributes to h1–h6; strip `{#custom-id}` syntax if present. */
const addHeadingIds = (html: string): string => {
  const used = new Map<string, number>();
  return html.replace(
    /<h([1-6])>([\s\S]*?)<\/h\1>/g,
    (match, level: string, inner: string) => {
      const text = inner.replace(/\s*\{#[^}]+\}\s*$/, '');
      let id = slugify(text);
      const n = used.get(id) ?? 0;
      used.set(id, n + 1);
      if (n > 0) id = `${id}-${n}`;
      return `<h${level} id="${id}">${text}</h${level}>`;
    },
  );
};

/** Pull h2+ headings (with their ids) out of rendered HTML for the TOC. */
const extractToc = (html: string): PostHeading[] => {
  const toc: PostHeading[] = [];
  for (const m of html.matchAll(/<h([1-6]) id="([^"]*)">([\s\S]*?)<\/h\1>/g)) {
    const level = Number(m[1]);
    if (level < 2) continue;
    toc.push({
      level,
      id: m[2],
      text: m[3].replace(/<[^>]+>/g, ''),
    });
  }
  return toc;
};

const countWords = (html: string): number => {
  const text = html
    .replace(/<[^>]+>/g, ' ')
    .replace(/&[a-z]+;/g, ' ')
    .trim();
  return text ? text.split(/\s+/).length : 0;
};

interface PostEntry extends Post {
  order: number;
}

export const getPosts = (): Post[] => {
  if (!readdirSyncSafe(POSTS_DIR)) return [];
  const entries: PostEntry[] = readdirSync(POSTS_DIR, { withFileTypes: true })
    .filter((e) => e.isFile() && FILE_PATTERN.test(e.name))
    .map((e) => {
      const file = e.name;
      const slug = file.replace(/\.md$/, '');
      const markdown = readFileSync(path.join(POSTS_DIR, file), 'utf8');
      const fm = parseFrontmatter(markdown);
      const raw = marked.parse(fm.body, { async: false }) as string;
      const html = addHeadingIds(rewriteAssets(raw));
      return {
        slug,
        title: titleFor(fm, markdown, file),
        description: fm.description ?? '',
        date: fm.date ?? '',
        tags: fm.tags,
        order: fm.order,
        html,
        toc: extractToc(html),
        wordCount: countWords(html),
      };
    });
  entries.sort((a, b) => a.order - b.order || a.slug.localeCompare(b.slug));
  return entries.map(({ order, ...post }) => {
    void order;
    return post;
  });
};

const readdirSyncSafe = (dir: string): boolean => {
  try {
    readdirSync(dir);
    return true;
  } catch {
    return false;
  }
};

export const getPost = (slug: string): Post | undefined => {
  if (!/^[a-z0-9-]+$/.test(slug)) return undefined;
  return getPosts().find((p) => p.slug === slug);
};

export const formatPostDate = (iso: string): string =>
  iso
    ? new Date(`${iso}T00:00:00Z`).toLocaleDateString('en-GB', {
        day: 'numeric',
        month: 'long',
        year: 'numeric',
        timeZone: 'UTC',
      })
    : '';
