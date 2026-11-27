# Arkham API Whale Ranking: Turn Raw Wallet Addresses into a Named, Balance-Ranked Customer List

> **Full write-up:** [Know Your Whales: Turn Raw Wallet Addresses Into a Ranked Customer List via Arkham API](https://www.scalolabs.com/blog/web3-analytics/know-your-whales-turn-raw-wallet-addresses-into-a-ranked-customer-list-arkham-api)

## What this does

Your database knows a wallet moved $50,000 through you last month. It does not know whether that is a retail trader's whole net worth or a fund's rounding error. This script uses the [Arkham](https://www.arkm.com/) API to find out. GMX is the demo product because it is public and fully attributed; swap the entity id for your own protocol.

1. Pulls everyone who moved value with the entity in the last 30 days (limited to 100 for the test).
2. Drops contracts and the null address (`0x000...000`, a burn address whose balance can come back as a nonsense number that would top your ranking).
3. Names the rest with one batch call (up to 1000 addresses per call; the script notes it costs 500 credits).
4. Pulls each wallet's current balance.
5. Prints a ranked table and saves `gmx_whales.csv`.

Set expectations before running at scale: in the post's run, only about 15 percent of ~80 wallets came back with a readable name (an ENS handle or a username on another indexed platform). That is normal for retail wallets. Measure your own coverage before building a workflow that assumes every wallet gets a name.

## Business use case for marketers

Compare **volume moved** to **balance held**:

- A wallet that moved $150M while holding $3M is a high-frequency trader: fees and execution speed are what they notice, so that is your product-improvement outreach list.
- A wallet that moved $10M while holding $70M is mostly parked capital: relationship management, not latency.

If Arkham returns an `arkhamEntity`, pull the whole firm's balance too (`/balances/entity/{entity_id}`): sizing the wallet tells you who to contact, sizing the firm tells you how big the account could become. See the write-up for that extra call.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ARKHAM_API_KEY=your_arkham_api_key_here
python rank_whales.py
```

## Required keys

| Variable | Required | Purpose |
|---|---|---|
| `ARKHAM_API_KEY` | Yes | Arkham API access (`API-Key` header). Never commit a real key. |

The script is the stitched, runnable version from the post. Field names follow the Arkham API responses as shown there; check Arkham's API docs if a field changes.

## Files

| File | Source |
|---|---|
| `rank_whales.py` | Verbatim from the post's full script. Changes: key read from `ARKHAM_API_KEY`; a collapsed `\n` in the final print restored. |
| `requirements.txt` | `requests` |
| `.env.example` | Placeholder for the API key |

## Author

Built by [Adil Khan](https://www.scalolabs.com) at [Scalo Labs](https://www.scalolabs.com) · [LinkedIn](https://www.linkedin.com/in/madilkhan) · [All write-ups](https://www.scalolabs.com/blog)

Questions or improvements? Open an issue.

## License

MIT. See [LICENSE](LICENSE).
