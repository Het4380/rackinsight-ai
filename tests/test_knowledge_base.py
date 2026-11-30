"""Functional tests: does the knowledge base load and match the right failures?"""
import pytest

from rackinsight.knowledge_base import find_entries, load_kb

REQUIRED_FIELDS = ["id", "title", "log_signatures", "likely_causes",
                   "required_evidence", "checks", "corrective_actions", "rerun_tests"]


def test_kb_has_ten_complete_entries():
    kb = load_kb()
    assert len(kb) == 10
    for entry in kb:
        for field in REQUIRED_FIELDS:
            assert entry[field], f"{entry.get('id')} is missing {field}"


def test_ids_are_unique():
    ids = [e["id"] for e in load_kb()]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("message, expected_id", [
    ("CT Validation failed: Expected 18 servers, found 17", "CT_MISSING_SERVER"),
    ("tray 5 host stuck in POST after power cycle", "HOST_STUCK_POST"),
    ("Get Computes Data says compute node unreachable on CT03", "COMPUTE_UNREACHABLE"),
    ("BMC firmware update failed on CT08", "BMC_FW_UPDATE_FAILED"),
    ("TOR unreachable on rack 2", "TOR_UNREACHABLE"),
    ("link training failed on CT07 port 3", "CC_LINK_TRAINING_FAILED"),
    ("NVLMapper says expected GPU missing on CT02", "NVLMAPPER_GPU_MISSING"),
    ("NvlBwStress bandwidth below threshold on CT11", "NVL_BW_BELOW_THRESHOLD"),
    ("got XID 79 on GPU 3 of CT06", "XID_79_GPU_OFF_BUS"),
    ("ECC error detected during memory check on CT04", "MEMORY_ECC_ERROR"),
])
def test_each_failure_is_matched(message, expected_id):
    assert expected_id in [e["id"] for e in find_entries(message)]


def test_matching_ignores_case():
    assert [e["id"] for e in find_entries("XID 79")] == [e["id"] for e in find_entries("xid 79")]


def test_unknown_failure_matches_nothing():
    assert find_entries("the fan on CT01 is making a loud noise") == []