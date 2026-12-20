"""Inspect at most one activity graph without submitting any work."""

import asyncio
import os

from prokrust import AsyncClient


async def inspect():
    async with AsyncClient(
        origin=os.environ["PROKRUST_URL"],
        namespace=os.environ["PROKRUST_NAMESPACE"],
        ksa_token_file=os.environ["PROKRUST_TOKEN_FILE"],
    ) as client:
        page = await client.list_activities(page_size=20)
        for root in page.roots:
            if not root.HasField("resource_ref") or root.unavailable_reason:
                continue
            graph = await client.get_activity(root.resource_ref, page_size=50)
            print(
                f"{root.resource_ref.kind} nodes={len(graph.nodes)} edges={len(graph.edges)} "
                f"more={bool(graph.next_page_token)} incomplete={graph.incomplete}"
            )
            return
        print("No readable activity in the first page.")


if __name__ == "__main__":
    asyncio.run(inspect())
