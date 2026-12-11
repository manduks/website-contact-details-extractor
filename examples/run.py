"""Get emails, phones and social profiles of websites with the 88apps/contact-details actor on Apify.

Store page: https://apify.com/88apps/contact-details

Setup:
    pip install "apify-client>=3"
    export APIFY_TOKEN=your_token   # Apify Console > Settings > API & Integrations

Run:
    python run.py
"""
import os
from decimal import Decimal

from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

# Three websites; the home page plus up to 4 likely contact pages each.
run_input = {
    "websites": ["apify.com", "python.org", "basecamp.com"],
    "maxPagesPerSite": 4,
}

# Starts the actor and waits for it to finish. USD 0.002 per website: 3 sites = USD 0.006.
run = client.actor("88apps/contact-details").call(
    run_input=run_input,
    max_total_charge_usd=Decimal("0.05"),
)
if run is None:
    raise SystemExit("The run did not finish.")
print(f"Run {run.id} finished with status {run.status}")

for site in client.dataset(run.default_dataset_id).iterate_items():
    print(f'== {site["domain"]} ({site["status"]}) {site["companyName"] or ""}')
    for e in site["emailDetails"]:
        print(f'   email  {e["email"]}  source={e["source"]}  mx={e["mx"]}  on {e["foundOn"]}')
    for p in site["phones"]:
        print(f"   phone  {p}")
    for network, url in site["socials"].items():
        print(f"   {network:9} {url}")
    if site["message"]:
        print(f'   note: {site["message"]}')
