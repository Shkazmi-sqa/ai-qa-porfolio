#!/usr/bin/env python3
"""
Day 1 – Requirement → Test Case Generator (Beginner Friendly)

What it does:
- Takes a plain-text requirement.
- If OPENAI_API_KEY is set, calls OpenAI to generate test cases (happy + edge + negative).
- If not, uses a tiny rule-based fallback so you still get output today.

Run:
  python test_case_generator.py --requirement "User can log in with email and password"

Optional:
  python test_case_generator.py --file requirement.txt
"""

import os
import json
import argparse
import textwrap
from typing import List, Dict, Any

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass  # it's okay if dotenv isn't installed yet

import requests

# -----------------------------
# Config
# -----------------------------
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
OPENAI_URL = "https://api.openai.com/v1/chat/completions"

SYSTEM_PROMPT = """You are an expert Software QA engineer.
Given a single software requirement, produce concise, structured test cases:

- Include: title, type (happy/edge/negative), steps (3-6 bullet points), expected_result (1-2 lines).
- Prefer realistic inputs and boundary values.
- Avoid redundant cases.
- Output strict JSON with key 'test_cases' as a list of objects.
"""

USER_PROMPT_TEMPLATE = """Requirement:
{req}

Produce:
- 3 happy path cases
- 3 edge cases
- 2 negative cases

Return JSON only:
{{
  "test_cases": [
    {{
      "title": "...",
      "type": "happy|edge|negative",
      "steps": ["step 1", "step 2", "step 3"],
      "expected_result": "..."
    }}
  ]
}}
"""

# -----------------------------
# Fallback generator (no API)
# -----------------------------
def fallback_generate(requirement: str) -> Dict[str, Any]:
    """Very simple, deterministic cases so the script works with no API key."""
    base = requirement.lower()
    is_login = any(x in base for x in ["login", "log in", "sign in"])

    cases: List[Dict[str, Any]] = []

    # Happy
    cases.append({
        "title": "Valid input – typical user",
        "type": "happy",
        "steps": [
            "Open the application",
            f"Navigate to the screen for: {requirement}",
            "Enter typical valid inputs",
            "Submit the form/action"
        ],
        "expected_result": "Operation succeeds with correct success message/state."
    })
    cases.append({
        "title": "Valid boundary – minimum acceptable values",
        "type": "happy",
        "steps": [
            "Open the application",
            f"Go to the feature: {requirement}",
            "Enter minimal valid inputs (shortest lengths, earliest dates, etc.)",
            "Submit"
        ],
        "expected_result": "Accepted and processed successfully."
    })
    cases.append({
        "title": "Valid boundary – maximum acceptable values",
        "type": "happy",
        "steps": [
                "Open the application",
                f"Access: {requirement}",
                "Enter maximum-length valid inputs / upper bounds",
                "Submit"
        ],
        "expected_result": "Accepted without truncation; success confirmation shown."
    })

    # Edge
    cases.append({
        "title": "Edge: leading/trailing spaces",
        "type": "edge",
        "steps": [
            "Open the application",
            f"Go to the feature: {requirement}",
            "Enter inputs with leading/trailing spaces",
            "Submit"
        ],
        "expected_result": "Spaces are trimmed or validated; correct behavior occurs."
    })
    cases.append({
        "title": "Edge: special characters",
        "type": "edge",
        "steps": [
            "Open the application",
            f"Go to: {requirement}",
            r"Enter inputs containing special characters like ! @ # $ % ^ & * ( )",
            "Submit"
        ],
        "expected_result": "Input is accepted if allowed or proper validation message appears."
    })
    cases.append({
        "title": "Edge: slow network / delayed response",
        "type": "edge",
        "steps": [
            "Throttle network (if possible) or simulate delay",
            f"Trigger the action for: {requirement}",
            "Wait for response"
        ],
        "expected_result": "UI shows loading state; no duplicate submissions; result handled gracefully."
    })

    # Negative
    if is_login:
        cases.append({
            "title": "Negative: invalid password",
            "type": "negative",
            "steps": [
                "Open login page",
                "Enter registered email and invalid password",
                "Click Sign in"
            ],
            "expected_result": "Login is rejected; clear error without revealing which field is wrong."
        })
        cases.append({
            "title": "Negative: account lock after multiple failures",
            "type": "negative",
            "steps": [
                "Open login page",
                "Enter wrong creds repeatedly (e.g., 5 times)",
                "Attempt one more login"
            ],
            "expected_result": "Account is temporarily locked; appropriate message displayed."
        })
    else:
        cases.append({
            "title": "Negative: invalid format",
            "type": "negative",
            "steps": [
                f"Open the feature: {requirement}",
                "Enter clearly invalid format (e.g., letters in numeric field)",
                "Submit"
            ],
            "expected_result": "Validation prevents submission; helpful error displayed."
        })
        cases.append({
            "title": "Negative: required fields empty",
            "type": "negative",
            "steps": [
                f"Open the feature: {requirement}",
                "Leave mandatory fields blank",
                "Submit"
            ],
            "expected_result": "Submission blocked; required field messages shown."
        })

    return {"test_cases": cases}

# -----------------------------
# OpenAI call
# -----------------------------
def call_openai(requirement: str) -> Dict[str, Any]:
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_PROMPT_TEMPLATE.format(req=requirement)},
    ]
    payload = {
        "model": OPENAI_MODEL,
        "messages": messages,
        "temperature": 0.2,
    }
    resp = requests.post(OPENAI_URL, headers=headers, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    # Extract text
    content = data["choices"][0]["message"]["content"]
    # Try to parse JSON (model is instructed to return JSON)
    try:
        parsed = json.loads(content)
        assert "test_cases" in parsed and isinstance(parsed["test_cases"], list)
        return parsed
    except Exception:
        # If the model didn't return strict JSON, try to extract JSON substring
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1:
            maybe = content[start:end+1]
            try:
                parsed = json.loads(maybe)
                return parsed
            except Exception:
                pass
        # fallback to a single generic case
        return {
            "test_cases": [{
                "title": "AI output could not be parsed",
                "type": "edge",
                "steps": [
                    "Review prompt/response formatting",
                    "Re-run with temperature=0.0 or try again"
                ],
                "expected_result": "Structured JSON is returned and parsed correctly."
            }]
        }

# -----------------------------
# CLI
# -----------------------------
def read_requirement_from_file(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read().strip()

def main():
    parser = argparse.ArgumentParser(description="Generate test cases from a requirement.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--requirement", type=str, help="Plain-text requirement")
    group.add_argument("--file", type=str, help="Path to a .txt file containing the requirement")
    parser.add_argument("--json", action="store_true", help="Print raw JSON only")
    args = parser.parse_args()

    requirement = args.requirement or read_requirement_from_file(args.file)

    if OPENAI_API_KEY:
        result = call_openai(requirement)
        source = "OpenAI"
    else:
        result = fallback_generate(requirement)
        source = "Fallback"

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    # Pretty print
    print("\n" + "="*72)
    print("Requirement:")
    print(textwrap.fill(requirement, width=70))
    print("="*72)
    print(f"Generated by: {source}\n")

    for i, tc in enumerate(result.get("test_cases", []), start=1):
        print(f"[{i}] {tc.get('title','(no title)')}  —  {tc.get('type','')}")
        steps = tc.get("steps", [])
        for s_idx, step in enumerate(steps, start=1):
            print(f"   {s_idx}. {step}")
        print(f"   Expected: {tc.get('expected_result','')}\n")

if __name__ == "__main__":
    main()
