import json
from dataclasses import dataclass, field
from typing import Any

@dataclass
class Finding:
    rule_id: str
    severity: str
    verdict: str
    rationale: str
    quote: str = ""
    start: int | None = None
    end: int | None = None
    quote_verified: bool = False
    validation_error: str | None = None

@dataclass
class SectionResult:
    section_id: str
    compliant: bool
    findings: list[Finding] = field(default_factory=list)
    raw_response: dict[str, Any] | None = None

def validate_and_locate(
    section_text: str,
    model_json: dict[str, Any],
    section_id: str,
) -> SectionResult:
    """Validate LLM JSON and calculate exact substring offsets."""

    findings_data = model_json.get("findings", [])
    if not isinstance(findings_data, list):
        raise ValueError("`findings` must be a list.")

    findings = []

    for item in findings_data:
        required = {"rule_id", "severity", "verdict", "rationale", "quote"}
        missing = required - item.keys()
        if missing:
            raise ValueError(f"Missing fields: {sorted(missing)}")

        quote = item["quote"]
        finding = Finding(
            rule_id=item["rule_id"],
            severity=item["severity"],
            verdict=item["verdict"],
            rationale=item["rationale"],
            quote=quote,
        )

        if quote:
            # Exact, case-sensitive substring validation.
            start = section_text.find(quote)

            if start == -1:
                finding.validation_error = "Quote is not a verbatim match."
            else:
                finding.quote_verified = True
                finding.start = start
                finding.end = start + len(quote)

        findings.append(finding)

    return SectionResult(
        section_id=section_id,
        compliant=bool(model_json.get("compliant", False)),
        findings=findings,
        raw_response=model_json,
    )