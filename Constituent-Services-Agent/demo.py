#!/usr/bin/env python3
"""
Demo script for Constituent Services Agent.

Demonstrates basic Q&A functionality in mock mode without requiring Azure services.
Run with: python demo.py
"""

import asyncio
import os
import sys

# Ensure mock mode
os.environ["USE_MOCK_SERVICES"] = "true"

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agent import ConstituentAgent, MockFoundryIQKnowledgeBase


def print_header():
    """Print demo header."""
    print("\n" + "=" * 70)
    print("  Washington Constituent Services Agent - Training Demo")
    print("  Mode: MOCK (no Azure services required)")
    print("=" * 70 + "\n")


def print_section(title: str):
    """Print section divider."""
    print("\n" + "-" * 50)
    print(f"  {title}")
    print("-" * 50 + "\n")


async def demo_basic_query():
    """Demonstrate basic Q&A functionality."""
    print_section("Demo 1: Washington Basic Food Query")

    # Initialize agent with mock knowledge base
    kb = MockFoundryIQKnowledgeBase()
    agent = ConstituentAgent(knowledge_base=kb)

    query = "How do I apply for Basic Food benefits?"
    print(f"User: {query}\n")

    result = await agent.process_query(query)

    print(f"Agent: {result.response}\n")
    print(f"Confidence: {result.confidence:.1%}")
    print(f"Processing time: {result.processing_time_ms}ms")

    if result.citations:
        print(f"\nCitations ({len(result.citations)}):")
        for i, cite in enumerate(result.citations, 1):
            print(f"  [{i}] {cite.title} ({cite.agency})")
            print(f"      {cite.url}")

    if result.disclaimer:
        print(f"\nDisclaimer: {result.disclaimer}")


async def demo_license_query():
    """Demonstrate Washington license renewal query."""
    print_section("Demo 2: Washington License Renewal Query")

    kb = MockFoundryIQKnowledgeBase()
    agent = ConstituentAgent(knowledge_base=kb)

    query = "How do I renew my driver's license?"
    print(f"User: {query}\n")

    result = await agent.process_query(query)

    print(f"Agent: {result.response}\n")
    print(f"Confidence: {result.confidence:.1%}")

    if result.citations:
        print(f"\nCitations ({len(result.citations)}):")
        for i, cite in enumerate(result.citations, 1):
            print(f"  [{i}] {cite.title} ({cite.agency})")
            print(f"      {cite.url}")


async def demo_low_confidence():
    """Demonstrate low confidence response with escalation offer."""
    print_section("Demo 3: Low Confidence Query (Escalation)")

    kb = MockFoundryIQKnowledgeBase()
    agent = ConstituentAgent(knowledge_base=kb, confidence_threshold=0.5)

    query = "What is the status of my claim?"
    print(f"User: {query}\n")

    result = await agent.process_query(query)

    print(f"Agent: {result.response}\n")
    print(f"Confidence: {result.confidence:.1%}")

    if result.should_escalate:
        print("\nThe mock suggests a simulated referral; no support queue is connected.")

    if result.suggested_actions:
        print("\nSuggested Actions:")
        for action in result.suggested_actions:
            print(f"  - {action['label']} ({action['type']})")


async def demo_eligibility_query():
    """Demonstrate eligibility query with disclaimer."""
    print_section("Demo 4: Benefits Eligibility Query")

    kb = MockFoundryIQKnowledgeBase()
    agent = ConstituentAgent(knowledge_base=kb)

    query = "Am I eligible for Apple Health?"
    print(f"User: {query}\n")

    result = await agent.process_query(query)

    print(f"Agent: {result.response}\n")
    print(f"Confidence: {result.confidence:.1%}")

    if result.disclaimer:
        print(f"\nDisclaimer: {result.disclaimer}")


async def demo_interactive():
    """Interactive demo mode."""
    print_section("Interactive Demo")
    print("Type your questions below (or 'quit' to exit)\n")

    kb = MockFoundryIQKnowledgeBase()
    agent = ConstituentAgent(knowledge_base=kb)

    while True:
        try:
            query = input("You: ").strip()
            if not query:
                continue
            if query.lower() in ("quit", "exit", "q"):
                print("\nGoodbye!")
                break

            result = await agent.process_query(query)

            print(f"\nAgent: {result.response}")
            print(f"\n[Confidence: {result.confidence:.1%}]")

            if result.citations:
                print(f"[Sources: {', '.join(c.agency for c in result.citations)}]")

            if result.should_escalate:
                print("[Simulation only: consult the agency's official contact options]")

            print()

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")


async def main():
    """Run all demos."""
    print_header()

    # Run automated demos
    await demo_basic_query()
    await demo_license_query()
    await demo_low_confidence()
    await demo_eligibility_query()

    # Offer interactive mode
    print("\n" + "=" * 70)
    response = input("\nWould you like to try interactive mode? (y/n): ").strip().lower()
    if response in ("y", "yes"):
        await demo_interactive()

    print("\n" + "=" * 70)
    print("  Demo Complete!")
    print("  To run the web interface: python -m src.main")
    print("  Then open http://localhost:5000 in your browser")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
