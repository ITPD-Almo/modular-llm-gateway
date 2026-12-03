"""Example drop-in that masks synthetic order IDs before they reach the model."""

import re

ORDER_ID = re.compile(r"\bORDER-[0-9]{4}\b", re.IGNORECASE)


class OrderMaskPlugin:
    def process_request(self, request):
        messages = []
        masked = 0
        for message in request["messages"]:
            text, count = ORDER_ID.subn("[ORDER HIDDEN]", message["content"])
            messages.append({**message, "content": text})
            masked += count
        if not masked:
            return request
        change = {
            "plugin": "order_mask",
            "stage": "request",
            "change": "Masked an example order ID before forwarding",
        }
        return {
            **request,
            "messages": messages,
            "plugin_changes": [*request.get("plugin_changes", []), change],
        }

    def process_response(self, response):
        return {**response, "plugin_trace": [*response.get("plugin_trace", []), "order_mask"]}
