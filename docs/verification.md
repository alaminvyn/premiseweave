# Deployment and functional verification

## Clarke identity and deployment

- Chain ID **4221**. Clarke AddressManager `0xA79dA7c238905fD0F10298cD579B0733ad1B1d0E`.
- Intelligent Contract `0xcfc99a10e0fa2c7aeb794721cc59bf77542c3eaa`.
- Source SHA-256 `9efb94647ef16837ecc056a1dd3f8789f20a1053093dc43986108b57a8805ad6`.
- Runner `py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0` on GenVM v0.4.
- The deployment receipt reached `Finalized / FinishedWithReturn`. Finalized source matched the local file byte for byte. The initial finalized graph was empty, with the test wallet set as curator and issuer. [Deployment receipt and source check](evidence/clarke-final-audit.json)

## Observed transactions

All rows had successful EVM receipts and GenVM execution `FinishedWithReturn`. Status is the last saved status of each receipt.

| Action | GenLayer protocol ID | Saved status | EVM explorer |
| --- | --- | --- | --- |
| Deploy | `0x9766a7951747165488e1c610c14c735c9835a93699df17272f995bf048a25ed0` | Finalized | [Deployment](https://scan.testnet-chain.genlayer.com/tx/0xd326a466763e14027e958cf4056f03fd6ba65c76c73012da4d1ef2c43fbb5115) |
| Declare north | `0x3d8682ba232e9d0253be4834a03de58a353f29b613677ebb67551fb9c07ef2c6` | Finalized | [North](https://scan.testnet-chain.genlayer.com/tx/0x837eab7c9e8ed8663b49603ed266fdc16321f2230a8c505aedc9e556be6f0e38) |
| Declare south | `0x5676b036935e415c02e022ff459647a43b9e85871bc595a309c58beb79603b03` | Finalized | [South](https://scan.testnet-chain.genlayer.com/tx/0x5f37450bea94731ab31aa3006b830df1e82a74201cc5f58982a357f474fd07ce) |
| Positive assessment | `0x2191365e26e03f9ff74cb7496b7db0b90515f06f3d0f97b1879b1a60e8729b64` | Finalized | [Positive](https://scan.testnet-chain.genlayer.com/tx/0x4b285cc630d6c1c294c848c0ac2541d21fd52b28ae24977778ca5a6b0019847f) |
| Negative assessment | `0xf3b9816a6ce8bc6e8083a4fa62710f4b5c782f08d010b4754901f759efb5959e` | Finalized | [Negative](https://scan.testnet-chain.genlayer.com/tx/0x4831381a08f94e800016979f290fe09a55c65b6bb77241f833696c6ea52bc19f) |
| Downstream assessment | `0x003055b4dc49edc29a70d7116b6fa3fbf3a8eb5728deab89ed62a6c4db0f0dc9` | Finalized | [Downstream](https://scan.testnet-chain.genlayer.com/tx/0xfe6d1a1e3f8b682625e667203c5978afcea67b06b6fc8a753ba5fd21023aa2a7) |
| Revoke root 1 | `0x5c726f9da4d682189bdd46d8b67a1e2bb6ea049fea383e80eabb13dd423e8f44` | Finalized | [First revocation](https://scan.testnet-chain.genlayer.com/tx/0xe98c7997af63227f799be50ed6e78e8decb6b614350b1577d33759850b7eb5f3) |
| Revoke root 2 | `0xdd1516e5adf100b5ab430b0e20d570d0146f763296f4df5ddb65148bd2202e45` | Finalized | [Final revocation](https://scan.testnet-chain.genlayer.com/tx/0xb5fa6cf32c4eabca23a2783ca3ee0e549a0ce3c7b4434ad53972cdd56870ca0a) |

## Graph and fees

The previously verified intermediate finalized graph preserved node 3 through `[[2]]` and node 5 through `[[3]]`. The final audit read two revocations, both roots inactive, no surviving set for node 3, and node 5 inactive through node 3. Node 4 remained inactive.

| Fee component | Test GEN |
| --- | ---: |
| Eight protocol deposits | 0.032000000000082816 |
| Actual L2 gas on the eight application transactions | 0.000257568750000000 |
| Gross before refunds | 0.032257568750082816 |
| Eight on-chain fee refunds | 0.031982571830074465 |
| Net wallet cost for the eight transactions | **0.000274996920008351** |

The approved gross ceiling was 0.03326 test GEN. Deposit refunds were verified using the indexed `FeesRefunded` events for the eight protocol IDs and the approved wallet. The run required no additional owner-submitted finalization transactions.

[Final audit bundle](evidence/clarke-final-audit.json) contains the refreshed finalized receipts, raw refund events, exact deployed source response, and terminal graph. Earlier raw intermediate captures were cleared by the local test runner during the final audit. The intermediate result remains recorded in the verification notes and checkpoint.

## Read-only checks

1. Use Clarke node RPC `https://rpc.clarke.genlayer.com`. The EVM transaction receipt identifies the envelope and carries a Clarke consensus log with the GenLayer ID. For each ID above, call `gen_getTransactionReceipt` with `[{"txId":"<GenLayer protocol ID>"}]`. Check the recipient, `statusName`, `txExecutionResultName`, and `result`.
2. To verify the deployed source, call `gen_getContractCode` with `[{"address":"0xcfc99a10e0fa2c7aeb794721cc59bf77542c3eaa","status":"finalized"}]`. Decode the returned Base64 and compare its SHA-256 with the source fingerprint above.
3. To inspect the graph, encode `get_graph()` with `genlayer-py`, then call `gen_call` with `type: "read"`, the contract address, a public caller address, and the SDK-serialized calldata. Use `status: "finalized"` and `transaction_hash_variant: "latest-final"` for the finalized-view request. Decode the response calldata and parse the JSON string. Verify finality independently with each transaction receipt.

The receipts preserve consensus vote records and execution results. They do not establish unanimous agreement or provide a complete transcript of each validator's independent judgment.

## Studionet constructor-only deployment

Studionet, chain **61999**, reported `FINALIZED / FINISHED_WITH_RETURN` for one constructor deployment. Its EVM receipt succeeded. The finalized `get_graph()` returned zero nodes and zero revocations, with the approved test address as curator and issuer. The public explorer address page was reachable and included the deployed address. [Studionet contract explorer](https://explorer-studio.genlayer.com/address/0x4364493ee771f86100c6Bb03Dd83B2438Ac1bca5) · [Deployment transaction](https://explorer-studio.genlayer.com/tx/0x6f4166acd321586b80fba398727578b2052ef13a3b5ab9dac65fd9082676f379)

The source bytes in the finalized deployment record and in the encoded deployment calldata each matched the published source byte for byte. All three copies have SHA-256 `9efb94647ef16837ecc056a1dd3f8789f20a1053093dc43986108b57a8805ad6`. The separate Studionet `gen_getContractCode` request returned an internal database error, so the comparison uses the finalized transaction record and its calldata. [Studionet evidence summary](evidence/studionet-deployment.json)

This Studionet deployment provides an explorer address and a verified constructor result. The semantic assessments, alternative-path survival, and transitive invalidation were exercised in the eight finalized Clarke transactions above. Studionet's gross deployment cost was **0.000378878400010352 test GEN**, accounted for separately from the Clarke run.
