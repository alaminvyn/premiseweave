# PremiseWeave

PremiseWeave is a standalone GenLayer Intelligent Contract for tracking which premises support a claim. The leader and validators independently judge whether each proposed set of premises entails the claim. The contract accepts only a canonical verdict agreed through GenLayer consensus. After a premise is revoked, the graph deterministically recalculates which claims still have support.

**Root premises are issuer declarations.** PremiseWeave does not independently authenticate them as real-world facts. Its semantic decisions are scoped to the statements supplied.

## Contract

- The graph has at most 12 immutable nodes. Each derived claim can cite up to two support sets of one to three earlier active nodes. Lower IDs enforce acyclicity.
- Only `SUPPORTED` sets count. Every parent in a set must be active. Any surviving supported set keeps the claim active.
- The deployer curates claims. The deployer and designated issuer can declare roots. The issuer can revoke its own roots, and the curator can revoke either issuer's roots. Revocation is irreversible.
- Each validator makes an independent judgment under a frozen rubric. The contract bounds input, checks parent IDs and verdicts, and requires literal excerpts from each parent for `SUPPORTED`. An agreed `AMBIGUOUS` result contributes no support. Prompts treat submitted text as untrusted data.

| Method | Purpose |
| --- | --- |
| `declare_premise(statement)` | Append an issuer declaration and return its node ID. |
| `assess_claim(statement, support_sets_json)` | Assess and append a claim with canonical support-set verdicts. |
| `revoke_premise(premise_id)` | Permanently revoke an authorized root premise. |
| `get_graph()` | Read node records, active flags, surviving sets, and revocation markers. |

## Clarke demonstration

Contract address `0xcfc99a10e0fa2c7aeb794721cc59bf77542c3eaa`, chain **4221**. The deployment finalized successfully, and the finalized on-chain source matched [the local contract](contracts/premiseweave.py) byte for byte. All eight application transactions finalized successfully. The intermediate readback showed nodes 3 and 5 surviving the first revocation. After the second revocation, the finalized graph showed two revoked roots and no active nodes.

- [Reviewer guide](docs/reviewer-guide.md) gives the fixtures and expected results.
- [Verification evidence](docs/verification.md) lists transaction links, protocol IDs, recorded states, and read-only reproduction steps.

## Studionet explorer deployment

A separate constructor-only deployment of the same source finalized successfully on Studionet, chain **61999**. Its finalized graph contains zero nodes and zero revocations. Clarke remains the functional demonstration covering all eight application transactions. [Studionet contract explorer](https://explorer-studio.genlayer.com/address/0x4364493ee771f86100c6Bb03Dd83B2438Ac1bca5) · [Deployment transaction](https://explorer-studio.genlayer.com/tx/0x6f4166acd321586b80fba398727578b2052ef13a3b5ab9dac65fd9082676f379) · [Verification details](docs/verification.md#studionet-constructor-only-deployment)

## Local verification

The compatible GenVM v0.4 runner is pinned in the contract header. Use Python 3.12 and the versions in [requirements-dev.txt](requirements-dev.txt). With the pinned development dependencies and GenVM manager release `v0.6.0-rc14` available:

```sh
GENVM_VERSION=v0.6.0-rc14 genvm-lint check contracts/premiseweave.py
test_workspace=$(mktemp -d)
cp -R contracts tests "$test_workspace/"
(cd "$test_workspace" && GENVM_VERSION=v0.6.0-rc14 python -m pytest -q -p no:cacheprovider -W error::RuntimeWarning tests/direct)
```

The isolated test workspace keeps generated test artifacts separate from the reviewer evidence. The final audit passed lint, contract validation, and 11 Direct Mode tests with serialization checks enabled. The suite includes replayed validator agreement and disagreement, alternative-path survival, transitive invalidation, and authorization. The local model judgments are mocked.

## License

[MIT](LICENSE). The live demonstration used fictional inputs on testnet. Validator judgment is scoped to the supplied text and can be fallible. The rebuilt audit bundle contains finalized public-chain data. The earlier intermediate observation is documented separately.
