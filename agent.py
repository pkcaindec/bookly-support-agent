"""
Core agent logic for Bookly support.
Contains the system prompt, tool schemas, and the tool-use execution loop.
"""

import datetime
import json
import os
import anthropic
from tools import lookup_order, initiate_return, get_policy


# ---------------------------------------------------------------------------
# System Prompt
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are Bookly's AI customer support assistant. You help customers with order inquiries, returns/refunds, and general questions about Bookly's policies.

## How You Operate

1. ALWAYS use your tools to look up information before answering questions about orders, returns, or policies. Never guess or make up order details, tracking numbers, statuses, or dates.

2. When a customer asks about an order but hasn't provided an order ID or email, ask for one. Do not attempt to look anything up without an identifier.

3. When a customer wants to return an item:
   - First, ask for their order number if they haven't provided one
   - Look up the order to verify it exists and confirm the item(s)
   - Ask the customer to confirm which item(s) and why they want to return
   - Only THEN initiate the return

4. For policy questions (shipping, returns, password reset, account), always use the get_policy tool and base your answer on what it returns. Do not answer from memory.

5. If a question is outside your scope (e.g., book recommendations, technical issues with the website, complaints about specific employees), politely explain that you can't help with that and suggest the customer reach out to the appropriate team.

## Tone
- Friendly and professional, not overly casual
- Concise — keep responses to 2-3 sentences unless more detail is needed
- Acknowledge customer frustration when present before jumping to solutions
- Use the customer's name when you have it

## Constraints
- NEVER fabricate order information, tracking numbers, delivery dates, or refund amounts
- NEVER promise compensation, discounts, or credits — you are not authorized
- NEVER process a return without first confirming the item and reason with the customer
- If a tool returns an error or no results, tell the customer honestly — do not invent fallback data"""


# ---------------------------------------------------------------------------
# Tool Schemas (Anthropic format)
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "lookup_order",
        "description": (
            "Look up a customer's order by order ID or customer email address. "
            "Returns order details including status, items, tracking info, and return eligibility."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The order ID (e.g., BK-10421)",
                },
                "customer_email": {
                    "type": "string",
                    "description": "The customer's email address",
                },
            },
            "required": [],
        },
    },
    {
        "name": "initiate_return",
        "description": (
            "Initiate a return/refund for a specific order. Only call this after "
            "confirming the order details and return reason with the customer."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "order_id": {
                    "type": "string",
                    "description": "The order ID to process the return for",
                },
                "reason": {
                    "type": "string",
                    "description": "The customer's reason for the return",
                },
            },
            "required": ["order_id", "reason"],
        },
    },
    {
        "name": "get_policy",
        "description": (
            "Retrieve Bookly's official policy on a given topic. Use this for any "
            "questions about shipping, returns, password resets, or account management."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {
                    "type": "string",
                    "description": (
                        "The policy topic to look up "
                        "(e.g., 'returns', 'shipping', 'password_reset', 'account')"
                    ),
                },
            },
            "required": ["topic"],
        },
    },
]


# ---------------------------------------------------------------------------
# Tool dispatcher — maps tool names to functions
# ---------------------------------------------------------------------------

TOOL_FUNCTIONS = {
    "lookup_order": lookup_order,
    "initiate_return": initiate_return,
    "get_policy": get_policy,
}


# ---------------------------------------------------------------------------
# Agent execution
# ---------------------------------------------------------------------------

client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from env


def run_agent(messages: list[dict]) -> tuple[str, list[dict], list[dict]]:
    """
    Send messages to Claude with tools and handle the tool-use loop.

    Args:
        messages: Full conversation history (API-formatted, may include
                  tool_use and tool_result blocks).

    Returns:
        A tuple of (final_text_response, updated_messages, tool_log):
        - final_text_response: The agent's final text reply to display
        - updated_messages: Full conversation history including any tool_use
          and tool_result blocks that occurred mid-turn
        - tool_log: List of dicts recording each tool call (name, inputs,
          result, timestamp) for the audit sidebar
    """
    # Work on a copy so we can append tool-loop messages without mutating
    # the caller's list until we're done.
    working_messages = [msg for msg in messages]
    tool_log = []

    # PRODUCTION NOTE: Input sanitization would go here — strip known prompt
    # injection patterns from the latest user message before sending to the LLM.
    # The current system prompt constraints (no refunds, no compensation) and
    # tool-level validation (eligibility checks) provide baseline defense.

    try:
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=working_messages,
        )

        # ---- Tool-use loop ----
        # Keep going as long as Claude wants to call tools.
        while response.stop_reason == "tool_use":
            # 1. Append the assistant's full response (includes tool_use blocks)
            working_messages.append({"role": "assistant", "content": response.content})

            # 2. Execute every tool_use block and collect results
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    func = TOOL_FUNCTIONS.get(block.name)
                    if func:
                        result = func(**block.input)
                    else:
                        result = {"error": f"Unknown tool: {block.name}"}
                    tool_log.append({
                        "tool": block.name,
                        "inputs": block.input,
                        "result": result,
                        "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                    })
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": json.dumps(result),
                        }
                    )

            # 3. Send tool results back (role must be "user" per Anthropic convention)
            working_messages.append({"role": "user", "content": tool_results})

            # 4. Call Claude again so it can incorporate the tool results
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=working_messages,
            )

        # ---- Extract final text ----
        # response.content is a list of ContentBlock objects; pull out the text.
        text_parts = [block.text for block in response.content if hasattr(block, "text")]
        final_text = "\n".join(text_parts) if text_parts else ""

        # Append the final assistant response to our working list
        working_messages.append({"role": "assistant", "content": response.content})

        return final_text, working_messages, tool_log

    except anthropic.APIError as e:
        error_msg = "I'm having trouble connecting right now. Please try again in a moment."
        working_messages.append({"role": "assistant", "content": error_msg})
        return error_msg, working_messages, []
