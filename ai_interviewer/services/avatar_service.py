from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AvatarSession:
    available: bool
    embed_url: str | None = None
    message: str = ""


class AvatarService:
    def __init__(
        self,
        api_key: str | None,
        agent_id: str | None,
        embed_url: str | None,
    ):
        self.api_key = api_key
        self.agent_id = agent_id
        self.embed_url = embed_url

    def get_session(self) -> AvatarSession:
        if not self.api_key or not self.embed_url:
            return AvatarSession(
                available=False,
                message=(
                    "Video avatar is not configured. The provider SDK/API and embed "
                    "workflow must be verified before use."
                ),
            )
        return AvatarSession(
            available=True,
            embed_url=self.embed_url,
            message="Beyond Presence integration is configured.",
        )

    def start_session(self) -> AvatarSession:
        return self.get_session()

    def stop_session(self) -> None:
        return None
