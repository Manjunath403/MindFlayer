"""
Create KNN vector indexes in OpenSearch Serverless for MindFlayer RAG.
Indexes: healer-memory, architect-memory
Dimension: 1024 (Amazon Titan Embed Text v2 default)

Usage: python scripts/create-opensearch-indexes.py
"""

import os
import sys
import time

import boto3
from dotenv import load_dotenv
from opensearchpy import OpenSearch, RequestsHttpConnection
from requests_aws4auth import AWS4Auth

load_dotenv(os.path.join(os.path.dirname(__file__), "..", "ai-engine", ".env"))

ENDPOINT = os.getenv("OPENSEARCH_ENDPOINT", "")
REGION = os.getenv("AWS_BEDROCK_REGION", "us-east-1")
DIMENSION = 1024  # Titan Embed Text v2 default

if not ENDPOINT:
    print("ERROR: OPENSEARCH_ENDPOINT not set in ai-engine/.env")
    sys.exit(1)

credentials = boto3.Session().get_credentials()
auth = AWS4Auth(
    credentials.access_key,
    credentials.secret_key,
    REGION,
    "aoss",
    session_token=credentials.token,
)

host = ENDPOINT.replace("https://", "").replace("http://", "")
client = OpenSearch(
    hosts=[{"host": host, "port": 443}],
    http_auth=auth,
    use_ssl=True,
    verify_certs=True,
    connection_class=RequestsHttpConnection,
    timeout=30,
)

INDEXES = {
    "healer-memory": {
        "settings": {
            "index": {
                "knn": True,
            }
        },
        "mappings": {
            "properties": {
                "embedding": {
                    "type": "knn_vector",
                    "dimension": DIMENSION,
                    "method": {
                        "name": "hnsw",
                        "space_type": "cosinesimil",
                        "engine": "faiss",
                    },
                },
                "rca_type": {"type": "keyword"},
                "rca_report": {"type": "text"},
                "proposed_fix": {"type": "text"},
                "proposed_patch": {"type": "text"},
                "confidence_score": {"type": "float"},
                "repo_url": {"type": "keyword"},
                "session_id": {"type": "keyword"},
                "created_at": {"type": "date"},
            }
        },
    },
    "architect-memory": {
        "settings": {
            "index": {
                "knn": True,
            }
        },
        "mappings": {
            "properties": {
                "embedding": {
                    "type": "knn_vector",
                    "dimension": DIMENSION,
                    "method": {
                        "name": "hnsw",
                        "space_type": "cosinesimil",
                        "engine": "faiss",
                    },
                },
                "test_plan": {"type": "text"},
                "repo_url": {"type": "keyword"},
                "total_tests": {"type": "integer"},
                "passed_tests": {"type": "integer"},
                "session_id": {"type": "keyword"},
                "created_at": {"type": "date"},
            }
        },
    },
}


def main():
    print(f"OpenSearch endpoint: {ENDPOINT}")
    print(f"Region: {REGION}")
    print(f"Embedding dimension: {DIMENSION}")
    print("---")

    for name, body in INDEXES.items():
        try:
            if client.indices.exists(index=name):
                print(f"Index '{name}' already exists — skipping")
                continue
        except Exception:
            pass

        print(f"Creating index '{name}'...")
        try:
            client.indices.create(index=name, body=body)
            print(f"  [OK] Index '{name}' created")
        except Exception as e:
            if "already exists" in str(e).lower() or "resource_already_exists" in str(e).lower():
                print(f"  Index '{name}' already exists")
            else:
                print(f"  [FAIL] Failed: {e}")
                sys.exit(1)

    print("---")
    print("Done. Both indexes ready.")


if __name__ == "__main__":
    main()
