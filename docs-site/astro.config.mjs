import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import sitemap from '@astrojs/sitemap';
import starlight from '@astrojs/starlight';
import starlightLinksValidator from 'starlight-links-validator';
import { ragInkDark, ragInkLight } from './ec-themes.mjs';
import remarkMermaidPele from './remark-mermaid-pele.mjs';

export default defineConfig({
  site: 'https://dominion-academy.github.io',
  base: '/RAG-Complete-Guide',
  markdown: {
    processor: unified({
      remarkPlugins: [remarkMermaidPele],
    }),
  },
  integrations: [
    sitemap({
      i18n: {
        defaultLocale: 'root',
        locales: { root: 'en', ru: 'ru' },
      },
      serialize(item) {
        const links = item.links ?? [];
        const english = links.find((link) => link.lang === 'en');
        if (english) {
          item.links = [
            ...links.filter((link) => link.lang !== 'x-default'),
            { lang: 'x-default', url: english.url },
          ];
        }
        return item;
      },
    }),
    starlight({
      title: 'RAG Complete Guide',
      favicon: '/favicon.svg',
      routeMiddleware: './src/routeData.ts',
      customCss: ['./src/styles/custom.css'],
      components: {
        Hero: './src/components/Hero.astro',
      },
      expressiveCode: {
        themes: [ragInkDark, ragInkLight],
        useStarlightUiThemeColors: false,
      },
      head: [
        {
          tag: 'meta',
          attrs: {
            property: 'og:image',
            content: 'https://dominion-academy.github.io/RAG-Complete-Guide/og.png',
          },
        },
        { tag: 'meta', attrs: { property: 'og:image:width', content: '1200' } },
        { tag: 'meta', attrs: { property: 'og:image:height', content: '630' } },
        {
          tag: 'meta',
          attrs: {
            property: 'og:image:alt',
            content: 'RAG Complete Guide: an engraved elephant below the large letters RAG',
          },
        },
        {
          tag: 'meta',
          attrs: {
            name: 'twitter:image',
            content: 'https://dominion-academy.github.io/RAG-Complete-Guide/og.png',
          },
        },
      ],
      defaultLocale: 'root',
      locales: {
        root: { label: 'English', lang: 'en' },
        ru: { label: 'Русский', lang: 'ru' },
      },
      plugins: [starlightLinksValidator({ errorOnRelativeLinks: false })],
      sidebar: [
        {
          label: 'Start here',
          translations: { ru: 'С чего начать' },
          items: ['what-is-rag', 'quickstart', 'first-rag'],
        },
        {
          label: 'Vector RAG',
          translations: { ru: 'Векторный RAG' },
          items: [
            'embeddings',
            'vector-databases',
            'text-splitting',
            'pre-retrieval',
            'retrieval',
            'reranking',
            'metadata',
            'canonical-rag',
          ],
        },
        {
          label: 'Evaluation',
          translations: { ru: 'Оценка качества' },
          items: ['evaluation', 'evaluation/ragas', 'evaluation/deepeval', 'evaluation/mlflow'],
        },
        {
          label: 'Graph RAG',
          translations: { ru: 'Графовый RAG' },
          items: ['graph-rag', 'graph-rag/neo4j', 'graph-rag/memgraph', 'graph-rag/advanced-graphrag'],
        },
        {
          label: 'SQL RAG',
          translations: { ru: 'SQL RAG' },
          items: ['sql-rag', 'sql-rag/schema-linking', 'sql-rag/safety-and-evaluation'],
        },
        {
          label: 'Web RAG',
          translations: { ru: 'Web RAG' },
          items: ['web-rag', 'web-rag/search', 'web-rag/extraction', 'web-rag/pipelines', 'web-rag/security'],
        },
        {
          label: 'Meta-architectures',
          translations: { ru: 'Мета-архитектуры' },
          items: [
            'meta-architectures',
            'meta-architectures/adaptive-rag',
            'meta-architectures/corrective-rag',
            'meta-architectures/iterative-rag',
            'meta-architectures/agentic-rag',
            'meta-architectures/self-rag',
          ],
        },
        {
          label: 'Production RAG',
          items: [
            'production-rag',
            'production-rag/semantic-cache',
            'production-rag/chat',
            'production-rag/security',
            'production-rag/reliability',
            'production-rag/monitoring',
            'production-rag/tracing',
            'production-rag/technology-choices',
          ],
        },
      ],
      social: [
        {
          icon: 'github',
          label: 'GitHub',
          href: 'https://github.com/Dominion-Academy/RAG-Complete-Guide',
        },
      ],
    }),
  ],
});
