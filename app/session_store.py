"""S3-backed session persistence with sliding-window conversation management.

Falls back to a local JSON file per session when no AWS credentials/buckets are
configured, so the project is runnable without a cloud account.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from app.config import settings
from app.models import Message, SessionState

LOCAL_DIR = Path("local_sessions")


class SessionStore:
    def __init__(self) -> None:
        self._s3 = None
        if settings.has_aws:
            import boto3

            self._s3 = boto3.client("s3", region_name=settings.aws_region)
        else:
            LOCAL_DIR.mkdir(exist_ok=True)

    def _key(self, session_id: str) -> str:
        return f"sessions/{session_id}.json"

    def load(self, session_id: str) -> SessionState:
        raw = self._read_raw(session_id)
        if raw is None:
            return SessionState(session_id=session_id)
        return SessionState.model_validate_json(raw)

    def save(self, state: SessionState) -> None:
        state = self._apply_sliding_window(state)
        raw = state.model_dump_json()
        if self._s3 is not None:
            self._s3.put_object(
                Bucket=settings.session_bucket, Key=self._key(state.session_id), Body=raw
            )
        else:
            path = LOCAL_DIR / f"{state.session_id}.json"
            path.write_text(raw)

    def _read_raw(self, session_id: str) -> str | None:
        if self._s3 is not None:
            try:
                obj = self._s3.get_object(
                    Bucket=settings.session_bucket, Key=self._key(session_id)
                )
                return obj["Body"].read().decode("utf-8")
            except self._s3.exceptions.NoSuchKey:
                return None
        path = LOCAL_DIR / f"{session_id}.json"
        if not path.exists():
            return None
        return path.read_text()

    def _apply_sliding_window(self, state: SessionState) -> SessionState:
        """Keep only the most recent N conversational turns (user+assistant pairs),
        but never trim tool_calls — identity resolution depends on the full
        tool-call history surviving message-window compression.
        """
        window = settings.sliding_window_turns
        turn_messages = [m for m in state.messages if m.role.value in ("user", "assistant")]
        if len(turn_messages) <= window:
            return state
        keep_from = turn_messages[-window]
        keep_index = state.messages.index(keep_from)
        state.messages = state.messages[keep_index:]
        return state
