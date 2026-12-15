"""Open Perpetual Care: US cemetery perpetual care and pre-need trust rules, with a calculator.

A reference, not legal advice.
"""
from .calc import (PreneedPayment, Result, Sale, checklist, deposit_due, in_effect, perpetual_care, preneed,
                   report_due, report_status, rule_amount)
from .data import all_states, list_states, load_state

__version__ = "0.1.0"
__all__ = ["Sale", "PreneedPayment", "Result", "perpetual_care", "preneed", "checklist", "report_status",
           "report_due", "deposit_due", "rule_amount", "in_effect", "load_state", "list_states", "all_states"]
