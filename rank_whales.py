"""
Full script for "Know Your Whales" - Arkham API blog post.

Pulls GMX's counterparties (last 30 days), names them via batch
enrichment, then values each wallet by comparing volume moved to
current balance held.

Source: verbatim from the blog post
https://www.scalolabs.com/blog/web3-analytics/know-your-whales-turn-raw-wallet-addresses-into-a-ranked-customer-list-arkham-api

Changes vs the post (nothing else is altered):
  1. API_KEY is read from the ARKHAM_API_KEY environment variable
     (falls back to the post's placeholder string).
  2. The "\n" in the final print(f"...") was restored; the blog page
     rendering had collapsed it into a literal line break.

Set your real Arkham API key in the environment before running.
Requires: pip install requests
"""

import os
import requests

API_KEY = os.environ.get("ARKHAM_API_KEY", "your-top-secret-arkham-api-key")
HEADERS = {"API-Key": API_KEY}

#%% Step 1: pull GMX's counterparties over the last 30 days

resp = requests.get(
    "https://api.arkm.com/counterparties/entity/gmx",
    params={"timeLast": "30d", "limit": 100},
    headers=HEADERS,
)
resp.raise_for_status()
counterparties = resp.json()

print("Chains returned:", list(counterparties.keys()))

#%% Step 2: pull out real wallets, skip contracts and the null address

NULL_ADDRESS = "0x0000000000000000000000000000000000000000"

addresses = []
for chain, rows in counterparties.items():
    for row in rows:
        addr_info = row["address"]
        addr = addr_info["address"]
        if not addr_info.get("contract") and addr.lower() != NULL_ADDRESS.lower():
            addresses.append(addr)

print(f"Found {len(addresses)} non-contract wallet addresses")

if not addresses:
    print("No wallets found - stop here and check Step 1's output before continuing.")

#%% Step 3: batch-name them (up to 1000 per call, costs 500 credits)

resp = requests.post(
    "https://api.arkm.com/intelligence/address_enriched/batch",
    headers=HEADERS,
    json={"addresses": addresses},
)
resp.raise_for_status()
named = resp.json()["addresses"]

print(f"Named {len(named)} addresses")

#%% Step 4: for each named wallet, pull its current balance

results = []

for address, info in named.items():
    entity = info.get("arkhamEntity")
    label = info.get("arkhamLabel")
    name = entity["name"] if entity else (label["name"] if label else address)

    bal_resp = requests.get(
        f"https://api.arkm.com/balances/address/{address}",
        headers=HEADERS,
    )
    if bal_resp.status_code != 200:
        print(f"  balance lookup failed for {address}: {bal_resp.status_code}")
        continue

    total_balance = bal_resp.json()["totalBalance"]
    total_held = sum(total_balance.values())

    results.append({
        "address": address,
        "name": name,
        "held": total_held,
    })

print(f"Valued {len(results)} wallets")

#%% Step 5: print a simple ranked table

print(f"{'Name':30} {'Address':44} {'Held (USD)':>15}")
print("-" * 92)
for r in sorted(results, key=lambda x: x["held"], reverse=True):
    print(f"{r['name'][:30]:30} {r['address']:44} {r['held']:>15,.2f}")

#%% Step 6: save to CSV

import csv

out_path = "gmx_whales.csv"
with open(out_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["name", "address", "held"])
    writer.writeheader()
    writer.writerows(sorted(results, key=lambda x: x["held"], reverse=True))

print(f"\nSaved {len(results)} rows to {out_path}")
