from datetime import datetime, timezone


class AgentHandoff:

    @staticmethod
    def create(
        source_agent: str,
        target_agent: str,
        information_shared: list[str]
    ) -> dict:

        handoff = {
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "source_agent": source_agent,

            "target_agent": target_agent,

            "information_shared": information_shared,

            "status": "VALIDATED"
        }

        print(
            f"\n[Handoff] {source_agent} → {target_agent}"
        )

        for information in information_shared:
            print(f"  ✓ {information}")

        return handoff