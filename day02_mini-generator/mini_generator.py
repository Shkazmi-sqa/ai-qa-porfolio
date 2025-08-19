#!/usr/bin/env python3
"""
Day 2 – Mini Test Case Generator (v1, no APIs)

Focus: variables, lists, loops, if/else, functions.
Input: requirement (via --requirement or --file).
Output: printed test cases (happy/edge/negative) + optional JSON save.
"""

import argparse
import json

# -----------------------------
# 1) Core data (variables & lists)
# -----------------------------
DEFAULT_REQUIREMENT = "User can log in with email and password"

TEMPLATE_STEPS = [
    "Open the application",
    "Navigate to the relevant screen",
    "Enter required inputs",
    "Submit",
]

# -----------------------------
# 2) Small helper functions
# -----------------------------
def read_requirement_from_file(path: str) -> str:
    # utf-8-sig handles Windows BOM files
    with open(path, "r", encoding="utf-8-sig") as f:
        return f.read().strip() or DEFAULT_REQUIREMENT

def happy_cases(req: str):
    return [
        {
            "title": "Happy: Valid typical input",
            "type": "happy",
            "steps": [
                "Open login page",
                "Enter valid email and password",
                "Click Login",
            ],
            "expected_result": "User is signed in and redirected to dashboard.",
        },
        {
            "title": "Happy: Boundary min length values",
            "type": "happy",
            "steps": [
                "Open login page",
                "Enter shortest valid email/password",
                "Click Login",
            ],
            "expected_result": "Login succeeds with minimal valid inputs.",
        },
    ]

def edge_cases(req: str):
    return [
        {
            "title": "Edge: Leading/trailing spaces",
            "type": "edge",
            "steps": [
                "Open login page",
                "Enter email/password with spaces around",
                "Click Login",
            ],
            "expected_result": "Spaces trimmed or validation message shown appropriately.",
        },
        {
            "title": "Edge: Slow network",
            "type": "edge",
            "steps": [
                "Throttle network to 'Slow 3G'",
                "Attempt login",
                "Wait for response",
            ],
            "expected_result": "Loading state shown; no duplicate submissions; eventual correct result.",
        },
    ]

def negative_cases(req: str):
    return [
        {
            "title": "Negative: Wrong password",
            "type": "negative",
            "steps": [
                "Open login page",
                "Enter valid email and incorrect password",
                "Click Login",
            ],
            "expected_result": "Login denied with generic, safe error message.",
        },
        {
            "title": "Negative: Required fields empty",
            "type": "negative",
            "steps": [
                "Open login page",
                "Leave email and password empty",
                "Click Login",
            ],
            "expected_result": "Submission blocked; required field errors are shown.",
        },
    ]

def generate_cases(req: str):
    # Combine lists (loops happen later when printing)
    return happy_cases(req) + edge_cases(req) + negative_cases(req)

# -----------------------------
# 3) Pretty print & JSON save
# -----------------------------
def print_cases(req: str, cases):
    line = "=" * 72
    print(line)
    print("Requirement:")
    print(req)
    print(line)
    print()

    for i, tc in enumerate(cases, start=1):
        print(f"[{i}] {tc['title']} — {tc['type']}")
        for idx, step in enumerate(tc["steps"], start=1):
            print(f"   {idx}. {step}")
        print(f"   Expected: {tc['expected_result']}\n")

def save_json(path: str, req: str, cases):
    payload = {"requirement": req, "test_cases": cases}
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"Saved JSON → {path}")

# -----------------------------
# 4) CLI (arguments) + main
# -----------------------------
def main():
    parser = argparse.ArgumentParser(description="Mini Test Case Generator (v1)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--requirement", type=str, help="Plain-text requirement")
    group.add_argument("--file", type=str, help="Path to .txt requirement")
    parser.add_argument("--save-json", type=str, help="Optional path to save JSON")
    args = parser.parse_args()

    req = (
        args.requirement
        if args.requirement
        else read_requirement_from_file(args.file) if args.file
        else DEFAULT_REQUIREMENT
    )

    cases = generate_cases(req)
    print_cases(req, cases)

    if args.save_json:
        save_json(args.save_json, req, cases)

if __name__ == "__main__":
    main()
