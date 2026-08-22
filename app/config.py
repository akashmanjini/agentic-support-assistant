import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    session_bucket: str = os.getenv("SESSION_BUCKET", "")
    attachment_bucket: str = os.getenv("ATTACHMENT_BUCKET", "")
    database_url: str = os.getenv("DATABASE_URL", "")
    sliding_window_turns: int = int(os.getenv("SLIDING_WINDOW_TURNS", "12"))
    bedrock_model_id: str = os.getenv(
        "BEDROCK_MODEL_ID", "anthropic.claude-sonnet-4-5-20250929-v1:0"
    )
    ses_sender: str = os.getenv("SES_SENDER", "support@example.com")

    @property
    def has_aws(self) -> bool:
        return bool(self.session_bucket and self.attachment_bucket)

    @property
    def has_database(self) -> bool:
        return bool(self.database_url)


settings = Settings()
