from __future__ import annotations

import datetime
import logging
import os
import uuid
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


def store_fix_from_api(data: dict[str, Any]) -> bool:
    client = _get_client()
    if not client:
        logger.warning("store_fix_from_api: OPENSEARCH_ENDPOINT not set — skipping.")
        return False

    try:
        from llm.embeddings import get_embeddings

        failed_tests = data.get("failed_tests", [])
        error_snippets = [t.get("error", "")[:200] for t in failed_tests[:5]]

        text = "\n".join([
            str(data.get("git_diff", ""))[:3000],
            str(data.get("changed_files", [])),
            str(data.get("proposed_fix", "")),
            *error_snippets,
        ])

        embeddings = get_embeddings()
        vector = embeddings.embed_documents([text])[0]

        doc = {
            "embedding": vector,
            "rca_type": str(data.get("rca_type", "")),
            "rca_report": str(data.get("rca_report", "")),
            "proposed_fix": str(data.get("proposed_fix", "")),
            "proposed_patch": str(data.get("proposed_patch", "")),
            "file_edits": data.get("file_edits", []),
            "target_files": data.get("target_files", []),
            "fix_branch": str(data.get("fix_branch", "")),
            "confidence_score": float(data.get("confidence_score", 0)),
            "repo_url": str(data.get("repo_url", "")),
            "changed_files": data.get("changed_files", []),
            "test_plan": str(data.get("test_plan", "")),
            "session_id": str(data.get("session_id", "")),
            "pr_url": str(data.get("pr_url", "")),
            "pr_number": data.get("pr_number"),
            "created_at": datetime.datetime.utcnow().isoformat(),
        }

        client.index(index="healer-memory", body=doc)
        logger.info("Stored fix in OpenSearch healer-memory")
        return True

    except Exception as e:
        logger.error("store_fix_from_api failed: %s", e)
        return False


def store_test_plan(data: dict[str, Any]) -> bool:
    client = _get_client()
    if not client:
        logger.warning("store_test_plan: OPENSEARCH_ENDPOINT not set — skipping.")
        return False

    test_plan = str(data.get("test_plan", ""))
    if not test_plan.strip():
        return False

    try:
        from llm.embeddings import get_embeddings

        text = "\n".join([
            str(data.get("changed_files", [])),
            str(data.get("git_diff", ""))[:3000],
            test_plan[:3000],
        ])

        embeddings = get_embeddings()
        vector = embeddings.embed_documents([text])[0]

        doc = {
            "embedding": vector,
            "test_plan": test_plan,
            "changed_files": data.get("changed_files", []),
            "repo_url": str(data.get("repo_url", "")),
            "total_tests": int(data.get("total_tests", 0)),
            "passed_tests": int(data.get("passed_tests", 0)),
            "session_id": str(data.get("session_id", "")),
            "created_at": datetime.datetime.utcnow().isoformat(),
        }

        client.index(index="architect-memory", body=doc)
        logger.info("Stored test plan in OpenSearch architect-memory")
        return True

    except Exception as e:
        logger.error("store_test_plan failed: %s", e)
        return False
