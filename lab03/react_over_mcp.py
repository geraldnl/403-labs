import asyncio
import json
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from litellm import acompletion
from litellm.exceptions import BadRequestError
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("LLM_MODEL")
BASE_DIR = Path(__file__).resolve().parent
TRACE_PATH = BASE_DIR / "evidence" / "react_via_mcp.txt"

params = StdioServerParameters(
    command="python",
    args=["server.py"],
    cwd=str(BASE_DIR),
)

ACTION_RE = re.compile(r"Action:\s*(\w+)\s*\nAction Input:\s*(.*)", re.DOTALL)
FAILED_GEN_RE = re.compile(r'"failed_generation"\s*:\s*"((?:\\.|[^"\\])*)"')


def parse_action(text: str):
    match = ACTION_RE.search(text or "")
    if not match:
        return None, None
    return match.group(1).strip(), match.group(2).strip()


def recover_tool_call(err: BadRequestError):
    """Extract (tool_name, args_dict) from Groq's tool_use_failed error if present."""
    match = FAILED_GEN_RE.search(str(err))
    if not match:
        return None, None
    try:
        unquoted = json.loads(f'"{match.group(1)}"')
        payload = json.loads(unquoted)
        name = payload.get("name")
        args = payload.get("arguments", {})
        if isinstance(args, str):
            args = json.loads(args)
        if name and isinstance(args, dict):
            return name, args
    except Exception:
        return None, None
    return None, None


async def run_react_mcp(question: str, max_steps: int = 6):
    if not MODEL:
        raise RuntimeError("LLM_MODEL is not set in .env or environment")

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Dynamically discover tools from the MCP server
            mcp_tools = (await session.list_tools()).tools
            tool_descriptions = "\n".join(
                [f"- {t.name}: {t.description}" for t in mcp_tools]
            )

            # 2. Build ReAct system prompt using discovered MCP tools
            system_prompt = f"""You are a helpful pharmacy assistant.
On every step, reply in plain text using this exact format:

Thought: <your brief reasoning>
Action: <tool_name> | finish
Action Input: <JSON object string for tool arguments, or final answer text if finish>

Available MCP Tools:
{tool_descriptions}
- finish: write the final response to the user

Rules:
- When calling an MCP tool, Action Input MUST be a valid JSON object (e.g. {{"item": "amoxicillin", "strength": "500mg"}}).
- Do not write Observation: yourself; wait for the environment response.
"""

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question},
            ]
            lines = [f"Question: {question}\n"]
            final_answer = None

            for step in range(1, max_steps + 1):
                recovered_call = False
                try:
                    resp = await acompletion(
                        model=MODEL,
                        temperature=0,
                        messages=messages,
                        stop=["Observation:"],
                    )
                    reply = (resp.choices[0].message.content or "").strip()
                    action, action_input = parse_action(reply)
                    step_log = reply
                except BadRequestError as err:
                    rec_name, rec_args = recover_tool_call(err)
                    if rec_name is not None:
                        action = rec_name
                        action_input = json.dumps(rec_args)
                        reply = (
                            f"Thought: Recovered MCP tool call from API error.\n"
                            f"Action: {action}\n"
                            f"Action Input: {action_input}"
                        )
                        step_log = f"{reply}\n[Recovered from Groq tool_use_failed]"
                        recovered_call = True
                    else:
                        obs = (
                            "Invalid output format. Reply in plain text using:\n"
                            "Thought: <reasoning>\n"
                            "Action: <tool_name> | finish\n"
                            "Action Input: <JSON args or final answer>"
                        )
                        lines.append(f"Step {step}:\n[BadRequestError: {err}]")
                        messages.append({"role": "user", "content": f"Observation: {obs}"})
                        lines.append(f"Observation: {obs}\n")
                        continue

                messages.append({"role": "assistant", "content": reply})
                lines.append(f"Step {step}:\n{step_log}")

                if not action:
                    obs = (
                        "Invalid format. Use:\n"
                        "Thought: <reasoning>\n"
                        "Action: <tool_name> | finish\n"
                        "Action Input: <JSON args or final answer>"
                    )
                    messages.append({"role": "user", "content": f"Observation: {obs}"})
                    lines.append(f"Observation: {obs}\n")
                    continue

                if action == "finish":
                    final_answer = action_input
                    lines.append(f"\nFinal Answer: {final_answer}")
                    break

                # Parse JSON arguments for session.call_tool
                if recovered_call:
                    args = json.loads(action_input)
                else:
                    try:
                        args = json.loads(action_input) if action_input else {}
                    except json.JSONDecodeError:
                        obs = (
                            f"Action Input for '{action}' must be a valid JSON object, "
                            f"e.g. {{\"item\": \"amoxicillin\", \"strength\": \"500mg\"}}."
                        )
                        messages.append({"role": "user", "content": f"Observation: {obs}"})
                        lines.append(f"Observation: {obs}\n")
                        continue

                # Execute the tool over MCP
                try:
                    tool_res = await session.call_tool(action, args)
                    res_parts = [
                        b.text if hasattr(b, "text") else str(b)
                        for b in tool_res.content
                    ]
                    obs = "\n".join(res_parts)
                except Exception as err:
                    obs = f"MCP tool call error: {err}"

                messages.append({"role": "user", "content": f"Observation: {obs}"})
                lines.append(f"Observation: {obs}\n")

            if final_answer is None:
                final_answer = f"Stopped after reaching max_steps ({max_steps})."
                lines.append(f"\nFinal Answer: {final_answer}")

            trace_output = "\n".join(lines)
            TRACE_PATH.parent.mkdir(parents=True, exist_ok=True)
            TRACE_PATH.write_text(trace_output, encoding="utf-8")
            print(trace_output)


if __name__ == "__main__":
    asyncio.run(
        run_react_mcp("Do we have amoxicillin 500mg in stock?")
    )