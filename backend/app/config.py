"""Settings read from environment variables (set by the SAM template in AWS)."""
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    # Claude in Amazon Bedrock model IDs carry the "anthropic." prefix.
    model_id: str = os.getenv("MODEL_ID", "anthropic.claude-sonnet-5-5")
    # Small, fast model for quick add (plain language -> run).
    quick_model_id: str = os.getenv("QUICK_MODEL_ID", "anthropic.claude-haiku-5-5")
    guardrail_id: str = os.getenv("GUARDRAIL_ID", "")
    guardrail_version: str = os.getenv("GUARDRAIL_VERSION", "DRAFT")
    table_name: str = os.getenv("TABLE_NAME", "")  # empty -> local JSON file store
    data_file: str = os.getenv("DATA_FILE", "data/local_store.json")
    access_code: str = os.getenv("ACCESS_CODE", "")  # optional demo gate
    # Default location for the weather forecast (Tel Aviv).
    latitude: float = float(os.getenv("LATITUDE", "32.08"))
    longitude: float = float(os.getenv("LONGITUDE", "34.78"))


settings = Settings()
