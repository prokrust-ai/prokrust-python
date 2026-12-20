"""Review a prediction query without requesting deletion."""

import os

from prokrust import Client


def inspect():
    with Client(
        origin=os.environ["PROKRUST_URL"],
        namespace=os.environ["PROKRUST_NAMESPACE"],
        ksa_token_file=os.environ["PROKRUST_TOKEN_FILE"],
    ) as client:
        query = client.get_prediction_query(os.environ["PROKRUST_QUERY"])
        review = client.review_deletion("PredictionQuery", query)
        details = review.details
        r = details.resource
        print(f"{r.namespace}/{r.name} uid={r.uid} version={r.resource_version}")
        print(
            f"Ordinary deletion allowed={details.allowed} permissionsKnown={details.permissions_known} reason={details.reason!r}"
        )
        print(
            f"Managed={details.managed} finalizers={list(details.finalizers)} retention={details.retention_notice!r}"
        )
        if details.HasField("query_cascade"):
            cascade = details.query_cascade
            print(
                f"Cascade allowed={cascade.allowed} permissionsKnown={cascade.permissions_known} active={cascade.active_count} reason={cascade.reason!r}"
            )
            for child in cascade.children:
                print(f"Child {child.kind}/{child.name} uid={child.uid}")
            for blocker in cascade.blockers:
                print(f"Blocker {blocker.kind}/{blocker.name} uid={blocker.uid}")


if __name__ == "__main__":
    inspect()
