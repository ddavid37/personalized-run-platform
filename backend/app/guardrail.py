"""Prompt filtering with Amazon Bedrock Guardrails (ApplyGuardrail API).

Every free-text message from the runner is checked BEFORE it reaches Claude,
and the coach's reply is checked AFTER. The guardrail itself (prompt-attack
filter, a denied "medical diagnosis" topic, PII masking) is defined in
template.yaml, so the policy lives in code next to the app.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field


@dataclass
class GuardrailResult:
    checked: bool  # False when no guardrail is configured (local dev)
    intervened: bool = False
    text: str = ""  # text after masking, or the guardrail's blocked message
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _reasons(assessments: list[dict]) -> list[str]:
    out = []
    for a in assessments:
        for t in a.get("topicPolicy", {}).get("topics", []):
            out.append(f"Denied topic: {t.get('name')}")
        for f in a.get("contentPolicy", {}).get("filters", []):
            if f.get("action") in ("BLOCKED", None) or f.get("detected"):
                out.append(f"Content filter: {f.get('type')} ({f.get('confidence', '').lower()})")
        for p in a.get("sensitiveInformationPolicy", {}).get("piiEntities", []):
            out.append(f"PII {p.get('action', '').lower()}: {p.get('type')}")
        for w in a.get("wordPolicy", {}).get("customWords", []):
            out.append(f"Blocked word: {w.get('match')}")
    return out


class Guardrail:
    def __init__(self, guardrail_id: str, version: str, region: str, client=None):
        self.guardrail_id = guardrail_id
        self.version = version
        self._client = client
        self._region = region

    @property
    def enabled(self) -> bool:
        return bool(self.guardrail_id)

    @property
    def client(self):
        if self._client is None:
            import boto3

            self._client = boto3.client("bedrock-runtime", region_name=self._region)
        return self._client

    def check(self, text: str, source: str = "INPUT") -> GuardrailResult:
        if not self.enabled or not text.strip():
            return GuardrailResult(checked=False, text=text)
        resp = self.client.apply_guardrail(
            guardrailIdentifier=self.guardrail_id,
            guardrailVersion=self.version,
            source=source,
            content=[{"text": {"text": text}}],
        )
        intervened = resp.get("action") == "GUARDRAIL_INTERVENED"
        outputs = resp.get("outputs") or []
        new_text = outputs[0]["text"] if (intervened and outputs) else text
        return GuardrailResult(
            checked=True,
            intervened=intervened,
            text=new_text,
            reasons=_reasons(resp.get("assessments", [])),
        )
