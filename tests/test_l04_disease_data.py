"""Snapshot l04-2026-12-03-v2: five L04 comparison diseases added to the reviewed pests (D-25)."""

import json
from decimal import Decimal
from pathlib import Path

import pytest
from pydantic import ValidationError
from test_knowledge_verified import V1_PATH, VERIFIED_PATH, call, verified_app

from app.schemas.knowledge import KnowledgeBase
from app.services.knowledge_loader import load_knowledge

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT / "data"
DRAFT_PATH = DATA_ROOT / "review" / "l04_disease_candidates_2026-12-03.json"
DISEASE_CF = {
    "P1": {"G1": 0.8, "G2": 0.2, "G3": 0.4},
    "P2": {"G3": 0.6, "G4": 0.4, "G5": 0.2},
    "P4": {"G8": 0.8, "G9": 0.4, "G10": 0.4, "G11": 0.2},
    "P6": {"G15": 0.6, "G16": 0.6, "G17": 0.2},
    "P8": {"G21": 0.8, "G22": 0.6, "G23": 0.2},
}
HAMA = {"P9", "P10", "P12", "P13", "P14"}


@pytest.fixture(scope="module")
def v2():
    return load_knowledge(VERIFIED_PATH, expected_mode="verified", data_root=DATA_ROOT)


@pytest.fixture(scope="module")
def v1():
    return load_knowledge(V1_PATH, expected_mode="verified", data_root=DATA_ROOT)


def test_v2_has_exactly_ten_classes_and_relations_from_l04(v2):
    assert v2.knowledge_version == "l04-2026-12-03-v2"
    assert v2.domain == "tomato_pests_and_diseases" and v2.mode == "verified"
    assert {pest.id for pest in v2.pests} == HAMA | set(DISEASE_CF)
    assert {pest.id: pest.category for pest in v2.pests} == {
        **{pest_id: "penyakit" for pest_id in DISEASE_CF},
        **{pest_id: "hama" for pest_id in HAMA},
    }
    assert (len(v2.pests), len(v2.symptoms), len(v2.rules)) == (10, 24, 27)
    new_rules = {
        (rule.pest_id, rule.symptom_id): rule.cf_expert
        for rule in v2.rules
        if rule.pest_id in DISEASE_CF
    }
    assert new_rules == {(p, g): cf for p, gs in DISEASE_CF.items() for g, cf in gs.items()}
    assert not {"P3", "P5", "P7", "P11"} & {pest.id for pest in v2.pests}
    assert "SRC-04" not in {source.id for source in v2.sources}
    assert all(rule.validation_status == "verified" for rule in v2.rules)
    assert all(pest.handling is None for pest in v2.pests)
    assert all(source.access_status == "reviewed" and source.url for source in v2.sources)
    assert {source.id for source in v2.sources} == {
        "SRC-01", "SRC-02", "SRC-03", "SRC-05", "SRC-06", "SRC-07",
        "SRC-08", "SRC-09", "SRC-10", "SRC-11", "SRC-12",
    }


def test_new_relations_match_transcribed_mb_md_in_review_draft(v2):
    draft = json.loads(DRAFT_PATH.read_text(encoding="utf-8"))
    by_pair = {(rule.pest_id, rule.symptom_id): rule for rule in v2.rules}
    assert len(draft["rules"]) == 16
    for row in draft["rules"]:
        cf = Decimal(str(row["mb"])) - Decimal(str(row["md"]))
        assert cf > 0
        rule = by_pair[(row["pest_id"], row["symptom_id"])]
        assert Decimal(str(rule.cf_expert)) == cf == Decimal(str(row["cf_expert"]))
        assert rule.source_id == "SRC-01" and "Tabel IV" in rule.source_locator


def test_reviewed_hama_are_unchanged_from_v1(v1, v2):
    old_pests = {pest.id: pest.model_copy(update={"category": None}) for pest in v1.pests}
    new_pests = {
        pest.id: pest.model_copy(update={"category": None})
        for pest in v2.pests
        if pest.id in HAMA
    }
    assert new_pests == old_pests
    assert all(symptom in v2.symptoms for symptom in v1.symptoms)
    assert all(rule in v2.rules for rule in v1.rules)
    assert all(source in v2.sources for source in v1.sources)


def test_decisions_are_recorded_in_labels_locators_and_descriptions(v2):
    labels = {symptom.id: symptom.label for symptom in v2.symptoms}
    pests = {pest.id: pest for pest in v2.pests}
    assert labels["G3"] == "Muncul bercak hitam konsentrik"
    for rule in v2.rules:
        if rule.symptom_id == "G3":
            assert "konsektrik" in rule.source_locator and "konsentrik" in rule.source_locator
    assert labels["G16"] == "Sisi bawah tampak bercak ungu kehijauan"
    assert pests["P8"].name == "Tomato Mozaik Virus (TMV)"
    assert "ToMV" in pests["P8"].description and "tobacco mosaic virus" in pests["P8"].description
    assert "G5" in pests["P2"].description and "bertentangan" in pests["P2"].description
    assert "G2" in pests["P1"].description and "G3" in pests["P1"].description
    assert "hanya bersandar pada Tabel IV L04" in pests["P1"].description
    assert "G11" in pests["P4"].description
    assert "hanya bersandar pada Tabel IV L04" in pests["P4"].description
    assert "hijau zaitun" in pests["P6"].description
    assert "rumah kaca" in pests["P6"].description and "lahan terbuka" in pests["P6"].description


def test_category_is_required_exactly_for_the_pests_and_diseases_domain(v1, v2):
    payload = v2.model_dump(mode="json")
    payload["pests"][0]["category"] = None
    with pytest.raises(ValidationError):
        KnowledgeBase.model_validate(payload)
    payload = v1.model_dump(mode="json")
    payload["pests"][0]["category"] = "hama"
    with pytest.raises(ValidationError):
        KnowledgeBase.model_validate(payload)
    payload = v2.model_dump(mode="json")
    payload["pests"][0]["category"] = "predator"
    with pytest.raises(ValidationError):
        KnowledgeBase.model_validate(payload)


def post(app, observations):
    body = {"observations": [{"symptom_id": s, "cf_user": 1.0} for s in observations]}
    response = call(app, "POST", "/consultations", json=body)
    assert response.status_code == 200
    return response.json()


def test_v2_http_flow_for_disease_and_shared_symptoms():
    app = verified_app()
    assert len(call(app, "GET", "/symptoms").json()["symptoms"]) == 24
    detail = call(app, "GET", "/pests/P4").json()["pest"]
    assert detail["category"] == "penyakit" and detail["handling"] is None
    assert {source["id"] for source in detail["sources"]} == {"SRC-01", "SRC-10"}
    assert call(app, "GET", "/pests/P12").json()["pest"]["category"] == "hama"
    for missing in ("P3", "P5", "P7", "P11"):
        assert call(app, "GET", f"/pests/{missing}").status_code == 404

    wilt = post(app, ["G8", "G9", "G10", "G11"])
    assert [(c["pest_id"], c["rank"]) for c in wilt["candidates"]] == [("P4", 1)]
    assert wilt["candidates"][0]["cf"] == pytest.approx(0.9424)
    # Trace order is lexicographic by symptom_id (existing contract); the final CF is order-independent.
    assert [step["symptom_id"] for step in wilt["trace"]] == ["G10", "G11", "G8", "G9"]
    assert [step["after"] for step in wilt["trace"]] == pytest.approx([0.4, 0.52, 0.904, 0.9424])
    assert [step["before"] for step in wilt["trace"]] == pytest.approx([0.0, 0.4, 0.52, 0.904])

    concentric = post(app, ["G3"])
    assert [(c["pest_id"], c["cf"]) for c in concentric["candidates"]] == [
        ("P2", pytest.approx(0.6)),
        ("P1", pytest.approx(0.4)),
    ]
    dwarf = post(app, ["G23"])
    assert [(c["pest_id"], c["cf"]) for c in dwarf["candidates"]] == [
        ("P9", pytest.approx(0.8)),
        ("P8", pytest.approx(0.2)),
    ]
    both = post(app, ["G30", "G31", "G32"])
    assert [c["pest_id"] for c in both["candidates"]] == ["P12", "P13"]
    assert both["candidates"][0]["cf"] == pytest.approx(0.952)
    assert post(app, [])["status"] == "no_support"
