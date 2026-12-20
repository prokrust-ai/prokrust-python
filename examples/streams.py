"""Inspect an existing prediction run without creating resources."""

import asyncio
import os
from contextlib import aclosing

from prokrust import AsyncClient


async def inspect():
    async with AsyncClient(
        origin=os.environ["PROKRUST_URL"],
        namespace=os.environ["PROKRUST_NAMESPACE"],
        ksa_token_file=os.environ["PROKRUST_TOKEN_FILE"],
    ) as client:
        run = await client.predictions.get(os.environ["PROKRUST_PREDICTION_RUN"])
        async with aclosing(client.watch_prediction_run(run)) as events:
            first = await anext(events)
            print("Snapshot:", first.resource.name, first.resource.uid)

        targets = await client.list_prediction_run_log_targets(run)
        if targets:
            count = 0
            async for _ in client.stream_prediction_run_logs(
                run, targets[0], tail_lines=10
            ):
                count += 1  # Avoid printing potentially sensitive log content.
            print("Log lines read:", count)

        entry = await anext(client.predictions.files(run, page_size=1), None)
        if entry is None:
            raise RuntimeError("No published files")
        data = await client.download_prediction_run_file(run, entry)
        print("Verified file bytes:", len(data))


if __name__ == "__main__":
    asyncio.run(inspect())
