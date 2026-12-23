import type {SidebarsConfig} from '@docusaurus/plugin-content-docs';

const sidebars: SidebarsConfig = {
  canopySidebar: [
    {type: 'doc', id: 'overview', label: '1. PANDA overview'},
    {type: 'doc', id: 'implementation-walkthrough', label: '2. Implementation walkthrough'},
    {
      type: 'category',
      label: 'Getting started',
      items: ['getting-started/local-setup'],
    },
    {
      type: 'category',
      label: 'Data',
      items: ['data/fvs-treemap', 'data/dataset-library'],
    },
    {
      type: 'category',
      label: 'Architecture',
      items: ['architecture/sql-chat', 'architecture/irene-inference-gateway', 'architecture/model-providers', 'architecture/landowner-plan-drafting'],
    },
  ],
};

export default sidebars;
