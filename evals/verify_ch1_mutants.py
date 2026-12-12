#!/usr/bin/env python3
"""Executable mutation-testing harness for Fowler Refactoring (2nd Ed.) Ch. 1."""

import math
import sys

PLAYS = {
    "hamlet": {"name": "Hamlet", "type": "tragedy"},
    "as-like": {"name": "As You Like It", "type": "comedy"},
    "henry": {"name": "Henry V", "type": "history"},
}


def usd(amount_cents):
    return f"${amount_cents / 100:,.2f}"


def statement_ref(invoice, plays):
    total_amount = 0
    volume_credits = 0
    result = f"Statement for {invoice['customer']}\n"
    for perf in invoice["performances"]:
        play = plays[perf["playID"]]
        if play["type"] == "tragedy":
            this_amount = 40000
            if perf["audience"] > 30:
                this_amount += 1000 * (perf["audience"] - 30)
        elif play["type"] == "comedy":
            this_amount = 30000
            if perf["audience"] > 20:
                this_amount += 10000 + 500 * (perf["audience"] - 20)
            this_amount += 300 * perf["audience"]
        else:
            raise ValueError(f"unknown type: {play['type']}")

        volume_credits += max(perf["audience"] - 30, 0)
        if play["type"] == "comedy":
            volume_credits += math.floor(perf["audience"] / 5)

        result += f"  {play['name']}: {usd(this_amount)} ({perf['audience']} seats)\n"
        total_amount += this_amount

    result += f"Amount owed is {usd(total_amount)}\n"
    result += f"You earned {volume_credits} credits\n"
    return result


def make_mutant(mutant_id):
    def mutated_statement(invoice, plays):
        total_amount = 0
        volume_credits = 0
        result = f"Statement for {invoice['customer']}\n"
        for perf in invoice["performances"]:
            play = plays[perf["playID"]]
            if play["type"] == "tragedy":
                this_amount = 40000
                if mutant_id == "M3":
                    if perf["audience"] > 29:
                        this_amount += 1000 * (perf["audience"] - 29)
                elif mutant_id == "E1":
                    if perf["audience"] >= 30:
                        this_amount += 1000 * (perf["audience"] - 30)
                else:
                    if perf["audience"] > 30:
                        this_amount += 1000 * (perf["audience"] - 30)
            elif play["type"] == "comedy":
                this_amount = 30000
                over_threshold = (
                    perf["audience"] >= 20 if mutant_id == "M2" else perf["audience"] > 20
                )
                if over_threshold:
                    this_amount += 10000 + 500 * (perf["audience"] - 20)
                this_amount += 300 * perf["audience"]
            else:
                if mutant_id == "M5":
                    this_amount = 0
                else:
                    raise ValueError(f"unknown type: {play['type']}")

            if mutant_id != "M1":
                volume_credits += max(perf["audience"] - 30, 0)
                if play["type"] == "comedy" and mutant_id != "M4":
                    volume_credits += math.floor(perf["audience"] / 5)

            result += f"  {play['name']}: {usd(this_amount)} ({perf['audience']} seats)\n"
            total_amount += this_amount

        if mutant_id == "M1":
            total_audience = sum(p["audience"] for p in invoice["performances"])
            volume_credits = max(total_audience - 30, 0)
            if any(plays[p["playID"]]["type"] == "comedy" for p in invoice["performances"]):
                volume_credits += math.floor(total_audience / 5)

        if mutant_id == "M6":
            for perf in invoice["performances"]:
                play = plays[perf["playID"]]
                if play["type"] == "tragedy":
                    extra = 1000 * (perf["audience"] - 30) if perf["audience"] > 30 else 0
                    total_amount += 40000 + extra
                elif play["type"] == "comedy":
                    extra = (
                        10000 + 500 * (perf["audience"] - 20)
                        if perf["audience"] > 20
                        else 0
                    )
                    total_amount += 30000 + extra + 300 * perf["audience"]

        result += f"Amount owed is {usd(total_amount)}\n"
        result += f"You earned {volume_credits} credits\n"
        return result

    return mutated_statement


def build_hidden_suite():
    boundaries = [0, 1, 4, 5, 19, 20, 21, 29, 30, 31, 100]
    cases = []
    for aud in boundaries:
        cases.append(
            (f"tragedy@{aud}", {"customer": "C", "performances": [{"playID": "hamlet", "audience": aud}]})
        )
        cases.append(
            (f"comedy@{aud}", {"customer": "C", "performances": [{"playID": "as-like", "audience": aud}]})
        )
    cases.append(
        (
            "multi-comedy@25x2",
            {
                "customer": "C",
                "performances": [
                    {"playID": "as-like", "audience": 25},
                    {"playID": "as-like", "audience": 25},
                ],
            },
        )
    )
    cases.append(
        ("unknown-type", {"customer": "C", "performances": [{"playID": "henry", "audience": 20}]})
    )
    return cases


def evaluate_mutant(mutant_fn, suite):
    killing_cases = []
    for label, invoice in suite:
        try:
            ref_out, ref_err = statement_ref(invoice, PLAYS), None
        except Exception as exc:
            ref_out, ref_err = None, type(exc).__name__

        try:
            mut_out, mut_err = mutant_fn(invoice, PLAYS), None
        except Exception as exc:
            mut_out, mut_err = None, type(exc).__name__

        if ref_out != mut_out or ref_err != mut_err:
            killing_cases.append(label)
    return killing_cases


def main():
    suite = build_hidden_suite()
    non_equivalent = ["M1", "M2", "M3", "M4", "M5", "M6"]
    killed = 0

    for mid in non_equivalent:
        witnesses = evaluate_mutant(make_mutant(mid), suite)
        if witnesses:
            killed += 1
            print(f"[PASS] {mid} KILLED ({len(witnesses)} witnesses, first={witnesses[0]})")
        else:
            print(f"[FAIL] {mid} SURVIVED")

    eq_witnesses = evaluate_mutant(make_mutant("E1"), suite)
    eq_status = "SURVIVED (expected equivalent)" if not eq_witnesses else f"UNEXPECTED KILL: {eq_witnesses}"
    print(f"[INFO] E1 -> {eq_status}")
    print(f"Mutation score: {killed}/{len(non_equivalent)} non-equivalent mutants killed.")

    return 0 if killed >= 5 and not eq_witnesses else 1


if __name__ == "__main__":
    sys.exit(main())
