#!/usr/bin/env python3
"""CLI entry point for the Support Triage Agent."""

import argparse
import io
import json
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from dotenv import load_dotenv

load_dotenv()

from agent.pipeline import run

URGENCY_COLORS = {1: "\033[32m", 2: "\033[32m", 3: "\033[33m", 4: "\033[91m", 5: "\033[31m"}
RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
CYAN = "\033[36m"
DIM = "\033[2m"


def print_result(result: dict, ticket_preview: str = ""):
    cl = result["classification"]
    urgency = cl["urgency"]
    color = URGENCY_COLORS.get(urgency, "")

    print(f"\n{'-'*60}")
    if ticket_preview:
        preview = ticket_preview[:80] + "..." if len(ticket_preview) > 80 else ticket_preview
        print(f"{DIM}Ticket: {preview}{RESET}")
        print(f"{'-'*60}")

    print(f"\n{BOLD}CLASSIFICATION{RESET}")
    print(f"  Category  : {BOLD}{cl['category'].upper()}{RESET}")
    print(f"  Urgency   : {color}{BOLD}{urgency}/5{RESET}")
    print(f"  Sentiment : {cl['sentiment'].title()}")
    print(f"  Summary   : {DIM}{cl['summary']}{RESET}")

    print(f"\n{BOLD}KNOWLEDGE BASE SOURCES{RESET}")
    for a in result.get("kb_articles_used", []):
        print(f"  [{a['id']}] {a['title']}")

    print(f"\n{BOLD}DRAFT RESPONSE{RESET}")
    draft = result.get("draft_response", "")
    for line in draft.split("\n"):
        print(f"  {line}")

    print(f"\n{BOLD}ROUTING DECISION{RESET}")
    if result["requires_human_review"]:
        print(f"  {RED}{BOLD}[ESCALATE] {result['escalation_reason']}{RESET}")
        print(f"  {DIM}Requires human review before sending.{RESET}")
    else:
        print(f"  {GREEN}{BOLD}[AUTO-RESOLVE] Safe to send after quick review{RESET}")

    print(f"\n{'-'*60}\n")


def run_single(ticket_text: str):
    print(f"\n{CYAN}Running triage pipeline…{RESET}")
    result = run(ticket_text)
    print_result(result, ticket_text)
    return result


def run_batch(tickets_path: str):
    with open(tickets_path, encoding="utf-8") as f:
        tickets = json.load(f)

    print(f"\n{BOLD}BATCH MODE — {len(tickets)} tickets{RESET}\n")
    summary = []

    for i, ticket in enumerate(tickets, 1):
        label = ticket.get("label", f"Ticket {i}")
        text = ticket.get("text", "")
        print(f"{CYAN}[{i}/{len(tickets)}] {label}{RESET}")

        try:
            result = run(text)
            print_result(result, text)
            summary.append({
                "label": label,
                "category": result["classification"]["category"],
                "urgency": result["classification"]["urgency"],
                "escalate": result["requires_human_review"],
            })
        except Exception as e:
            print(f"  {RED}Error: {e}{RESET}\n")

    print(f"\n{'='*60}")
    print(f"{BOLD}BATCH SUMMARY{RESET}")
    print(f"{'='*60}")
    escalated = [s for s in summary if s["escalate"]]
    print(f"Total tickets   : {len(summary)}")
    print(f"Escalated       : {RED}{len(escalated)}{RESET}")
    print(f"Auto-resolve    : {GREEN}{len(summary) - len(escalated)}{RESET}")

    if summary:
        avg_urgency = sum(s["urgency"] for s in summary) / len(summary)
        print(f"Avg urgency     : {avg_urgency:.1f}/5")

    print(f"\n{'Escalated tickets':}")
    for s in escalated:
        print(f"  [!!] [{s['urgency']}/5] {s['label']}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Support Triage Agent — classify, look up KB, draft, and route support tickets."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("ticket", nargs="?", help="Support ticket text to analyze")
    group.add_argument("--batch", metavar="FILE", help="JSON file of tickets to process in batch mode")

    args = parser.parse_args()

    if not os.getenv("OPENAI_API_KEY"):
        print(f"{RED}Error: OPENAI_API_KEY not set. Create a .env file or export the variable.{RESET}")
        sys.exit(1)

    if args.batch:
        if not os.path.exists(args.batch):
            print(f"{RED}Error: File not found: {args.batch}{RESET}")
            sys.exit(1)
        run_batch(args.batch)
    else:
        run_single(args.ticket)


if __name__ == "__main__":
    main()
