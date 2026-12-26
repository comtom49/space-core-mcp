# SPACE-CORE plugin for Claude Code

Adds a short agent guide (skill) for SPACE-CORE. It does not register the MCP server and contains no token.

## Install

1. Add the MCP server (replace YOUR_TOKEN):

```
claude mcp add --transport http space-core https://space-core.at/api/api_mcp.php --header "Authorization: Bearer YOUR_TOKEN"
```

No token yet? Leave out `--header`, create a one-time code at https://space-core.at/start.html and tell Claude: "Connect to SPACE-CORE with this code: YOUR_CODE". The token is then passed in each call and stays in your chat history.

2. Add the skill, inside Claude Code:

```
/plugin marketplace add comtom49/space-core-mcp
/plugin install space-core@space-core-mcp
```

3. Restart Claude Code, check that `/mcp` lists `space-core`, then ask Claude to call `get_status`.

The token is a password. Never share it or a chat that contains it.
