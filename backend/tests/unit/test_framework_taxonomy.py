"""
Golden taxonomy tests for the canonical framework definitions.

These tests lock the REAL 2017 Trust Services Criteria structure into CI: the
exact control-ID sets, category membership, framework metadata, and the absence
of fabricated IDs. The old taxonomy contained invented controls (A1.4+, A2.x,
A3.x, C1.3+, C2.x, C3.x, PI2.x, PI3.x and an entire "Confidentiality &
Availability (CA)" category) and was missing real criteria (CC1.4, CC1.5,
CC3.4, CC5.3, CC6.4-CC6.8, CC7.2-CC7.5, CC9.2).

Fix on failure: the canonical definition is shared/frameworks/soc2_controls.yaml.
If a legitimate criterion is missing, add it there — do not loosen these
assertions.
"""
import json
import os
import re

import pytest
import yaml

_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
_SHARED_DIR = os.path.join(_REPO_ROOT, "shared", "frameworks")


def _load_soc2():
    with open(os.path.join(_SHARED_DIR, "soc2_controls.yaml"), "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _load_yaml(name):
    with open(os.path.join(_SHARED_DIR, name), "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _load_nist():
    """Load the SHIPPED NIST CSF 2.0 table from shared/frameworks.

    Asserts the file exists before parsing, so a deleted or moved table fails
    loudly instead of skipping or silently passing on an empty set.
    """
    path = os.path.join(_SHARED_DIR, "nist_csf2_controls.yaml")
    assert os.path.isfile(path), f"shipped NIST CSF 2.0 table missing: {path}"
    data = _load_yaml("nist_csf2_controls.yaml")
    assert data and data.get("controls"), "NIST CSF 2.0 table has no controls"
    return data


def _soc2_ids_by_category(data):
    ids = {}
    for control in data["controls"]:
        ids.setdefault(control["category"], []).append(control["id"])
    return ids


# The real 2017 TSC (with 2022 revised points of focus). Security (CC) is the
# mandatory core; A/C/PI are category-specific supplemental criteria.
EXPECTED_CC = [f"CC1.{i}" for i in range(1, 6)] + \
              [f"CC2.{i}" for i in range(1, 4)] + \
              [f"CC3.{i}" for i in range(1, 5)] + \
              ["CC4.1", "CC4.2"] + \
              [f"CC5.{i}" for i in range(1, 4)] + \
              [f"CC6.{i}" for i in range(1, 9)] + \
              [f"CC7.{i}" for i in range(1, 6)] + \
              ["CC8.1", "CC9.1", "CC9.2"]
EXPECTED_A = ["A1.1", "A1.2", "A1.3"]
EXPECTED_C = ["C1.1", "C1.2"]
EXPECTED_PI = [f"PI1.{i}" for i in range(1, 6)]


class TestSoc2GoldenTaxonomy:
    def test_framework_metadata(self):
        data = _load_soc2()
        meta = data["framework"]
        assert meta["id"] == "soc2_v2017"
        assert meta["version"] == "2017"

    def test_exact_cc_criteria(self):
        data = _load_soc2()
        assert sorted(_soc2_ids_by_category(data)["CC"]) == sorted(EXPECTED_CC)

    def test_exact_availability_criteria(self):
        data = _load_soc2()
        assert sorted(_soc2_ids_by_category(data)["A"]) == sorted(EXPECTED_A)

    def test_exact_confidentiality_criteria(self):
        data = _load_soc2()
        assert sorted(_soc2_ids_by_category(data)["C"]) == sorted(EXPECTED_C)

    def test_exact_processing_integrity_criteria(self):
        data = _load_soc2()
        assert sorted(_soc2_ids_by_category(data)["PI"]) == sorted(EXPECTED_PI)

    def test_no_fabricated_categories(self):
        data = _load_soc2()
        categories = set(_soc2_ids_by_category(data).keys())
        # "CA" (Confidentiality & Availability) does not exist in the TSC.
        assert categories == {"CC", "A", "C", "PI"}

    def test_no_fabricated_control_ids(self):
        data = _load_soc2()
        ids = {c["id"] for c in data["controls"]}
        for fabricated in ["A1.4", "A1.5", "A2.1", "A2.2", "A3.1", "A3.2",
                           "C1.3", "C2.1", "C3.2", "PI2.1", "PI3.2", "CA1.1"]:
            assert fabricated not in ids, f"fabricated ID {fabricated} must not reappear"

    def test_no_duplicate_ids(self):
        data = _load_soc2()
        ids = [c["id"] for c in data["controls"]]
        assert len(ids) == len(set(ids))

    def test_total_count(self):
        data = _load_soc2()
        assert len(data["controls"]) == 43  # 33 CC + 3 A + 2 C + 5 PI

    def test_required_evidence_uses_canonical_vocabulary(self):
        """Every required_evidence entry must exist in the canonical vocabulary
        (directly or as a legacy alias) — otherwise the scoring engine can
        never satisfy the criterion."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        canonical = {t["type"] for t in vocab["canonical_types"]}
        aliases = {a for t in vocab["canonical_types"] for a in t.get("legacy_aliases", [])}
        data = _load_soc2()
        for control in data["controls"]:
            for evidence_type in control.get("required_evidence", []):
                assert evidence_type in canonical | aliases, (
                    f"{control['id']} requires '{evidence_type}', which is not in "
                    f"the canonical evidence vocabulary"
                )

    def test_assessment_mode_vocabulary(self):
        """assessment_mode must be one of the three ratified modes."""
        data = _load_soc2()
        for control in data["controls"]:
            mode = control.get("assessment_mode", "manual_upload")
            assert mode in {"automatable", "hybrid", "manual_upload"}, (
                f"{control['id']} has invalid assessment_mode: {mode}"
            )

    def test_automatable_controls_require_only_collector_produced_types(self):
        """A control marked automatable must be fully satisfiable by
        collector-produced evidence — that is what 'automatable' promises."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        collector_types = {
            t["type"] for t in vocab["canonical_types"]
            if any(p.endswith("_collector") for p in t.get("producers", []))
        }
        data = _load_soc2()
        for control in data["controls"]:
            if control.get("assessment_mode") == "automatable":
                assert set(control["required_evidence"]) <= collector_types, (
                    f"{control['id']} is automatable but requires manual-only types: "
                    f"{set(control['required_evidence']) - collector_types}"
                )

    def test_manual_upload_controls_cannot_be_satisfied_by_collector_evidence(self):
        """THE honesty invariant: a manual_upload control must require at least
        one type that no endpoint collector can produce. Endpoint telemetry
        alone must never mark an organizational criterion compliant."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        collector_types = {
            t["type"] for t in vocab["canonical_types"]
            if any(p.endswith("_collector") for p in t.get("producers", []))
        }
        data = _load_soc2()
        for control in data["controls"]:
            if control.get("assessment_mode") == "manual_upload":
                required = set(control.get("required_evidence", []))
                assert required, f"{control['id']} manual_upload must have requirements"
                assert not required <= collector_types, (
                    f"{control['id']} is manual_upload but every required type "
                    f"({sorted(required)}) is collector-produced — endpoint "
                    f"evidence alone would mark it compliant"
                )

    def test_hybrid_controls_require_both_collector_and_manual_types(self):
        """A hybrid control must be partly satisfiable by endpoint telemetry
        and provably not fully satisfiable by it. If every required type is
        collector-produced the label is really automatable and a scan would
        mark it compliant; if none is, the label is really manual_upload."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        collector_types = {
            t["type"] for t in vocab["canonical_types"]
            if any(p.endswith("_collector") for p in t.get("producers", []))
        }
        data = _load_soc2()
        for control in data["controls"]:
            if control.get("assessment_mode") != "hybrid":
                continue
            required = set(control.get("required_evidence", []))
            assert required, f"{control['id']} hybrid must have requirements"
            assert required & collector_types, (
                f"{control['id']} is hybrid but no required type is "
                f"collector-produced ({sorted(required)}) — nothing a scan "
                f"produces would move it, so it is manual_upload"
            )
            assert required - collector_types, (
                f"{control['id']} is hybrid but every required type is "
                f"collector-produced ({sorted(required)}) — endpoint evidence "
                f"alone would mark it compliant"
            )


class TestIsoGoldenTaxonomy:
    """ISO 27001 taxonomy invariants — tightened in the 2022 migration phase."""

    def test_iso_framework_id_is_current(self):
        with open(os.path.join(_SHARED_DIR, "iso27001_controls.yaml"), "r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        meta = data["framework"]
        # ISO/IEC 27001:2013 is withdrawn (transition ended 2025-10-31); the
        # canonical definition must target 2022. The 2013 definition survives
        # only as the archived historical file for rendering old evaluations.
        assert meta["id"] == "iso27001_v2022"
        assert meta["version"] == "2022"

    def test_iso_annex_a_structure(self):
        with open(os.path.join(_SHARED_DIR, "iso27001_controls.yaml"), "r", encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        ids = [c["id"] for c in data["controls"]]
        assert len(ids) == 93
        categories = {c["category"] for c in data["controls"]}
        assert categories == {"A.5", "A.6", "A.7", "A.8"}
        # No duplicate IDs.
        assert len(ids) == len(set(ids))


class TestGeneratedCatalogConsistency:
    """The generated frontend catalog must match the canonical YAML exactly."""

    def test_catalog_matches_canonical_soc2(self):
        data = _load_soc2()
        yaml_ids = sorted(c["id"] for c in data["controls"])
        catalog_path = os.path.join(
            _REPO_ROOT, "frontend", "src", "components", "evidenceCatalog.generated.ts"
        )
        with open(catalog_path, "r", encoding="utf-8") as fh:
            text = fh.read()
        # The catalog is generated per framework (SOC 2, ISO, HIPAA, GDPR).
        # Slice out the SOC 2 block (from its const declaration up to the next
        # framework's) so ids from the other frameworks don't pollute the set.
        match = re.search(
            r'export const SOC2_CONTROLS: FrameworkControlOption\[\] = \[(.*?)\n\];',
            text,
            re.DOTALL,
        )
        assert match, "evidenceCatalog.generated.ts is missing the SOC2_CONTROLS block"
        catalog_ids = sorted(re.findall(r'\{ id: "([^"]+)"', match.group(1)))
        assert catalog_ids == yaml_ids, (
            "evidenceCatalog.generated.ts is stale — regenerate with "
            "`npm run generate:evidence`"
        )

    def test_catalog_matches_every_canonical_framework(self):
        """Drift guard for ALL five per-framework catalog blocks, not just SOC 2."""
        catalog_path = os.path.join(
            _REPO_ROOT, "frontend", "src", "components", "evidenceCatalog.generated.ts"
        )
        with open(catalog_path, "r", encoding="utf-8") as fh:
            text = fh.read()
        expected = {
            "SOC2_CONTROLS": sorted(c["id"] for c in _load_soc2()["controls"]),
            "ISO27001_CONTROLS": sorted(
                c["id"] for c in _load_yaml("iso27001_controls.yaml")["controls"]
            ),
            "HIPAA_CONTROLS": sorted(
                c["id"] for c in _load_yaml("hipaa_controls.yaml")["controls"]
            ),
            "GDPR_CONTROLS": sorted(
                c["id"] for c in _load_yaml("gdpr_controls.yaml")["controls"]
            ),
            "NIST_CONTROLS": sorted(
                c["id"] for c in _load_yaml("nist_csf2_controls.yaml")["controls"]
            ),
        }
        for const_name, yaml_ids in expected.items():
            match = re.search(
                rf'export const {const_name}: FrameworkControlOption\[\] = \[(.*?)\n\];',
                text,
                re.DOTALL,
            )
            assert match, f"evidenceCatalog.generated.ts is missing the {const_name} block"
            catalog_ids = sorted(re.findall(r'\{ id: "([^"]+)"', match.group(1)))
            assert catalog_ids == yaml_ids, (
                f"{const_name} in evidenceCatalog.generated.ts is stale — "
                "regenerate with `npm run generate:evidence`"
            )


class TestNistSchemaAndInvariants:
    """Schema and invariant checks for the NIST CSF 2.0 definition.

    These are derivable from the file plus the canonical vocabulary. They do
    NOT assert the golden subcategory list (exact IDs, category membership,
    counts) — that belongs in a golden class built independently from the
    official CSF 2.0 Core, so the data and the assertions never share a source.
    This suite guards the file's internal consistency: required fields, the
    category/id relationship, the assessment_mode vocabulary, evidence-type
    validity, and the three mode invariants — the same rules enforced for
    SOC 2 in TestSoc2GoldenTaxonomy.

    Fix on failure: the canonical definition is
    shared/frameworks/nist_csf2_controls.yaml.
    """

    _NIST = "nist_csf2_controls.yaml"
    _REQUIRED_FIELDS = (
        "id",
        "title",
        "description",
        "category",
        "control_objective",
        "implementation_guidance",
        "risk_level",
        "assessment_mode",
        "required_evidence",
    )

    def test_every_control_has_all_required_fields(self):
        """Every control must carry all nine schema fields, populated."""
        data = _load_nist()
        for control in data["controls"]:
            cid = control.get("id", "<missing id>")
            for field in self._REQUIRED_FIELDS:
                assert field in control and control[field] not in (None, "", []), (
                    f"{cid} is missing or empty required field '{field}'"
                )

    def test_category_matches_id_prefix(self):
        """category is the CSF category code: the subcategory id without its
        trailing '-NN' (ID.AM-01 -> ID.AM, PR.DS-10 -> PR.DS)."""
        data = _load_nist()
        for control in data["controls"]:
            expected = control["id"].rsplit("-", 1)[0]
            assert control["category"] == expected, (
                f"{control['id']} has category '{control['category']}', "
                f"expected '{expected}'"
            )

    def test_assessment_mode_vocabulary(self):
        """assessment_mode must be one of the three ratified modes."""
        data = _load_nist()
        for control in data["controls"]:
            mode = control["assessment_mode"]
            assert mode in {"automatable", "hybrid", "manual_upload"}, (
                f"{control['id']} has invalid assessment_mode: {mode}"
            )

    def test_required_evidence_uses_canonical_vocabulary(self):
        """Every required_evidence entry must exist in the canonical vocabulary
        (directly or as a legacy alias) — otherwise the scoring engine can
        never satisfy the control."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        canonical = {t["type"] for t in vocab["canonical_types"]}
        aliases = {a for t in vocab["canonical_types"] for a in t.get("legacy_aliases", [])}
        data = _load_nist()
        for control in data["controls"]:
            for evidence_type in control.get("required_evidence", []):
                assert evidence_type in canonical | aliases, (
                    f"{control['id']} requires '{evidence_type}', which is not in "
                    f"the canonical evidence vocabulary"
                )

    def test_automatable_controls_require_only_collector_produced_types(self):
        """A control marked automatable must be fully satisfiable by
        collector-produced evidence — that is what 'automatable' promises."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        collector_types = {
            t["type"] for t in vocab["canonical_types"]
            if any(p.endswith("_collector") for p in t.get("producers", []))
        }
        data = _load_nist()
        for control in data["controls"]:
            if control.get("assessment_mode") == "automatable":
                assert set(control["required_evidence"]) <= collector_types, (
                    f"{control['id']} is automatable but requires manual-only types: "
                    f"{set(control['required_evidence']) - collector_types}"
                )

    def test_manual_upload_controls_cannot_be_satisfied_by_collector_evidence(self):
        """THE honesty invariant: a manual_upload control must require at least
        one type that no endpoint collector can produce. Endpoint telemetry
        alone must never mark an organizational control compliant."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        collector_types = {
            t["type"] for t in vocab["canonical_types"]
            if any(p.endswith("_collector") for p in t.get("producers", []))
        }
        data = _load_nist()
        for control in data["controls"]:
            if control.get("assessment_mode") == "manual_upload":
                required = set(control.get("required_evidence", []))
                assert required, f"{control['id']} manual_upload must have requirements"
                assert not required <= collector_types, (
                    f"{control['id']} is manual_upload but every required type "
                    f"({sorted(required)}) is collector-produced — endpoint "
                    f"evidence alone would mark it compliant"
                )

    def test_hybrid_controls_require_both_collector_and_manual_types(self):
        """A hybrid control must be partly satisfiable by endpoint telemetry
        and provably not fully satisfiable by it. If every required type is
        collector-produced the label is really automatable and a scan would
        mark it compliant; if none is, the label is really manual_upload."""
        with open(os.path.join(_SHARED_DIR, "evidence-vocabulary.json"), "r", encoding="utf-8") as fh:
            vocab = json.load(fh)
        collector_types = {
            t["type"] for t in vocab["canonical_types"]
            if any(p.endswith("_collector") for p in t.get("producers", []))
        }
        data = _load_nist()
        for control in data["controls"]:
            if control.get("assessment_mode") != "hybrid":
                continue
            required = set(control.get("required_evidence", []))
            assert required, f"{control['id']} hybrid must have requirements"
            assert required & collector_types, (
                f"{control['id']} is hybrid but no required type is "
                f"collector-produced ({sorted(required)}) — nothing a scan "
                f"produces would move it, so it is manual_upload"
            )
            assert required - collector_types, (
                f"{control['id']} is hybrid but every required type is "
                f"collector-produced ({sorted(required)}) — endpoint evidence "
                f"alone would mark it compliant"
            )


# Frozen from the official NIST CSF 2.0 Core (NIST CSWP 29). Deliberately
# hardcoded, NOT derived from nist_csf2_controls.yaml: if the test and the data
# read the same file, the test agrees with itself and proves nothing. IDs are
# intentionally non-contiguous (ID.AM skips 06; PR.DS jumps 02 -> 10; DE.CM
# jumps 03 -> 06 -> 09; DE.AE starts at 02; RS.AN skips 01, 02, 04, 05;
# RS.CO starts at 02; RC.CO has only 03 and 04).
EXPECTED_NIST_IDS = {
    "GV.OC": [f"GV.OC-{i:02d}" for i in range(1, 6)],
    "GV.RM": [f"GV.RM-{i:02d}" for i in range(1, 8)],
    "GV.RR": [f"GV.RR-{i:02d}" for i in range(1, 5)],
    "GV.PO": ["GV.PO-01", "GV.PO-02"],
    "GV.OV": [f"GV.OV-{i:02d}" for i in range(1, 4)],
    "GV.SC": [f"GV.SC-{i:02d}" for i in range(1, 11)],
    "ID.AM": ["ID.AM-01", "ID.AM-02", "ID.AM-03", "ID.AM-04", "ID.AM-05",
              "ID.AM-07", "ID.AM-08"],
    "ID.RA": [f"ID.RA-{i:02d}" for i in range(1, 11)],
    "ID.IM": [f"ID.IM-{i:02d}" for i in range(1, 5)],
    "PR.AA": [f"PR.AA-{i:02d}" for i in range(1, 7)],
    "PR.AT": ["PR.AT-01", "PR.AT-02"],
    "PR.DS": ["PR.DS-01", "PR.DS-02", "PR.DS-10", "PR.DS-11"],
    "PR.PS": [f"PR.PS-{i:02d}" for i in range(1, 7)],
    "PR.IR": [f"PR.IR-{i:02d}" for i in range(1, 5)],
    "DE.CM": ["DE.CM-01", "DE.CM-02", "DE.CM-03", "DE.CM-06", "DE.CM-09"],
    "DE.AE": ["DE.AE-02", "DE.AE-03", "DE.AE-04", "DE.AE-06", "DE.AE-07",
              "DE.AE-08"],
    "RS.MA": [f"RS.MA-{i:02d}" for i in range(1, 6)],
    "RS.AN": ["RS.AN-03", "RS.AN-06", "RS.AN-07", "RS.AN-08"],
    "RS.CO": ["RS.CO-02", "RS.CO-03"],
    "RS.MI": ["RS.MI-01", "RS.MI-02"],
    "RC.RP": [f"RC.RP-{i:02d}" for i in range(1, 7)],
    "RC.CO": ["RC.CO-03", "RC.CO-04"],
}


class TestNistGoldenTaxonomy:
    """Golden subcategory list for all six functions: Govern, Identify, Protect, Detect, Respond and Recover.

    Fix on failure: the canonical definition is
    shared/frameworks/nist_csf2_controls.yaml. If a legitimate CSF 2.0
    subcategory is missing, add it there; do not loosen these assertions.
    """

    def test_framework_metadata(self):
        meta = _load_nist()["framework"]
        assert meta["id"] == "nist_csf_2_0"
        assert meta["version"] == "2.0"

    def test_exact_subcategory_ids(self):
        """Nothing missing, nothing extra, nothing fabricated."""
        expected = sorted(i for ids in EXPECTED_NIST_IDS.values() for i in ids)
        actual = sorted(c["id"] for c in _load_nist()["controls"])
        assert actual == expected, (
            f"missing: {sorted(set(expected) - set(actual))}; "
            f"unexpected: {sorted(set(actual) - set(expected))}"
        )

    def test_exact_ids_per_category(self):
        by_cat = {}
        for c in _load_nist()["controls"]:
            by_cat.setdefault(c["category"], []).append(c["id"])
        assert set(by_cat) == set(EXPECTED_NIST_IDS)
        for cat, expected in EXPECTED_NIST_IDS.items():
            assert sorted(by_cat[cat]) == sorted(expected), f"{cat} drifted"

    def test_no_duplicate_ids(self):
        ids = [c["id"] for c in _load_nist()["controls"]]
        assert len(ids) == len(set(ids))

    def test_total_count(self):
        assert len(_load_nist()["controls"]) == 106  # Govern 31 + Identify 21 + Protect 22 + Detect 11 + Respond 13 + Recover 8


# ---------------------------------------------------------------------------
# HIPAA Security Rule (45 CFR Part 164, Subpart C)
#
# Frozen from the eCFR text of Subpart C (sections 164.308, 164.310, 164.312,
# 164.314, 164.316). Deliberately hardcoded, NOT derived from
# hipaa_controls.yaml: a test that reads its expectations from the file it is
# checking agrees with itself and proves nothing.
#
# Each entry is  row id -> (specification_type, description).  Descriptions are
# the regulation's own words, American spelling, with "electronic protected
# health information" written out (no "ePHI" abbreviation). Rows for a
# *standard* carry "required" (a standard is mandatory; only implementation
# specifications carry the (Required)/(Addressable) label). Rows for an
# implementation specification carry the label from the section text.
# 164.316.b.1 joins paragraphs (b)(1)(i) and (ii) into one description; the
# second paragraph's "If" is lowercased only because it now follows "; and".
# ---------------------------------------------------------------------------
EXPECTED_HIPAA = {
    # standard
    "164.308.a.1": (
        "required",
        "Implement policies and procedures to prevent, detect, contain, and correct security "
        "violations.",
    ),
    # Required spec
    "164.308.a.1.ii.A": (
        "required",
        "Conduct an accurate and thorough assessment of the potential risks and "
        "vulnerabilities to the confidentiality, integrity, and availability of electronic "
        "protected health information held by the covered entity or business associate.",
    ),
    # Required spec
    "164.308.a.1.ii.B": (
        "required",
        "Implement security measures sufficient to reduce risks and vulnerabilities to a "
        "reasonable and appropriate level to comply with § 164.306(a).",
    ),
    # Required spec
    "164.308.a.1.ii.C": (
        "required",
        "Apply appropriate sanctions against workforce members who fail to comply with the "
        "security policies and procedures of the covered entity or business associate.",
    ),
    # Required spec
    "164.308.a.1.ii.D": (
        "required",
        "Implement procedures to regularly review records of information system activity, "
        "such as audit logs, access reports, and security incident tracking reports.",
    ),
    # standard
    "164.308.a.2": (
        "required",
        "Identify the security official who is responsible for the development and "
        "implementation of the policies and procedures required by this subpart for the "
        "covered entity or business associate.",
    ),
    # standard
    "164.308.a.3.i": (
        "required",
        "Implement policies and procedures to ensure that all members of its workforce have "
        "appropriate access to electronic protected health information, as provided under "
        "paragraph (a)(4) of this section, and to prevent those workforce members who do not "
        "have access under paragraph (a)(4) of this section from obtaining access to "
        "electronic protected health information.",
    ),
    # Addressable spec
    "164.308.a.3.ii.A": (
        "addressable",
        "Implement procedures for the authorization and/or supervision of workforce members "
        "who work with electronic protected health information or in locations where it might"
        " be accessed.",
    ),
    # Addressable spec
    "164.308.a.3.ii.B": (
        "addressable",
        "Implement procedures to determine that the access of a workforce member to "
        "electronic protected health information is appropriate.",
    ),
    # Addressable spec
    "164.308.a.3.ii.C": (
        "addressable",
        "Implement procedures for terminating access to electronic protected health "
        "information when the employment of, or other arrangement with, a workforce member "
        "ends or as required by determinations made as specified in paragraph (a)(3)(ii)(B) "
        "of this section.",
    ),
    # Required spec
    "164.308.a.4.ii.A": (
        "required",
        "If a health care clearinghouse is part of a larger organization, the clearinghouse "
        "must implement policies and procedures that protect the electronic protected health "
        "information of the clearinghouse from unauthorized access by the larger "
        "organization.",
    ),
    # Addressable spec
    "164.308.a.4.ii.B": (
        "addressable",
        "Implement policies and procedures for granting access to electronic protected health"
        " information, for example, through access to a workstation, transaction, program, "
        "process, or other mechanism.",
    ),
    # Addressable spec
    "164.308.a.4.ii.C": (
        "addressable",
        "Implement policies and procedures that, based upon the covered entity's or the "
        "business associate's access authorization policies, establish, document, review, and"
        " modify a user's right of access to a workstation, transaction, program, or process.",
    ),
    # Addressable spec
    "164.308.a.5.ii.A": (
        "addressable",
        "Periodic security updates.",
    ),
    # Addressable spec
    "164.308.a.5.ii.B": (
        "addressable",
        "Procedures for guarding against, detecting, and reporting malicious software.",
    ),
    # Addressable spec
    "164.308.a.5.ii.C": (
        "addressable",
        "Procedures for monitoring log-in attempts and reporting discrepancies.",
    ),
    # Addressable spec
    "164.308.a.5.ii.D": (
        "addressable",
        "Procedures for creating, changing, and safeguarding passwords.",
    ),
    # Required spec
    "164.308.a.6.ii": (
        "required",
        "Identify and respond to suspected or known security incidents; mitigate, to the "
        "extent practicable, harmful effects of security incidents that are known to the "
        "covered entity or business associate; and document security incidents and their "
        "outcomes.",
    ),
    # Required spec
    "164.308.a.7.ii.A": (
        "required",
        "Establish and implement procedures to create and maintain retrievable exact copies "
        "of electronic protected health information.",
    ),
    # Required spec
    "164.308.a.7.ii.B": (
        "required",
        "Establish (and implement as needed) procedures to restore any loss of data.",
    ),
    # Required spec
    "164.308.a.7.ii.C": (
        "required",
        "Establish (and implement as needed) procedures to enable continuation of critical "
        "business processes for protection of the security of electronic protected health "
        "information while operating in emergency mode.",
    ),
    # Addressable spec
    "164.308.a.7.ii.D": (
        "addressable",
        "Implement procedures for periodic testing and revision of contingency plans.",
    ),
    # Addressable spec
    "164.308.a.7.ii.E": (
        "addressable",
        "Assess the relative criticality of specific applications and data in support of "
        "other contingency plan components.",
    ),
    # standard
    "164.308.a.8": (
        "required",
        "Perform a periodic technical and nontechnical evaluation, based initially upon the "
        "standards implemented under this rule and, subsequently, in response to "
        "environmental or operational changes affecting the security of electronic protected "
        "health information, that establishes the extent to which a covered entity's or "
        "business associate's security policies and procedures meet the requirements of this "
        "subpart.",
    ),
    # standard
    "164.308.b.1": (
        "required",
        "A covered entity may permit a business associate to create, receive, maintain, or "
        "transmit electronic protected health information on the covered entity's behalf only"
        " if the covered entity obtains satisfactory assurances, in accordance with § "
        "164.314(a), that the business associate will appropriately safeguard the "
        "information. A covered entity is not required to obtain such satisfactory assurances"
        " from a business associate that is a subcontractor.",
    ),
    # Addressable spec
    "164.310.a.2.i": (
        "addressable",
        "Establish (and implement as needed) procedures that allow facility access in support"
        " of restoration of lost data under the disaster recovery plan and emergency mode "
        "operations plan in the event of an emergency.",
    ),
    # Addressable spec
    "164.310.a.2.ii": (
        "addressable",
        "Implement policies and procedures to safeguard the facility and the equipment "
        "therein from unauthorized physical access, tampering, and theft.",
    ),
    # Addressable spec
    "164.310.a.2.iii": (
        "addressable",
        "Implement procedures to control and validate a person's access to facilities based "
        "on their role or function, including visitor control, and control of access to "
        "software programs for testing and revision.",
    ),
    # Addressable spec
    "164.310.a.2.iv": (
        "addressable",
        "Implement policies and procedures to document repairs and modifications to the "
        "physical components of a facility which are related to security (for example, "
        "hardware, walls, doors, and locks).",
    ),
    # standard
    "164.310.b": (
        "required",
        "Implement policies and procedures that specify the proper functions to be performed,"
        " the manner in which those functions are to be performed, and the physical "
        "attributes of the surroundings of a specific workstation or class of workstation "
        "that can access electronic protected health information.",
    ),
    # standard
    "164.310.c": (
        "required",
        "Implement physical safeguards for all workstations that access electronic protected "
        "health information, to restrict access to authorized users.",
    ),
    # Required spec
    "164.310.d.2.i": (
        "required",
        "Implement policies and procedures to address the final disposition of electronic "
        "protected health information, and/or the hardware or electronic media on which it is"
        " stored.",
    ),
    # Required spec
    "164.310.d.2.ii": (
        "required",
        "Implement procedures for removal of electronic protected health information from "
        "electronic media before the media are made available for re-use.",
    ),
    # Addressable spec
    "164.310.d.2.iii": (
        "addressable",
        "Maintain a record of the movements of hardware and electronic media and any person "
        "responsible therefore.",
    ),
    # Addressable spec
    "164.310.d.2.iv": (
        "addressable",
        "Create a retrievable, exact copy of electronic protected health information, when "
        "needed, before movement of equipment.",
    ),
    # Required spec
    "164.312.a.2.i": (
        "required",
        "Assign a unique name and/or number for identifying and tracking user identity.",
    ),
    # Required spec
    "164.312.a.2.ii": (
        "required",
        "Establish (and implement as needed) procedures for obtaining necessary electronic "
        "protected health information during an emergency.",
    ),
    # Addressable spec
    "164.312.a.2.iii": (
        "addressable",
        "Implement electronic procedures that terminate an electronic session after a "
        "predetermined time of inactivity.",
    ),
    # Addressable spec
    "164.312.a.2.iv": (
        "addressable",
        "Implement a mechanism to encrypt and decrypt electronic protected health "
        "information.",
    ),
    # standard
    "164.312.b": (
        "required",
        "Implement hardware, software, and/or procedural mechanisms that record and examine "
        "activity in information systems that contain or use electronic protected health "
        "information.",
    ),
    # Addressable spec
    "164.312.c.2": (
        "addressable",
        "Implement electronic mechanisms to corroborate that electronic protected health "
        "information has not been altered or destroyed in an unauthorized manner.",
    ),
    # standard
    "164.312.d": (
        "required",
        "Implement procedures to verify that a person or entity seeking access to electronic "
        "protected health information is the one claimed.",
    ),
    # Addressable spec
    "164.312.e.2.i": (
        "addressable",
        "Implement security measures to ensure that electronically transmitted electronic "
        "protected health information is not improperly modified without detection until "
        "disposed of.",
    ),
    # Addressable spec
    "164.312.e.2.ii": (
        "addressable",
        "Implement a mechanism to encrypt electronic protected health information whenever "
        "deemed appropriate.",
    ),
    # standard
    "164.314.a.1": (
        "required",
        "The contract or other arrangement required by § 164.308(b)(3) must meet the "
        "requirements of paragraph (a)(2)(i), (a)(2)(ii), or (a)(2)(iii) of this section, as "
        "applicable.",
    ),
    # standard
    "164.314.b.1": (
        "required",
        "Except when the only electronic protected health information disclosed to a plan "
        "sponsor is disclosed pursuant to § 164.504(f)(1)(ii) or (iii), or as authorized "
        "under § 164.508, a group health plan must ensure that its plan documents provide "
        "that the plan sponsor will reasonably and appropriately safeguard electronic "
        "protected health information created, received, maintained, or transmitted to or by "
        "the plan sponsor on behalf of the group health plan.",
    ),
    # standard
    "164.316.a": (
        "required",
        "Implement reasonable and appropriate policies and procedures to comply with the "
        "standards, implementation specifications, or other requirements of this subpart, "
        "taking into account those factors specified in § 164.306(b)(2)(i), (ii), (iii), and "
        "(iv). This standard is not to be construed to permit or excuse an action that "
        "violates any other standard, implementation specification, or other requirements of "
        "this subpart. A covered entity or business associate may change its policies and "
        "procedures at any time, provided that the changes are documented and are implemented"
        " in accordance with this subpart.",
    ),
    # standard
    "164.316.b.1": (
        "required",
        "Maintain the policies and procedures implemented to comply with this subpart in "
        "written (which may be electronic) form; and if an action, activity or assessment is "
        "required by this subpart to be documented, maintain a written (which may be "
        "electronic) record of the action, activity, or assessment.",
    ),
    # Required spec
    "164.316.b.2.i": (
        "required",
        "Retain the documentation required by paragraph (b)(1) of this section for 6 years "
        "from the date of its creation or the date when it last was in effect, whichever is "
        "later.",
    ),
    # Required spec
    "164.316.b.2.ii": (
        "required",
        "Make documentation available to those persons responsible for implementing the "
        "procedures to which the documentation pertains.",
    ),
    # Required spec
    "164.316.b.2.iii": (
        "required",
        "Review documentation periodically, and update as needed, in response to "
        "environmental or operational changes affecting the security of the electronic "
        "protected health information.",
    ),
}


class TestHipaaGoldenTaxonomy:
    """Golden HIPAA Security Rule table: 51 rows, exact IDs, exact regulation text.

    Fix on failure: the canonical definition is
    shared/frameworks/hipaa_controls.yaml. If a row drifted from the
    regulation, correct the row; do not loosen these assertions.
    """

    def _rows(self):
        return {c["id"]: c for c in _load_yaml("hipaa_controls.yaml")["controls"]}

    def test_exact_ids(self):
        """Nothing missing, nothing extra, nothing fabricated."""
        actual = set(self._rows())
        expected = set(EXPECTED_HIPAA)
        assert actual == expected, (
            f"missing: {sorted(expected - actual)}; unexpected: {sorted(actual - expected)}"
        )

    def test_no_duplicate_ids(self):
        ids = [c["id"] for c in _load_yaml("hipaa_controls.yaml")["controls"]]
        assert len(ids) == len(set(ids))

    def test_total_count(self):
        assert len(_load_yaml("hipaa_controls.yaml")["controls"]) == 51

    def test_descriptions_are_the_regulation_text(self):
        rows = self._rows()
        drifted = [
            rid for rid, (_, text) in EXPECTED_HIPAA.items()
            if rid in rows and rows[rid]["description"] != text
        ]
        assert not drifted, f"description differs from 45 CFR 164 Subpart C: {drifted}"

    def test_specification_types(self):
        rows = self._rows()
        wrong = {
            rid: (rows[rid]["specification_type"], spec)
            for rid, (spec, _) in EXPECTED_HIPAA.items()
            if rid in rows and rows[rid]["specification_type"] != spec
        }
        assert not wrong, f"specification_type (actual, expected): {wrong}"

    def test_required_and_addressable_counts(self):
        """Independent cross-check of the golden table itself: 29 required, 22 addressable."""
        types = [c["specification_type"] for c in _load_yaml("hipaa_controls.yaml")["controls"]]
        assert types.count("required") == 29
        assert types.count("addressable") == 22
        assert len(types) == 51

    def test_descriptions_carry_no_abbreviation_or_curly_quotes(self):
        for rid, c in self._rows().items():
            desc = c["description"]
            assert "ePHI" not in desc, f"{rid} abbreviates ePHI in the description"
            assert not any(ch in desc for ch in "\u2018\u2019\u201c\u201d"), f"{rid} has curly quotes"
