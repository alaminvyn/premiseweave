import json

import pytest


CONTRACT = "contracts/premiseweave.py"
RUNNER_RELEASE = "v0.6.0-rc14"
MUSEUM = "The museum opens at noon on Saturday."
NOTICE = "The museum notice says the museum opens at noon on Saturday."
CLAIM = "Visitors can enter the museum at noon on Saturday."


@pytest.fixture
def weave(direct_deploy, direct_vm, direct_alice, direct_bob):
    direct_vm.sender = direct_alice
    direct_vm.check_pickling = True
    return direct_deploy(CONTRACT, "0x" + direct_bob.hex(), sdk_version=RUNNER_RELEASE)


def _mock(vm, *sets):
    vm.clear_mocks()
    response = {"sets": [
        {"parents": parents, "verdict": verdict, "quotes": quotes}
        for parents, verdict, quotes in sets
    ]}
    vm.mock_llm(r"(?s)^PremiseWeave support review v1.*", json.dumps(json.dumps(response)))


def _graph(weave):
    return json.loads(weave.get_graph())


@pytest.mark.parametrize("verdict,quotes,active", [
    ("SUPPORTED", ["opens at noon on Saturday"], True),
    ("UNSUPPORTED", [], False),
    ("AMBIGUOUS", [], False),
])
def test_canonical_outcomes(weave, direct_vm, verdict, quotes, active):
    assert weave.declare_premise(MUSEUM) == 1
    _mock(direct_vm, ([1], verdict, quotes))
    assert weave.assess_claim(CLAIM, "[[1]]") == 2
    assert direct_vm.run_validator()
    graph = _graph(weave)
    assert "issuer declarations" in graph["root_disclosure"]
    assert graph["nodes"][1]["active"] is active
    assert graph["nodes"][1]["support_sets"] == [{"parents": [1], "verdict": verdict}]


def test_validator_replays_independently(weave, direct_vm):
    weave.declare_premise(MUSEUM)
    _mock(direct_vm, ([1], "SUPPORTED", ["opens at noon"]))
    weave.assess_claim(CLAIM, "[[1]]")
    _mock(direct_vm, ([1], "SUPPORTED", ["at noon on Saturday"]))
    assert direct_vm.run_validator()
    _mock(direct_vm, ([1], "AMBIGUOUS", []))
    assert not direct_vm.run_validator()
    _mock(direct_vm, ([True], "SUPPORTED", ["opens at noon"]))
    assert not direct_vm.run_validator()


def test_revocation_preserves_alternative_and_invalidates_descendants(weave, direct_vm):
    weave.declare_premise(MUSEUM)
    weave.declare_premise(NOTICE)
    _mock(direct_vm, ([1], "SUPPORTED", ["opens at noon"]), ([2], "SUPPORTED", ["museum opens at noon"]))
    weave.assess_claim(CLAIM, "[[2],[1]]")
    assert direct_vm.run_validator()
    _mock(direct_vm, ([3], "SUPPORTED", ["enter the museum"]))
    weave.assess_claim("The museum allows Saturday noon entry.", "[[3]]")
    assert direct_vm.run_validator()
    direct_vm.clear_mocks()

    weave.revoke_premise(1)
    graph = _graph(weave)
    assert [node["active"] for node in graph["nodes"]] == [False, True, True, True]
    assert graph["nodes"][2]["surviving_sets"] == [[2]]
    assert graph["nodes"][0]["revoked_at"] == 1

    weave.revoke_premise(2)
    graph = _graph(weave)
    assert graph["revocation_count"] == 2
    assert [node["active"] for node in graph["nodes"]] == [False, False, False, False]
    assert graph["nodes"][2]["surviving_sets"] == []
    with direct_vm.expect_revert("ALREADY_REVOKED"):
        weave.revoke_premise(1)


def test_non_supported_alternative_cannot_keep_claim_active(weave, direct_vm):
    weave.declare_premise(MUSEUM)
    weave.declare_premise("The museum opens at dusk on Sunday.")
    _mock(direct_vm, ([1], "SUPPORTED", ["opens at noon"]), ([2], "UNSUPPORTED", []))
    weave.assess_claim(CLAIM, "[[1],[2]]")
    weave.revoke_premise(1)
    assert _graph(weave)["nodes"][2]["active"] is False


def test_revocation_authority(weave, direct_vm, direct_alice, direct_bob, direct_charlie):
    weave.declare_premise(MUSEUM)
    direct_vm.sender = direct_bob
    weave.declare_premise(NOTICE)
    with direct_vm.expect_revert("PREMISE_OWNER_ONLY"):
        weave.revoke_premise(1)
    direct_vm.sender = direct_charlie
    with direct_vm.expect_revert("ISSUER_ONLY"):
        weave.revoke_premise(2)
    with direct_vm.expect_revert("ISSUER_ONLY"):
        weave.declare_premise("An unauthorized statement.")
    assert _graph(weave)["revocation_count"] == 0
    direct_vm.sender = direct_bob
    with direct_vm.expect_revert("CURATOR_ONLY"):
        weave.assess_claim(CLAIM, "[[1]]")
    weave.revoke_premise(2)
    direct_vm.sender = direct_alice
    weave.revoke_premise(1)
    assert _graph(weave)["revocation_count"] == 2


def test_rejects_bad_references_without_calling_model(weave, direct_vm):
    weave.declare_premise(MUSEUM)
    weave.declare_premise(NOTICE)
    for raw, error in [
        ("[[true]]", "INVALID_PARENT"),
        ("[[3]]", "INVALID_PARENT"),
        ("[[1,1]]", "DUPLICATE_PARENT"),
        ("[[1,2],[2,1]]", "DUPLICATE_SUPPORT_SET"),
        ("[[1],[2],[1,2]]", "INVALID_SUPPORT_SETS"),
    ]:
        with direct_vm.expect_revert(error):
            weave.assess_claim(CLAIM, raw)
    weave.revoke_premise(1)
    with direct_vm.expect_revert("INACTIVE_PARENT"):
        weave.assess_claim(CLAIM, "[[1]]")
    assert len(_graph(weave)["nodes"]) == 2


def test_invalid_response_does_not_create_node(weave, direct_vm):
    weave.declare_premise(MUSEUM)
    _mock(direct_vm, ([1], "SUPPORTED", ["invented evidence"]))
    with direct_vm.expect_revert("INVALID_MODEL_QUOTES"):
        weave.assess_claim(CLAIM, "[[1]]")
    assert len(_graph(weave)["nodes"]) == 1


def test_duplicate_byte_limit_and_capacity(weave, direct_vm):
    weave.declare_premise(MUSEUM)
    with direct_vm.expect_revert("DUPLICATE_STATEMENT"):
        weave.declare_premise(MUSEUM.upper().replace(" ", "  "))
    with direct_vm.expect_revert("STATEMENT_TOO_LONG"):
        weave.declare_premise("é" * 193)
    for number in range(2, 13):
        assert weave.declare_premise(f"Issuer declaration {number}.") == number
    with direct_vm.expect_revert("GRAPH_FULL"):
        weave.declare_premise("One more issuer declaration.")


def test_three_parent_set_requires_every_parent(weave, direct_vm):
    weave.declare_premise("The north entrance is open.")
    weave.declare_premise("The south entrance is open.")
    weave.declare_premise("The east entrance is open.")
    _mock(direct_vm, ([1, 2, 3], "SUPPORTED", [
        "north entrance is open", "south entrance is open", "east entrance is open",
    ]))
    weave.assess_claim("The north, south and east entrances are all open.", "[[3,1,2]]")
    assert direct_vm.run_validator()
    assert _graph(weave)["nodes"][3]["surviving_sets"] == [[1, 2, 3]]
    weave.revoke_premise(2)
    assert _graph(weave)["nodes"][3]["active"] is False
