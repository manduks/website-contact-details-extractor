# Website Contact Details Extractor (emails, phones, social profiles)

Give it a list of websites and get back one row per site with its emails, phone numbers, social profiles, company name and postal address. It runs as the Apify actor [88apps/contact-details](https://apify.com/88apps/contact-details). It reads the home page and the pages most likely to hold contact details (contact, about, imprint, team, legal). It finds emails in mailto links, plain text, the page's code and schema.org/JSON-LD data, decodes Cloudflare-protected emails, and reads simple obfuscations like `name [at] domain [dot] com`. Each email gets an MX check (does its domain accept mail?). The price is per website, not per page: USD 2.00 per 1,000 websites, however many pages are read.

**Run it on Apify:** https://apify.com/88apps/contact-details

This repository holds usage examples (Python and JavaScript). The actor runs on Apify; its source code is not here.

## What you get

- **Emails**, the site's own domain first, each with where it was found (`foundOn`), how (`source`) and an MX check (`mx`).
- **Phones** from `tel:` links and JSON-LD first, then clearly formatted numbers in the text.
- **Social profiles**: facebook, instagram, linkedin, twitter (x.com too), youtube, tiktok, pinterest, github, whatsapp, telegram. Company profile links only, not share buttons.
- **Company name and address** from the site's schema.org data.
- **A status for every site**: `ok`, `not-found` (domain does not resolve), `blocked` (bot check), `not-html`, `error`, with a plain message.

## Quick start

1. Create an Apify account and copy your API token (Apify Console, Settings, API & Integrations).
2. Run one of the examples:

```bash
export APIFY_TOKEN=your_token

# Python
pip install "apify-client>=3"
python examples/run.py

# JavaScript (Node.js 18+)
npm install apify-client@3
node examples/run.mjs
```

The core of the Python example:

```python
import os
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])
run = client.actor("88apps/contact-details").call(run_input={
    "websites": ["apify.com", "python.org", "basecamp.com"],
    "maxPagesPerSite": 4,
})
for site in client.dataset(run.default_dataset_id).iterate_items():
    print(site["domain"], site["status"], site["emails"], site["phones"], site["socials"])
```

## Sample output

One row per website. Field names are the actor's real output; the values below are samples.

```json
{
  "input": "example.com",
  "domain": "example.com",
  "finalUrl": "https://www.example.com/",
  "status": "ok",
  "companyName": "Sample Company Inc.",
  "emails": ["hello@example.com", "support@example.com"],
  "emailDetails": [
    { "email": "hello@example.com", "source": "mailto", "foundOn": "https://www.example.com/contact", "mx": true },
    { "email": "support@example.com", "source": "cloudflare", "foundOn": "https://www.example.com/", "mx": true }
  ],
  "phones": ["+1 555 010 0000"],
  "phoneDetails": [{ "phone": "+1 555 010 0000", "source": "tel-link", "foundOn": "https://www.example.com/contact" }],
  "socials": {
    "linkedin": "https://www.linkedin.com/company/sample-company",
    "github": "https://github.com/sample-company",
    "twitter": "https://x.com/samplecompany"
  },
  "address": "1 Sample Street, Sample City, 00000, US",
  "pagesRead": 4,
  "pages": ["https://www.example.com/", "https://www.example.com/contact", "https://www.example.com/about", "https://www.example.com/legal"],
  "message": null,
  "mxFound": true,
  "scrapedAt": "2026-12-10T08:00:00.000Z"
}
```

Email `source` is one of `mailto`, `json-ld`, `cloudflare`, `obfuscated`, `text`, `html`. Phone `source` is `tel-link`, `json-ld` or `text`. When the site redirects to another domain, the row adds `redirectedTo`.

## Input

| Field | Type | Default | Notes |
|---|---|---|---|
| `websites` | array of strings | required | Domains or links (`apify.com`, `https://www.example.com/contact`). http, https and www forms of one site are read once. |
| `maxPagesPerSite` | integer 0-20 | `4` | Extra pages besides the home page. `0` = home page only. All pages are in the one price. |
| `onlyWithContacts` | boolean | `false` | Skip, and don't pay for, sites with no email or phone. |
| `maxConcurrency` | integer 1-20 | `5` | Websites in parallel. |
| `proxyConfiguration` | object | direct, proxy on block | By default only a blocked or failed request is retried through the Apify proxy. |

## Price

USD 2.00 per 1,000 websites (USD 0.002 each), however many pages are read. A domain that does not exist is a free row (`not-found`). A site that exists but can't be read (bot check, error) is a row with its status and is charged, unless `onlyWithContacts` is on. Pass a maximum charge per run (`max_total_charge_usd` in Python, `maxTotalChargeUsd` in JavaScript) and the actor stops there. Check the [Store page](https://apify.com/88apps/contact-details) for the current price.

## Ready-made examples on Apify

- [Find emails and phone numbers from a list of websites](https://apify.com/88apps/contact-details/examples/emails-phones-from-website-list)
- [Get LinkedIn, Instagram and X profiles of companies](https://apify.com/88apps/contact-details/examples/company-social-profiles-from-websites)
- [Enrich a lead list: pay only for sites with contacts](https://apify.com/88apps/contact-details/examples/enrich-leads-only-sites-with-contacts)

## FAQ

**How do I extract emails from a list of websites?**
Put the domains in `websites` and run the actor. You get one row per site with `emails` and `emailDetails`. Download the dataset as CSV or Excel.

**Does it find emails hidden by Cloudflare?**
Yes. It decodes Cloudflare email protection, and also reads mailto links, the page's code, JSON-LD data and simple `[at]` / `[dot]` obfuscations.

**Does it verify emails?**
It checks that each email's domain has MX records (`mx: true/false`). It does not verify mailboxes and does not guess addresses like first.last@.

**How do I find a company's LinkedIn or Instagram from its website?**
The `socials` field has the profile links the site links to, by network.

**Do I pay for sites with no contacts?**
Turn on `onlyWithContacts` and sites with no email or phone are not saved or charged. Domains that don't resolve are always free.

## Limits

- Plain HTTP, no browser. Sites that build their page only with JavaScript, or sit behind a bot check, return few or no contacts. The row says `blocked` when a bot check answered.
- Emails found in the text can belong to other companies mentioned on the site. `foundOn` and the own-domain ordering help you filter.
- Up to 90 seconds per site; the row's `message` says when it stopped early.

## Related

- [app-store-google-play-reviews-scraper](https://github.com/manduks/app-store-google-play-reviews-scraper): App Store and Google Play reviews, every country, no 500 cap
- [app-store-keyword-rank-tracker](https://github.com/manduks/app-store-keyword-rank-tracker): App Store and Google Play keyword ranks per country
- [shopify-products-scraper](https://github.com/manduks/shopify-products-scraper): Shopify catalogs and price and stock changes
- [telegram-channel-scraper](https://github.com/manduks/telegram-channel-scraper): posts, views and reactions from public Telegram channels
- [google-ads-transparency-scraper](https://github.com/manduks/google-ads-transparency-scraper): a competitor's Google ads from the Ads Transparency Center
- [youtube-transcript-scraper](https://github.com/manduks/youtube-transcript-scraper): transcripts of YouTube videos, playlists and channels

## License

MIT for the code in this repository. See [LICENSE](LICENSE).
