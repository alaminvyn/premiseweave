# PremiseWeave: Revocable Claim Support on GenLayer

PremiseWeave is a standalone GenLayer Intelligent Contract that records what supports a claim and determines what remains valid when a premise is withdrawn. It uses a bounded directed acyclic graph with independently assessed alternative support sets.

GenLayer consensus determines whether each set of previously registered statements entails a new claim. The leader and validators evaluate the same material under a fixed rubric, and the contract compares canonical verdicts. Only a supported set of active parents contributes to validity. Revocation then recomputes the graph deterministically. Root premises are issuer declarations whose factual authenticity is outside the contract's scope.

On Clarke, eight application transactions finalized successfully. The positive assessment recorded two supported alternatives. A separate negative assessment recorded an unsupported set and stayed inactive. The first revocation left the positive claim and its descendant active through the surviving root. The second revocation removed that last path and made both claims inactive. The finalized deployed source matched the submitted contract byte for byte.

A separate constructor-only deployment finalized on Studionet. Its recorded source and deployment calldata matched the published contract, and its finalized graph is empty. The functional demonstration is on Clarke.

- Explorer Contract URL: [Studionet contract](https://explorer-studio.genlayer.com/address/0x4364493ee771f86100c6Bb03Dd83B2438Ac1bca5)
- Studionet receipt: [Finalized constructor deployment](https://explorer-studio.genlayer.com/tx/0x6f4166acd321586b80fba398727578b2052ef13a3b5ab9dac65fd9082676f379)
- Clarke functional contract: `0xcfc99a10e0fa2c7aeb794721cc59bf77542c3eaa` (chain 4221)
- Evidence: [Clarke final audit](evidence/clarke-final-audit.json) and [Studionet deployment summary](evidence/studionet-deployment.json)
- Local validation: GenVM lint and contract validation passed, along with 11 Direct Mode tests.
- Reviewer material: [Run guide](reviewer-guide.md) and [verification evidence](verification.md)
- GitHub repository: [alaminvyn/premiseweave](https://github.com/alaminvyn/premiseweave)
