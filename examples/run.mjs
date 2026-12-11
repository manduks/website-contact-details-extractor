// Get emails, phones and social profiles of websites with the 88apps/contact-details actor on Apify.
//
// Store page: https://apify.com/88apps/contact-details
//
// Setup:
//   npm install apify-client@3
//   export APIFY_TOKEN=your_token   # Apify Console > Settings > API & Integrations
//
// Run:
//   node run.mjs
import { ApifyClient } from 'apify-client';

const client = new ApifyClient({ token: process.env.APIFY_TOKEN });

// Three websites; the home page plus up to 4 likely contact pages each.
const input = {
    "websites": ["apify.com", "python.org", "basecamp.com"],
    "maxPagesPerSite": 4
};

// Starts the actor and waits for it to finish. USD 0.002 per website: 3 sites = USD 0.006.
const run = await client.actor('88apps/contact-details').call(input, { maxTotalChargeUsd: 0.05 });
console.log(`Run ${run.id} finished with status ${run.status}`);

for await (const site of client.dataset(run.defaultDatasetId).listItems({ chunkSize: 1000 })) {
    console.log(`== ${site.domain} (${site.status}) ${site.companyName ?? ''}`);
    for (const e of site.emailDetails) console.log(`   email  ${e.email}  source=${e.source}  mx=${e.mx}  on ${e.foundOn}`);
    for (const p of site.phones) console.log(`   phone  ${p}`);
    for (const [network, url] of Object.entries(site.socials)) console.log(`   ${network.padEnd(9)} ${url}`);
    if (site.message) console.log(`   note: ${site.message}`);
}
