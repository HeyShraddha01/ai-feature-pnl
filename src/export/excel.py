"""Excel workbook export (Brief §7.2, ADR 0011, ADR 0013).

Responsibility: write outputs/unit_economics.xlsx with live-formula P&L sheets.
Inputs: the assumptions and the pnl module. Outputs: the workbook. The Inputs sheet holds
blue (editable) cells; the P&L and No-AI baseline sheets reference them by formula, so
editing an input recalculates everything in Excel. Metadata is neutralised for release
(Part D): creator is set to a synthetic name.
"""
from __future__ import annotations

import pathlib

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from src.config import load_assumptions
from src.metrics.pnl import WORKED, sensitivity, worked_example

OUT = pathlib.Path(__file__).resolve().parents[2] / "outputs"

BLUE = PatternFill(start_color="DDEBF7", end_color="DDEBF7", fill_type="solid")
HEADER = PatternFill(start_color="1F3A5F", end_color="1F3A5F", fill_type="solid")


def build_workbook(path: pathlib.Path | None = None) -> pathlib.Path:
    path = path or (OUT / "unit_economics.xlsx")
    path.parent.mkdir(parents=True, exist_ok=True)

    a = load_assumptions()
    wb = Workbook()
    wb.properties.creator = "AI Feature P&L (synthetic)"
    wb.properties.lastModifiedBy = "AI Feature P&L (synthetic)"
    wb.properties.title = "AI Feature P&L — unit economics (synthetic)"
    wb.properties.description = "Synthetic, illustrative. No company data."
    _inputs_sheet(wb, a)
    _pnl_sheet(wb)
    _baseline_sheet(wb)
    _worked_example_sheet(wb)
    _sensitivity_sheet(wb, a)
    _notes_sheet(wb)
    wb.save(path)
    return path


def _inputs_sheet(wb: Workbook, a: dict) -> None:
    ws = wb.active
    ws.title = "Inputs"
    ws["A1"] = "Input"
    ws["B1"] = "Value"
    rows = [
        ("conversations_per_month", 100_000),
        ("avg_cost_per_conversation_inr", 12.0),
        ("resolved_rate", 0.55),
        ("human_cost_avoided_per_resolution_inr", 60.0),
        ("escalation_rate", 0.25),
        ("escalated_case_cost_inr", a["support_costs"]["escalated_case_cost"]),
        ("escalation_overhead_cost_inr", a["support_costs"]["escalation_overhead_cost"]),
        ("contact_propensity", a["support_costs"]["contact_propensity"]),
        ("fixed_tooling_cost_inr", a["economics"]["fixed_tooling_cost"]),
    ]
    for i, (name, value) in enumerate(rows, start=2):
        ws[f"A{i}"] = name
        ws[f"B{i}"] = value
        ws[f"B{i}"].fill = BLUE  # editable (blue) cells
    ws["A1"].fill = HEADER
    ws["B1"].fill = HEADER
    ws["A1"].font = ws["B1"].font = Font(color="FFFFFF", bold=True)
    _widths(ws, (42, 14))


def _pnl_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("P&L")
    ws["A1"] = "Metric"
    ws["B1"] = "Value (INR)"
    ws["A1"].fill = HEADER
    ws["B1"].fill = HEADER
    ws["A1"].font = ws["B1"].font = Font(color="FFFFFF", bold=True)
    # Live formulas referencing Inputs!B2..B10 (editing an input recalculates the P&L).
    rows = [
        ("Conversations", "=Inputs!B2"),
        ("Resolved outcomes", "=Inputs!B2*Inputs!B4"),
        ("Total AI cost", "=Inputs!B2*Inputs!B3"),
        ("Cost per resolved outcome", "=B4/B3"),
        ("Value created (avoided)", "=B3*Inputs!B9*Inputs!B5"),
        ("Escalation overhead cost", "=Inputs!B2*Inputs!B6*Inputs!B8"),
        ("Fixed tooling cost", "=Inputs!B10"),
        ("Net margin (incremental)", "=B6-B4-B7-B8"),
        ("Net margin (worked example, no escalation)", "=B3*Inputs!B5-B4"),
    ]
    for i, (name, formula) in enumerate(rows, start=2):
        ws[f"A{i}"] = name
        ws[f"B{i}"] = formula
    _widths(ws, (46, 16))


def _baseline_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("No-AI baseline")
    ws["A1"] = "Line"
    ws["B1"] = "No-AI baseline (INR)"
    ws["C1"] = "With AI (INR)"
    for c in ("A1", "B1", "C1"):
        ws[c].fill = HEADER
        ws[c].font = Font(color="FFFFFF", bold=True)
    rows = [
        ("Human handling — simple contacts", "=Inputs!B2*Inputs!B4*Inputs!B9*Inputs!B5", 0),
        ("Human handling — escalated cases", "=Inputs!B2*Inputs!B6*Inputs!B7", "=Inputs!B2*Inputs!B6*Inputs!B7"),
        ("Escalation overhead (AI already tried)", 0, "=Inputs!B2*Inputs!B6*Inputs!B8"),
        ("AI cost", 0, "=Inputs!B2*Inputs!B3"),
        ("Fixed tooling", 0, "=Inputs!B10"),
        ("Total", "=SUM(B2:B6)", "=SUM(C2:C6)"),
    ]
    for i, (name, base, ai) in enumerate(rows, start=2):
        ws[f"A{i}"] = name
        ws[f"B{i}"] = base
        ws[f"C{i}"] = ai
    ws["A8"] = "Net saving (baseline − With AI)"
    ws["B8"] = "=B7-C7"
    ws["A8"].font = Font(bold=True)
    ws["B8"].font = Font(bold=True)
    _widths(ws, (42, 22, 22))


def _worked_example_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("Worked example")
    ws["A1"] = "Worked example (Brief §7.2) — Synthetic, illustrative"
    ws["A1"].font = Font(bold=True)
    we = worked_example()
    rows = [
        ("Conversations per month", WORKED["conversations"]),
        ("Average AI cost per conversation (₹)", WORKED["avg_cost"]),
        ("Total AI cost (₹)", we["ai_cost"]),
        ("Resolved and still resolved after 7 days", WORKED["resolved"]),
        ("Cost per resolved outcome (₹)", round(we["cost_per_resolved"], 2)),
        ("Human handling cost avoided per resolution (₹)", WORKED["human_cost"]),
        ("Value created (₹)", we["value"]),
        ("Net margin (₹)", we["net_margin"]),
    ]
    for i, (name, value) in enumerate(rows, start=3):
        ws[f"A{i}"] = name
        ws[f"B{i}"] = value
    _widths(ws, (46, 16))


def _sensitivity_sheet(wb: Workbook, a: dict) -> None:
    ws = wb.create_sheet("Sensitivity")
    ws["A1"] = "Scenario"
    ws["B1"] = "Net margin (INR)"
    ws["C1"] = "Delta vs base"
    for c in ("A1", "B1", "C1"):
        ws[c].fill = HEADER
        ws[c].font = Font(color="FFFFFF", bold=True)
    df = sensitivity(WORKED["conversations"], WORKED["avg_cost"], 0.55, WORKED["human_cost"],
                     WORKED["escalation_rate"], WORKED["escalation_overhead_cost"],
                     WORKED["contact_propensity"], a["economics"]["fixed_tooling_cost"])
    for i, row in enumerate(df.itertuples(index=False), start=2):
        ws[f"A{i}"] = row.scenario
        ws[f"B{i}"] = round(row.net_margin, 0)
        ws[f"C{i}"] = round(row.delta_vs_base, 0)
    _widths(ws, (30, 18, 16))


def _notes_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("Notes")
    notes = [
        "All numbers are Synthetic, illustrative (R3). Nothing here is real or company data.",
        "The worked example is the Brief §7.2 simple view: escalation is NOT counted, giving ₹21,00,000 net margin.",
        "The P&L sheet is the incremental view vs a no-AI baseline (ADR 0013): value = resolved x propensity x ₹60; escalation = escalated x overhead; net margin = value - AI - overhead - fixed.",
        "The No-AI baseline sheet shows both worlds side by side; escalated_case_cost (₹150) exists in both and cancels.",
        "Contact propensity and escalation overhead are placeholders with TODO(source); see the Sensitivity sheet for the 0.3-1.0 propensity and ₹0-₹60 overhead ranges.",
        "Retention value is assumed (R6/R14): the D30 lift is a config value, not a measured causal effect.",
        "Amounts are banded; no PII is stored (R4, ADR 0003).",
    ]
    for i, note in enumerate(notes, start=1):
        ws[f"A{i}"] = note
    _widths(ws, (120,))


def _widths(ws, widths) -> None:
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
