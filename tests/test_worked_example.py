"""Worked example reproduces the Brief §6 numbers exactly (₹21.8 / ₹21,00,000)."""
from __future__ import annotations

import pathlib

from openpyxl import load_workbook

from src.export.excel import build_workbook
from src.metrics.pnl import worked_example


def test_worked_example_numbers():
    we = worked_example()
    assert abs(we["cost_per_resolved"] - 21.8) <= 0.1, we["cost_per_resolved"]
    assert we["net_margin"] == 2_100_000.0
    assert we["ai_cost"] == 1_200_000.0
    assert we["value"] == 3_300_000.0


def test_excel_worked_example_sheet(tmp_path):
    path = build_workbook(tmp_path / "unit_economics.xlsx")
    wb = load_workbook(path, data_only=False)
    assert "Worked example" in wb.sheetnames
    ws = wb["Worked example"]
    values = {ws[f"A{i}"].value: ws[f"B{i}"].value for i in range(3, 11)}
    assert values["Total AI cost (₹)"] == 1_200_000.0
    assert values["Value created (₹)"] == 3_300_000.0
    assert values["Net margin (₹)"] == 2_100_000.0


def test_excel_pnl_uses_live_formulas(tmp_path):
    path = build_workbook(tmp_path / "unit_economics.xlsx")
    wb = load_workbook(path, data_only=False)
    ws = wb["P&L"]
    # The P&L cells must be formulas referencing the Inputs sheet (editable), not values.
    assert ws["B3"].value == "=Inputs!B2*Inputs!B3"
    assert ws["B8"].value == "=B6-B3-B7-Inputs!B8"
    assert ws["B9"].value == "=B6-B3"  # worked-example margin, no escalation


def test_excel_inputs_are_blue(tmp_path):
    path = build_workbook(tmp_path / "unit_economics.xlsx")
    wb = load_workbook(path, data_only=False)
    ws = wb["Inputs"]
    assert ws["B2"].fill.start_color.rgb == "00DDEBF7"
