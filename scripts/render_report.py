"""Render a validated, local feasibility report. Never fetches or verifies a URL."""
import argparse
from datetime import date
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

VERDICTS = {"Proceed", "Proceed with changes", "Validate first", "Pause", "Kill"}
CLAIM_STATES = {"verified", "user-provided", "inferred", "assumption", "unknown", "conflicted"}
METRIC_STATES = {"measured", "estimated", "unknown", "not applicable"}


def field(obj, key):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key} must be a non-empty string")
    return value


def rows(obj, key, required=False):
    value = obj.get(key)
    if not isinstance(value, list) or not all(isinstance(x, dict) for x in value) or (required and not value):
        raise ValueError(f"{key} must be {'a non-empty' if required else 'an'} array of objects")
    return value


def verify_refs(row, key, known, required=False):
    refs = row.get(key, [])
    if not isinstance(refs, list) or not all(isinstance(ref, str) for ref in refs):
        raise ValueError(f"{key} must be an array of evidence IDs")
    if required and not refs:
        raise ValueError(f"{row.get('claim', row.get('name'))} needs a source")
    for ref in refs:
        if ref not in known:
            raise ValueError(f"Unknown evidence ID: {ref}")


def validate(data):
    if not isinstance(data, dict):
        raise ValueError("Report must be a JSON object")
    for key in ("title", "as_of", "proposal", "objective", "commitment", "verdict", "rationale",
                "confidence", "next_action", "revisit_trigger", "sensitivity"):
        field(data, key)
    if date.fromisoformat(data["as_of"]).isoformat() != data["as_of"]:
        raise ValueError("as_of must be YYYY-MM-DD")
    if data["verdict"] not in VERDICTS:
        raise ValueError("Unsupported verdict")
    assessment = data.get("assessment")
    if not isinstance(assessment, dict):
        raise ValueError("assessment must be an object")
    for key in ("soundness", "value", "timing"):
        field(assessment, key)

    seen = set()
    for item in rows(data, "sources"):
        for key in ("id", "title", "locator", "checked_on", "supports", "limits"):
            field(item, key)
        ident = item["id"]
        if not re.fullmatch(r"E[1-9][0-9]*", ident) or ident in seen:
            raise ValueError(f"Invalid or duplicate evidence ID: {ident}")
        seen.add(ident)
        if date.fromisoformat(item["checked_on"]).isoformat() != item["checked_on"] or item["checked_on"] > data["as_of"]:
            raise ValueError(f"{ident} has an invalid checked_on date")
        if "url" in item and item["url"] is not None:
            url = field(item, "url")
            parts = urlsplit(url)
            if (parts.scheme not in {"https", "http"} or not parts.hostname or parts.username is not None
                    or any(ch.isspace() or ord(ch) < 32 for ch in url)):
                raise ValueError(f"Unsupported URL in {ident}")

    claims = rows(data, "claims", required=True)
    for row in claims:
        for key in ("claim", "status", "impact", "basis"):
            field(row, key)
        if row["status"] not in CLAIM_STATES or type(row.get("blocking")) is not bool:
            raise ValueError("Claim needs a valid status and a boolean blocking field")
        verify_refs(row, "sources", seen, row["status"] in {"verified", "user-provided", "conflicted"})
        verify_refs(row, "counter_sources", seen, row["status"] == "conflicted")
    if data["verdict"] in {"Proceed", "Proceed with changes"} and any(row["blocking"] for row in claims):
        raise ValueError("A blocking claim cannot be carried into a Proceed verdict")

    for row in rows(data, "metrics", required=True):
        for key in ("name", "status", "value", "unit", "scope", "threshold", "method"):
            field(row, key)
        if row["status"] not in METRIC_STATES:
            raise ValueError("Unsupported metric status")
        if row["status"] == "unknown" and row["value"] != "Unknown":
            raise ValueError("Unknown metric must use the value Unknown")
        if row["status"] == "not applicable" and row["value"] != "Not applicable":
            raise ValueError("Use Not applicable for a non-applicable metric")
        verify_refs(row, "sources", seen, row["status"] == "measured")
    for row in rows(data, "alternatives", required=True):
        for key in ("name", "tradeoff"):
            field(row, key)
    verify_refs(data, "decision_sources", seen)


def render(data, output):
    validate(data)
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph

    ink, muted, accent = map(colors.HexColor, ("#111630", "#46536C", "#4532A8"))
    styles = {
        "kicker": ParagraphStyle("Kicker", fontName="Helvetica-Bold", fontSize=9, leading=13, textColor=accent, spaceAfter=8),
        "title": ParagraphStyle("Title", fontName="Helvetica-Bold", fontSize=26, leading=29, textColor=ink, spaceAfter=13),
        "section": ParagraphStyle("Section", fontName="Helvetica-Bold", fontSize=15, leading=19, textColor=accent, spaceBefore=13, spaceAfter=7, keepWithNext=True),
        "body": ParagraphStyle("Body", fontName="Helvetica", fontSize=10.4, leading=14, textColor=ink, spaceAfter=6, alignment=TA_LEFT),
        "note": ParagraphStyle("Note", fontName="Helvetica", fontSize=9.6, leading=13, textColor=muted, spaceAfter=8),
    }
    story = []
    def add(text, style="body"):
        story.append(Paragraph(text, styles[style]))
    def line(label, value, style="body"):
        add(f"<b>{escape(label)}</b> {escape(value)}", style)
    def refs(row, field_name="sources"):
        return ", ".join(row.get(field_name, [])) or "None listed"

    add("IDEA FRICTION  /  FEASIBILITY AUDITOR", "kicker")
    add(escape(data["title"]), "title")
    line("As of", data["as_of"], "note")
    add("Decision", "section")
    line("Verdict:", data["verdict"])
    line("Why:", data["rationale"])
    line("Evidence:", refs(data, "decision_sources"))
    line("Confidence and limits:", data["confidence"])
    line("Next action:", data["next_action"])
    line("What would change the verdict:", data["revisit_trigger"])
    add("What is being decided", "section")
    for k in ("proposal", "objective", "commitment"):
        line(k.capitalize() + ":", data[k])
    for key in ("soundness", "value", "timing"):
        line(key.capitalize() + ":", data["assessment"][key])
    for item in data["alternatives"]:
        line("Alternative / " + item["name"] + ":", item["tradeoff"])
    line("Sensitivity:", data["sensitivity"])

    add("Decision metrics", "section")
    for metric in data["metrics"]:
        line(metric["name"] + ":", f'{metric["value"]} | {metric["unit"]} | {metric["status"]} | {metric["scope"]}')
        line("Method and threshold:", f'{metric["method"]} Threshold: {metric["threshold"]}. Evidence: {refs(metric)}.', "note")
    add("Evidence ledger", "section")
    for claim in data["claims"]:
        line(claim["status"].capitalize() + (" / blocking:" if claim["blocking"] else ":"), claim["claim"])
        line("Basis:", f'{claim["basis"]} Decision impact: {claim["impact"]} Support: {refs(claim)}. Counterevidence: {refs(claim, "counter_sources")}.', "note")
    add("Sources and limits", "section")
    if not data["sources"]:
        add("No checkable source was available. Treat evidence-dependent claims accordingly.", "note")
    for source in data["sources"]:
        label = escape(f'{source["id"]}  {source["title"]}')
        url = source.get("url")
        if url:
            label = '<link href="' + escape(url, quote=True) + '" color="#4532A8"><u>' + label + '</u></link>'
        add(label)
        add(escape(f'{source["locator"]} | Checked {source["checked_on"]}'), "note")
        line("Supports:", source["supports"])
        line("Does not establish:", source["limits"], "note")
    add("The renderer checks structure and references. It does not verify claims, open links, or calculate a feasibility score.", "note")

    def footer(canvas, doc):
        canvas.setStrokeColor(colors.HexColor("#DADDEC"))
        canvas.line(doc.leftMargin, 44, A4[0] - doc.rightMargin, 44)
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(muted)
        canvas.drawString(doc.leftMargin, 29, "Feasibility audit  |  " + data["as_of"])
        canvas.drawRightString(A4[0] - doc.rightMargin, 29, str(doc.page))

    from io import BytesIO
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=44, bottomMargin=60, leftMargin=49, rightMargin=49,
                            title=data["title"], author="Idea Friction & Feasibility Auditor")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    with Path(output).open("xb") as file:
        file.write(buffer.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Local audit JSON")
    parser.add_argument("output", type=Path, help="New PDF path (will not overwrite)")
    args = parser.parse_args()
    try:
        if args.output.suffix.lower() != ".pdf":
            raise ValueError("Output must have a .pdf extension")
        render(json.loads(args.input.read_text(encoding="utf-8")), args.output)
    except (ValueError, OSError, ImportError) as error:
        parser.exit(2, f"Report not written: {error}\n")


if __name__ == "__main__":
    main()
