"""
agents/base_agent.py — The BaseAgent class.

All three role-specific agents inherit from this.  It implements the
full agentic loop:

    PERCEIVE  → Load conversation memory from DB
    THINK     → Send messages to Groq (LLM reasons about what to do)
    ACT       → Parse LLM output for TOOL_CALL directives, execute them
    OBSERVE   → Inject tool result back as a system observation
    RESPOND   → Return the final assistant message to the caller

Tool call format expected from the LLM:
    TOOL_CALL: <tool_name> | key1="value1" | key2=123

The agent runs a loop: if the LLM issues a tool call, we execute it,
add the observation, and call the LLM again — up to MAX_TOOL_ITERATIONS.
"""

import re
import json
from typing import Optional, List
from groq import Groq
from config import Config
from database import db
from models.conversation import Conversation


class BaseAgent:
    """
    Base class for all AI agents.

    Subclasses must set:
        self.agent_type  : str  — identifier stored in Conversation table
        self.system_prompt : str — the role-defining system prompt

    Subclasses may override:
        self.available_tools : dict[str, callable] — name → function mapping
    """

    # Safety limit: never loop more than this many tool calls per response
    MAX_TOOL_ITERATIONS = 3

    def __init__(self):
        self.client = Groq(api_key=Config.GROQ_API_KEY)
        self.model = Config.GROQ_MODEL
        self.agent_type = "base"
        self.system_prompt = "You are a helpful AI assistant."
        self.available_tools: dict = {}

    # ── Public interface ──────────────────────────────────────────────────────

    def chat(self, user_id: int, user_message: str, extra_context: dict = None) -> str:
        """
        Full agentic loop for one user turn.

        Args:
            user_id:       DB id of the user sending the message.
            user_message:  The raw text the user typed.
            extra_context: Optional dict injected into the system prompt
                           (e.g. ticket data for summarization requests).

        Returns:
            The agent's final text response.
        """

        # ── PERCEIVE: load memory ─────────────────────────────────────────────
        history = self._load_memory(user_id)

        # ── Build messages list for Groq ──────────────────────────────────────
        system = self._build_system_prompt(extra_context)
        messages = [{"role": "system", "content": system}]
        messages.extend(history)                         # prior turns
        messages.append({"role": "user", "content": user_message})

        # ── Save the user message to memory ───────────────────────────────────
        self._save_message(user_id, "user", user_message)

        # ── THINK → ACT → OBSERVE loop ────────────────────────────────────────
        final_response = self._agent_loop(user_id, messages)

        # ── Save agent's final response to memory ─────────────────────────────
        self._save_message(user_id, "assistant", final_response)

        return final_response

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _agent_loop(self, user_id: int, messages: list) -> str:
        """
        Core loop: THINK → ACT (tool call) → OBSERVE → repeat or RESPOND.
        """
        for iteration in range(self.MAX_TOOL_ITERATIONS):
            # THINK: ask the LLM
            response_text = self._call_llm(messages)

            # ACT: check if the LLM wants to call a tool
            tool_call = self._parse_tool_call(response_text)

            if not tool_call:
                # No tool call — this is the final response
                return response_text

            # Execute the tool
            tool_name = tool_call["name"]
            tool_args = tool_call["args"]

            print(f"  🔧 [{self.agent_type}] Tool call: {tool_name}({tool_args})")

            if tool_name in self.available_tools:
                tool_result = self.available_tools[tool_name](**tool_args)
            else:
                tool_result = {"error": f"Unknown tool: {tool_name}"}

            # OBSERVE: inject the result back into the conversation
            observation = (
                f"[TOOL RESULT for {tool_name}]\n"
                f"{json.dumps(tool_result, indent=2)}\n"
                f"[END TOOL RESULT]\n\n"
                f"Now respond to the user based on this result."
            )

            # Append both the assistant's tool-call message and the observation
            messages.append({"role": "assistant", "content": response_text})
            messages.append({"role": "user", "content": observation})

        # If we hit the loop limit, return whatever the LLM last said
        return response_text

    def _call_llm(self, messages: list) -> str:
        """Send messages to Groq and return the assistant's text."""
        completion = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
        )
        return completion.choices[0].message.content.strip()

    def _parse_tool_call(self, text: str) -> Optional[dict]:
        """
        Look for a TOOL_CALL directive in the LLM output.

        Expected format:
            TOOL_CALL: tool_name | key1="value1" | key2=123

        Returns a dict: {"name": str, "args": dict} or None.
        """
        # Match the TOOL_CALL line (may appear anywhere in the response)
        pattern = r"TOOL_CALL:\s*(\w+)((?:\s*\|\s*\w+=(?:\"[^\"]*\"|\d+))*)"
        match = re.search(pattern, text)

        if not match:
            return None

        tool_name = match.group(1).strip()
        args_raw = match.group(2)

        # Parse each | key="value" or | key=123 pair
        args = {}
        for pair in re.findall(r'(\w+)=("([^"]*)"|\d+)', args_raw):
            key = pair[0]
            raw_val = pair[1]
            # Strip surrounding quotes if present
            if raw_val.startswith('"') and raw_val.endswith('"'):
                args[key] = raw_val[1:-1]
            else:
                try:
                    args[key] = int(raw_val)
                except ValueError:
                    args[key] = raw_val

        return {"name": tool_name, "args": args}

    def _load_memory(self, user_id: int) -> List[dict]:
        """
        Load the last 20 messages from DB for this user + agent_type.
        Returns a list of {"role": ..., "content": ...} dicts.
        """
        records = (
            Conversation.query
            .filter_by(user_id=user_id, agent_type=self.agent_type)
            .order_by(Conversation.timestamp.asc())
            .limit(20)
            .all()
        )
        return [{"role": r.role, "content": r.content} for r in records]

    def _save_message(self, user_id: int, role: str, content: str):
        """Persist a single message to the Conversation table."""
        record = Conversation(
            user_id=user_id,
            agent_type=self.agent_type,
            role=role,
            content=content,
        )
        db.session.add(record)
        db.session.commit()

    def _build_system_prompt(self, extra_context: dict = None) -> str:
        """Combine the base system prompt with any extra context."""
        prompt = self.system_prompt
        if extra_context:
            ctx_text = "\n".join(f"  {k}: {v}" for k, v in extra_context.items())
            prompt += f"\n\n[CONTEXT INJECTED BY SYSTEM]\n{ctx_text}"
        return prompt

    def clear_memory(self, user_id: int):
        """Delete all conversation history for this user+agent. Useful for testing."""
        Conversation.query.filter_by(
            user_id=user_id, agent_type=self.agent_type
        ).delete()
        db.session.commit()
