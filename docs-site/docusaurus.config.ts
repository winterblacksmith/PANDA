import {themes as prismThemes} from 'prism-react-renderer';
import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const config: Config = {
  title: 'PANDA documentation',
  tagline: 'PERSEUS AI for Natural-language Data Analysis',
  favicon: 'img/canopy-leaf.svg',
  future: {v4: true},
  url: 'https://winterblacksmith.github.io',
  baseUrl: '/tree_ai_demo/',
  organizationName: 'winterblacksmith',
  projectName: 'PANDA',
  onBrokenLinks: 'throw',
  i18n: {defaultLocale: 'en', locales: ['en']},
  presets: [
    [
      'classic',
      {
        docs: {
          sidebarPath: './sidebars.ts',
          editUrl: 'https://github.com/winterblacksmith/PANDA/edit/main/docs-site/',
          routeBasePath: 'docs',
          // Dates come from each page's last_update front matter, so builds without git history still show them.
          showLastUpdateTime: true,
        },
        blog: false,
        theme: {customCss: './src/css/custom.css'},
      } satisfies Preset.Options,
    ],
  ],
  themeConfig: {
    image: 'img/age-species-2022.jpg',
    colorMode: {defaultMode: 'light', disableSwitch: false, respectPrefersColorScheme: true},
    navbar: {
      title: 'PANDA',
      logo: {alt: 'PANDA forestry documentation', src: 'img/canopy-leaf.svg'},
      items: [
        {type: 'docSidebar', sidebarId: 'canopySidebar', position: 'left', label: 'Docs'},
        {to: '/docs/data/fvs-treemap', label: 'Data', position: 'left'},
        {to: '/docs/architecture/sql-chat', label: 'Architecture', position: 'left'},
        {href: 'https://github.com/winterblacksmith/PANDA', label: 'GitHub', position: 'right'},
      ],
    },
    footer: {
      style: 'light',
      links: [
        {title: 'Documentation', items: [
          {label: 'PANDA overview', to: '/docs/overview'},
          {label: 'FVS and TreeMap', to: '/docs/data/fvs-treemap'},
          {label: 'SQL and chat persistence', to: '/docs/architecture/sql-chat'},
        ]},
        {title: 'Project', items: [
          {label: 'GitHub repository', href: 'https://github.com/winterblacksmith/PANDA'},
          {label: 'Run PANDA locally', to: '/docs/getting-started/local-setup'},
        ]},
      ],
      copyright: `PANDA forestry AI · ${new Date().getFullYear()}`,
    },
    prism: {theme: prismThemes.github, darkTheme: prismThemes.dracula},
  } satisfies Preset.ThemeConfig,
};

export default config;
