# Graphify

Tools for video editing, motion graphics, AI images, and automation.

## Installed in this repo (load automatically in Claude Code sessions here)

| Source | What | Where |
|---|---|---|
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (Apache-2.0) | 9 HyperFrames skills: write HTML, render MP4 | `.claude/skills/` |
| [czlonkowski/n8n-skills](https://github.com/czlonkowski/n8n-skills) (MIT) | 15 n8n workflow-building skills | `.claude/skills/` |
| [czlonkowski/n8n-mcp](https://github.com/czlonkowski/n8n-mcp) (MIT) | n8n MCP server, docs/validation mode (7 tools) | `.mcp.json` |

To let n8n-mcp manage a real n8n instance, add `N8N_API_URL` and `N8N_API_KEY`
locally (do **not** commit the key), e.g.:

```
claude mcp add n8n-mcp -e MCP_MODE=stdio -e LOG_LEVEL=error -e DISABLE_CONSOLE_OUTPUT=true \
  -e N8N_API_URL=https://your-n8n-instance.com -e N8N_API_KEY=your-api-key -- npx n8n-mcp
```

HyperFrames rendering needs Node.js 22.19+ and FFmpeg.

## Not installed here

- [huggingface/diffusers](https://github.com/huggingface/diffusers): a Python library, not a skill or connector.
  Install with `pip install diffusers transformers accelerate torch` on a machine with a GPU.

Third-party licenses are in `third_party_licenses/`.
