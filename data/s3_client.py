import boto3
import io
import pandas as pd
import json
from typing import Iterator

from config import (
    AWS_ACCESS_KEY_ID,
    AWS_REGION,
    AWS_SECRET_ACCESS_KEY,
    AWS_SESSION_TOKEN,
    S3_BUCKET,
)

_client_kwargs = {"region_name": AWS_REGION}
if AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY:
    _client_kwargs.update(
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    )
    if AWS_SESSION_TOKEN:
        _client_kwargs["aws_session_token"] = AWS_SESSION_TOKEN

s3 = boto3.client("s3", **_client_kwargs)


# -----------------------------
# PARQUET (unchanged)
# -----------------------------
def read_parquet_from_s3(key: str) -> pd.DataFrame:
    obj = s3.get_object(Bucket=S3_BUCKET, Key=key)
    return pd.read_parquet(io.BytesIO(obj["Body"].read()))


# -----------------------------
# NDJSON (FULL LOAD)
# -----------------------------
def read_ndjson_from_s3(key: str, dtype: dict | None = None) -> pd.DataFrame:
    obj = s3.get_object(Bucket=S3_BUCKET, Key=key)

    # Read entire file
    raw = obj["Body"].read().decode("utf-8")

    if not raw.strip():
        return pd.DataFrame()

    # pandas handles ndjson natively
    return pd.read_json(io.StringIO(raw), lines=True, dtype=dtype)


# -----------------------------
# JSON
# -----------------------------
def read_json_from_s3(key: str) -> dict:
    obj = s3.get_object(Bucket=S3_BUCKET, Key=key)
    raw = obj["Body"].read().decode("utf-8")
    return json.loads(raw) if raw.strip() else {}


def list_keys_from_s3(prefix: str) -> list[dict]:
    paginator = s3.get_paginator("list_objects_v2")
    keys: list[dict] = []
    for page in paginator.paginate(Bucket=S3_BUCKET, Prefix=prefix):
        for obj in page.get("Contents", []):
            keys.append({"key": obj["Key"], "size": obj.get("Size")})
    return keys


# -----------------------------
# NDJSON (STREAMING / CHUNKED)
# -----------------------------
def stream_ndjson_from_s3(key: str, chunk_size: int = 1000) -> Iterator[pd.DataFrame]:
    """
    Stream NDJSON in chunks to avoid loading entire file into memory.
    Critical for large datasets.
    """
    obj = s3.get_object(Bucket=S3_BUCKET, Key=key)

    buffer = []
    
    for line in obj["Body"].iter_lines():
        if line:
            buffer.append(json.loads(line))

        if len(buffer) >= chunk_size:
            yield pd.DataFrame(buffer)
            buffer = []

    # leftover
    if buffer:
        yield pd.DataFrame(buffer)