import asyncio
from agents import ask_college_bot

TEST_QUERIES = [
    # 1. General greeting -> manager_agent only
    "Hi! Who can help me here?",
    # 2. Single-department query -> admin_agent -> manager_agent
    "How many days does it take to get a bonafide certificate and what form do I need?",
    # 3. Multi-department query -> it_agent + learning_hub_agent -> manager_agent
    "How do I connect to campus Wi-Fi, and what are the Central Library hours?",
]


async def run_tests() -> None:
    for idx, query in enumerate(TEST_QUERIES, start=1):
        print(f"\n{'=' * 60}")
        print(f"TEST {idx}: {query}")
        print("=" * 60)
        result = await ask_college_bot(query)
        print(f"Consulted Agents : {', '.join(result['agents'])}")
        print(f"Final Response   :\n{result['response']}")


if __name__ == "__main__":
    asyncio.run(run_tests())