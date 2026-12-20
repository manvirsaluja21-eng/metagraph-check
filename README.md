# Metagraph Check

**Did the miner improve, or did its slot change hands?** This offline Python tool compares two Bittensor subnet snapshots by public hotkey. It flags membership changes, changes in UID and relative incentive drops of 50% or more. It never requests a wallet or contacts an external service.

## Live walkthrough

With Python 3.9+ installed, clone this repository and run the self-contained demo.

```sh
git clone https://github.com/manvirsaluja21-eng/metagraph-check.git
cd metagraph-check
python3 metagraph_check.py --demo
```

The synthetic example has two blocks on subnet 1.

| UID | Block 100 | Block 110 |
|---|---|---|
| 0 | A · 0.60 | C · 0.80 |
| 1 | B · 0.40 | A · 0.20 |

Reading only slot 0 suggests a gain. Follow A instead. Its incentive fell by two thirds. The demo reports both the UID change and the decline, plus B leaving and C joining. Compare the output with [example.json](example.json). The demo also checks that duplicate UIDs, mismatched arrays, reversed or equal block order (equal in the test) and cross-subnet comparisons are rejected.

## Use your own data

Save two JSON files from the same network and subnet, in chronological order. In an existing Python session with a synced metagraph object m, export each snapshot under a different name.

```python
import json
with open("before.json", "w") as f:
    json.dump(dict(netuid=int(m.netuid), block=int(m.block),
                   hotkeys=list(m.hotkeys), uids=m.uids.tolist(),
                   incentive=m.incentive.tolist()), f)
```

Run `python3 metagraph_check.py before.json after.json`. Each output row contains the hotkey, event and either the affected UID or a before/after pair. An empty list means no tracked events. Snapshot arrays must be aligned. Incentive values range from zero to one.

## Scope and rollout

Built with AI assistance during the 2026 Bittensor Global Hackathon for Developer Tools & Infrastructure. Only synthetic data has been tested. A hotkey change can reflect rotation. The report cannot establish ownership, cause or earnings. The caller must verify the network. Indexing uses linear memory and sorted reporting takes O(n log n) time.

Start with subnet maintainers reviewing incidents. Invite them to reproduce the demo and test private exports locally. Use feedback to prioritize SDK compatibility tests, configurable thresholds and CI alerts. Keep the CLI free and explore paid integration support only after validating demand.
