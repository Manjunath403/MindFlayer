from __future__ import annotations

import logging
import os
from typing import Any

logger = logging.getLogger(__name__)


def _get_client():
    endpoint = os.getenv("OPENSEARCH_ENDPOINT", "")
    if not endpoint:
        return None

    import boto3
    from opensearchpy import OpenSearch, RequestsHttpConnection
    from requests_aws4auth import AWS4Auth

    region = os.getenv("AWS_BEDROCK_REGION", "us-east-1")
    credentials = boto3.Session().get_credentials()
    auth = AWS4Auth(
        credentials.access_key,
        credentials.secret_key,
        region,
        "aoss",
        session_token=credentials.token,
    )

    host = endpoint.replace("https://", "").replace("http://", "")
    return OpenSearch(
        hosts=[{"host": host, "port": 443}],
        http_auth=auth,
        use_ssl=True,
        verify_certs=True,
        connection_class=RequestsHttpConnection,
        timeout=30,
    )


def get_similar_past_fixes(
    git_diff: str,
    changed_files: list,
    failed_tests: list,
    top_k: int = 3,
) -> list[dict]:
    client = _get_client()
    if not client:
        logger.warning("get_similar_past_fixes: OPENSEARCH_ENDPOINT not set — returning empty.")
        return []

    try:
        from llm.embeddings import get_embeddings

        error_snippets = [
            item.get("error", "") for item in (failed_tests or [])[:3]
        ]
        query_text = "\n".join([
            git_diff[:2000],
            str(changed_files),
            *error_snippets,
        ])

        embeddings = get_embeddings()
        query_vector = embeddings.embed_query(query_text)

        body = {
            "size": top_k,
            "query": {
                "knn": {
                    "embedding": {
                        "vector": query_vector,
                        "k": top_k,
                    }
                }
            },
        }

        response = client.search(index="healer-memory", body=body)
        hits = response.get("hits", {}).get("hits", [])

        results = []
        for hit in hits:
            doc = hit["_source"]
            doc.pop("embedding", None)
            results.append(doc)

        logger.info("Retrieved %d similar past fixes from OpenSearch", len(results))
        return results

    except Exception as e:
        logger.error("get_similar_past_fixes failed: %s", e)
        return []


def get_similar_past_test_plans(
    changed_files: list[str],
    git_diff: str,
    top_k: int = 2,
) -> list[dict[str, Any]]:
    client = _get_client()
    if not client:
        logger.warning("get_similar_past_test_plans: OPENSEARCH_ENDPOINT not set — returning empty.")
        return []

    try:
        from llm.embeddings import get_embeddings

        query_text = "\n".join([
            str(changed_files),
            git_diff[:3000],
        ])

        embeddings = get_embeddings()
        query_vector = embeddings.embed_query(query_text)

        body = {
            "size": top_k,
            "query": {
                "knn": {
                    "embedding": {
                        "vector": query_vector,
                        "k": top_k,
                    }
                }
            },
        }

        response = client.search(index="architect-memory", body=body)
        hits = response.get("hits", {}).get("hits", [])

        results = []
        for hit in hits:
            doc = hit["_source"]
            doc.pop("embedding", None)
            results.append(doc)

        logger.info("Retrieved %d similar past test plans from OpenSearch", len(results))
        return results

    except Exception as e:
        logger.error("get_similar_past_test_plans failed: %s", e)
        return []
