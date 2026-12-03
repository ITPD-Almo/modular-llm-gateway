"""Request rules for the synthetic support tickets used in the demo."""

import re
from typing import Any

TICKET = re.compile(r"\bDEMO-TICKET-\d{4}\b", re.IGNORECASE | re.ASCII)
ORDER = re.compile(r"\bORDER-\d{4}\b", re.IGNORECASE | re.ASCII)
INTERNAL_ONLY = re.compile(r"\bDEMO-INTERNAL-ONLY\b", re.IGNORECASE | re.ASCII)


class InternalTicketGuard:
    def process_request(self, request: dict[str, Any]) -> dict[str, Any]:
        if any(INTERNAL_ONLY.search(message["content"]) for message in request["messages"]):
            raise ValueError("The demo ticket is marked internal-only.")
        return request

    def process_response(self, response: dict[str, Any]) -> dict[str, Any]:
        return response


class TicketMaskPlugin:
    pattern = TICKET
    replacement = "[TICKET MASKED]"
    label = "ticket"

    def process_request(self, request: dict[str, Any]) -> dict[str, Any]:
        messages = []
        total = 0
        for message in request["messages"]:
            safe_text, count = self.pattern.subn(self.replacement, message["content"])
            messages.append({**message, "content": safe_text})
            total += count
        if not total:
            return request
        noun = "identifier" if total == 1 else "identifiers"
        changes = list(request.get("plugin_changes", []))
        changes.append(
            {
                "plugin": f"{self.label}_mask",
                "stage": "request",
                "change": f"Masked {total} demo {self.label} {noun} before forwarding",
            }
        )
        return {**request, "messages": messages, "plugin_changes": changes}

    def process_response(self, response: dict[str, Any]) -> dict[str, Any]:
        return {
            **response,
            "plugin_trace": [*response.get("plugin_trace", []), f"{self.label}_mask"],
        }


class OrderMaskPlugin(TicketMaskPlugin):
    pattern = ORDER
    replacement = "[ORDER MASKED]"
    label = "order"
