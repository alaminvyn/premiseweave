# PremiseWeave reviewer guide

The demo uses fictional library hours to make the distinction between semantic support and graph validity easy to inspect. The two root statements are declarations by the approved Clarke test wallet. The leader and validators judge what follows from those statements. Revocation updates validity deterministically and makes no model call.

## Choose the evidence for your review

Use the Studionet address page to verify the separate deployment and its finalized constructor receipt. The empty graph reflects the constructor-only scope. Use the Clarke run below to review all seven application writes after deployment, including both semantic outcomes and both revocation stages. [Studionet contract explorer](https://explorer-studio.genlayer.com/address/0x4364493ee771f86100c6Bb03Dd83B2438Ac1bca5) · [Studionet deployment receipt](https://explorer-studio.genlayer.com/tx/0x6f4166acd321586b80fba398727578b2052ef13a3b5ab9dac65fd9082676f379)

## Review the captured Clarke run

Use the transaction links and readbacks in [verification evidence](verification.md). The approved test wallet is `0xf6dBF59cCaA56D044c3e7Bb72a136B96C277d52B`. The deployed contract is `0xcfc99a10e0fa2c7aeb794721cc59bf77542c3eaa`.

| Node | Submitted statement | Support sets | Observed outcome |
| --- | --- | --- | --- |
| 1 | The north library entrance is open at noon on Saturday. | Issuer declaration | Active |
| 2 | The south library entrance is open at noon on Saturday. | Issuer declaration | Active |
| 3 | At least one library entrance is open at noon on Saturday. | `[[1],[2]]` | Active. Both sets are `SUPPORTED`. |
| 4 | Both the north and south library entrances are open at noon on Saturday. | `[[1]]` | Inactive. The set is `UNSUPPORTED`. The transaction itself executed successfully. |
| 5 | The library has an open entrance at noon on Saturday. | `[[3]]` | Active. The set is `SUPPORTED`. |

The stored verdict for node 4 is an application result. The contract successfully recorded that the north entrance alone does not establish the south entrance's status. Node 5 depends on node 3 and has no direct edge to either root.

## Live revocation progress

Both revocations finalized successfully. The intermediate observation showed root 1 inactive, node 3 surviving solely through root 2, and node 5 active through node 3. The final audit verified node 3 and downstream node 5 inactive. [Finalized receipts and graph](evidence/clarke-final-audit.json)

| Step | Observed graph |
| --- | --- |
| Revoke root 1 | Root 1 becomes inactive. Root 2 stays active. Node 3 retains only `[[2]]`, and node 5 remains active through `[[3]]`. Node 4 stays inactive. Revocation count is 1. |
| Revoke root 2 after saving the intermediate receipt and finalized graph | Both roots become inactive. Node 3 loses its last support set, and node 5 becomes inactive transitively. Node 4 stays inactive. Revocation count is 2. |

The [verification evidence](verification.md) includes both EVM hashes and GenLayer IDs. The intermediate result is recorded from the earlier finalized read. The audit bundle contains the fresh finalized receipts and terminal graph.
