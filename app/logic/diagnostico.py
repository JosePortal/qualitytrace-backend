"""
FSQ4.2 self-assessment logic.

Python mirror of the frontend's categories/questions (autodiagnostico-flow.html).
The backend ALWAYS recomputes the score from the raw answers — it never trusts
a score that arrives already calculated from the browser.
"""

CATEGORIES = [
    {
        "id": "traceability",
        "label": "Traceability",
        "element": "F13",
        "severity": "Major",
        "n_questions": 2,
        "gaps": {
            "red": {
                "text": "Without a harvest record by lot/destination, a product recall would be very hard to contain.",
                "action": "Start a harvest record with crop, site, date, lot code, and destination from your next harvest.",
                "form": "Form – F13 Harvest, packing and dispatch record",
            },
            "amber": {
                "text": "Traceability is partial — planting, harvest, and dispatch aren't yet linked in one verifiable record.",
                "action": "Run a traceability test on a real batch, from harvest to dispatch, to see where the chain breaks.",
                "form": "Form – F13 Traceability test",
            },
        },
    },
    {
        "id": "chemicals",
        "label": "Chemical Control",
        "element": "F4",
        "severity": "Major",
        "n_questions": 2,
        "gaps": {
            "red": {
                "text": "There's no systematic record of applications — a direct risk in any audit.",
                "action": "Starting with your next application, record: product, dose, date, equipment, wind, and withholding period (WHP).",
                "form": "Form – F4 Pre-harvest chemical application record",
            },
            "amber": {
                "text": "Applications are recorded, but without cross-checking the withholding period (WHP).",
                "action": "Add a WHP check against the label before clearing each harvest.",
                "form": "Form – F4 Chemical inventory",
            },
        },
    },
    {
        "id": "training",
        "label": "Training & Hygiene",
        "element": "M3 · F10",
        "severity": "Minor",
        "n_questions": 2,
        "gaps": {
            "red": {
                "text": "There's no formal evidence of food safety instructions or induction for workers.",
                "action": "Write hygiene instructions and hand them to every worker before their first day.",
                "form": "Form – F10 Food safety instructions",
            },
            "amber": {
                "text": "Training happens, but there's no signed record backing it up.",
                "action": "Add a signature and date to each training already given, and keep the record.",
                "form": "Form – M3 Training record – internal FSQ",
            },
        },
    },
    {
        "id": "cold_chain",
        "label": "Cold Chain",
        "element": "F8",
        "severity": "Major",
        "n_questions": 2,
        "gaps": {
            "red": {
                "text": "No documented temperature verification in refrigeration/transport.",
                "action": "Log the temperature of each refrigeration system at least once per shift.",
                "form": "Form – F8 Calibration record",
            },
            "amber": {
                "text": "It's checked, but there's no documented maintenance and calibration plan.",
                "action": "Document the calibration frequency and the person responsible for each cold unit.",
                "form": "Form – F8 Preventive maintenance plan",
            },
        },
    },
    {
        "id": "suppliers",
        "label": "Suppliers & Inputs",
        "element": "F11",
        "severity": "Minor",
        "n_questions": 2,
        "gaps": {
            "red": {
                "text": "Suppliers that could affect food safety aren't identified or reviewed.",
                "action": "List your critical input suppliers and request compliance evidence from each.",
                "form": "Form – F11 Supplier table",
            },
            "amber": {
                "text": "They're reviewed informally, with no compliance evidence on file.",
                "action": "File each supplier's declaration or certificate in one accessible folder.",
                "form": "Form – F11 Supplier table",
            },
        },
    },
]

TOTAL_FSQ42_ELEMENTS = 19  # 5 Management elements (M1-M5) + 14 Food Safety & Quality elements (F1-F14)
ELEMENTS_COVERED = 6  # F13, F4, M3, F10, F8, F11
COVERAGE_PCT = round(ELEMENTS_COVERED / TOTAL_FSQ42_ELEMENTS * 100)  # ~32%

_SCORE_VAL = {"yes": 2, "partial": 1, "no": 0}


def _status_from_pct(pct: float) -> str:
    if pct >= 0.75:
        return "green"
    if pct >= 0.4:
        return "amber"
    return "red"


def compute_assessment(answers: dict[str, str]) -> dict:
    """
    answers: dict with keys like "traceability_0", "traceability_1", etc.
             and values "yes" | "partial" | "no"
    Returns the full result: overall score, and per-category breakdown.
    """
    total_points = 0
    max_points = 0
    breakdown = []
    tally = {"Major": 0, "Minor": 0, "ok": 0}

    for cat in CATEGORIES:
        pts = 0
        max_cat = cat["n_questions"] * 2
        for qi in range(cat["n_questions"]):
            key = f"{cat['id']}_{qi}"
            val = answers.get(key, "no")
            pts += _SCORE_VAL.get(val, 0)
        total_points += pts
        max_points += max_cat

        pct = pts / max_cat
        status = _status_from_pct(pct)

        entry = {
            "id": cat["id"],
            "label": cat["label"],
            "element": cat["element"],
            "severity": cat["severity"],
            "status": status,
        }

        if status == "green":
            tally["ok"] += 1
        else:
            gap = cat["gaps"][status]
            entry.update(gap)
            tally[cat["severity"]] += 1

        breakdown.append(entry)

    overall_pct = round(total_points / max_points * 100) if max_points else 0

    return {
        "overall_pct": overall_pct,
        "breakdown": breakdown,
        "tally": tally,
        "elements_covered": ELEMENTS_COVERED,
        "total_elements": TOTAL_FSQ42_ELEMENTS,
        "coverage_pct": COVERAGE_PCT,
    }
