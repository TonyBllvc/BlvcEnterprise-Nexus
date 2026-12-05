# MCP and external agent-tool connectivity

MCP is an optional future integration, not required for the first release. Do not add an MCP server or dependency until a specific, approved use case exists.

If added later:
- Expose narrowly scoped tools with typed input/output contracts.
- Reuse the platform authorization and audit layer.
- Treat tool arguments and remote responses as untrusted.
- Require approval for destructive, financial, security-sensitive or irreversible operations.
- Never expose raw database connections, shell execution or unrestricted filesystem access.
- Apply timeouts, rate limits, logging and tool allowlists.
- Keep BLVCVision domain tools behind service interfaces so they can be used internally without MCP.

Potential future tools: read fixture status, inspect data quality, generate a research prompt, retrieve prediction summary, inspect system health and explain model status. Tool availability must reflect actual implemented features.
