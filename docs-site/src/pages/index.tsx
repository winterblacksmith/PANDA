import type {ReactNode} from 'react';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';
import styles from './index.module.css';

const flow = [
  ['01', 'Question', 'Natural-language forestry question'],
  ['02', 'Data tools', 'Bounded Python and parameterized SQLite'],
  ['03', 'Evidence', 'Verified results and spatial data'],
  ['04', 'Model provider', 'Groq, Gemini or local inference'],
  ['05', 'Answer', 'Explanation, table, chart or map'],
];

export default function Home(): ReactNode {
  return (
    <Layout title="PANDA documentation" description="Forestry data tools, model providers and deployment boundaries">
      <main>
        <section className={styles.hero}>
          <div className={`container ${styles.heroGrid}`}>
            <div>
              <p className={styles.kicker}>Forestry AI knowledge base</p>
              <Heading as="h1">PANDA documentation</Heading>
              <p className={styles.lede}>
                Understand how PANDA queries forestry tables, FVS stand results, shapefiles,
                and TreeMap rasters, with verified data tools, configurable AI providers,
                and persistent storage when configured.
              </p>
              <div className={styles.actions}>
                <Link className="button button--primary button--lg" to="/docs/overview">Start with Section 1</Link>
                <Link className={styles.textLink} to="/docs/data/fvs-treemap">Explore the data →</Link>
              </div>
            </div>
            <figure className={styles.heroFigure}>
              <img src="img/tcuft-2022.jpg" alt="Cubic foot volume per acre map supplied with the FVS results" />
              <figcaption>Example forestry output · cubic-foot volume per acre, 2022</figcaption>
            </figure>
          </div>
        </section>

        <section className={styles.flowSection}>
          <div className="container">
            <Heading as="h2">How a PANDA data question works</Heading>
            <div className={styles.flow}>
              {flow.map(([number, title, detail]) => (
                <div className={styles.flowStep} key={number}>
                  <span>{number}</span><strong>{title}</strong><small>{detail}</small>
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className={styles.guides}>
          <div className="container">
            <Heading as="h2">Explore the implementation</Heading>
            <div className={styles.guideGrid}>
              <article>
                <div className={styles.guideMark}>SQL</div>
                <Heading as="h3">SQL queries and saved chats</Heading>
                <p>See exactly how CSV data becomes a local SQLite table and how every query is bound safely.</p>
                <Link to="/docs/architecture/sql-chat">Read the architecture →</Link>
              </article>
              <article>
                <div className={styles.guideMark}>FVS</div>
                <Heading as="h3">FVS stand results</Heading>
                <p>Query 20,069 modeled stands, chart acres by age, and retrieve polygons through unique MU_ID values.</p>
                <Link to="/docs/data/fvs-treemap">Read the data guide →</Link>
              </article>
              <article>
                <div className={styles.guideMark}>TIF</div>
                <Heading as="h3">TreeMap raster</Heading>
                <p>Display actual raster cells and connect FVS selections to TreeMap Band 1 through TM_Value.</p>
                <Link to="/docs/data/fvs-treemap#the-two-spatial-joins">Understand the join →</Link>
              </article>
            </div>
          </div>
        </section>
      </main>
    </Layout>
  );
}
