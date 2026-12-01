## Lab 3 (2026-12-01)
* **Date:** 2026-12-01
* **Lab:** Lab 3
* **Tool:** Gemini
* **What I asked:** Helped troubleshoot a Groq `400 tool_use_failed` `ExceptionGroup` crash in `react_over_mcp.py` and understand MCP Inspector origin errors in Codespaces.
* **What I used:** The `BadRequestError` `failed_generation` fallback handler in `react_over_mcp.py` so the async MCP loop recovers instead of aborting on Groq tool-call formatting errors.
* **What I changed or checked:** Implemented `server.py` and `client_agent.py`, verified `pharmacy_stock.csv` queries, sales updates, and oversale refusals, completed `concept_check.md` in my own words, and confirmed `evidence/react_via_mcp.txt` output.