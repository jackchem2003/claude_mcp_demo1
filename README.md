# mcpvertexai

In VS Code, open the Claude Desktop config file:

code %APPDATA%\Claude\claude_desktop_config.json

Install the Python dependencies:

pip install mcp fastmcp google-genai grpcio

Set your Google API key as an environment variable before starting Claude Desktop:

setx GOOGLE_API_KEY "your-google-api-key"

You can also use `GEMINI_API_KEY` if you prefer that name.

In the Claude Desktop config file:

{
  "mcpServers": {
    "VertexAIMCP": {
      "command": "python",
      "args": [
        "C:\\d\\Claude_mcp\\mcpclaude.py"
      ]
    }
  },

  "env": {
    "GOOGLE_API_KEY": "your-google-api-key"
  },

  "preferences": {
    "coworkWebSearchEnabled": true,
    "remoteToolsDeviceName": "",
    "coworkScheduledTasksEnabled": false,
    "ccdScheduledTasksEnabled": false,

    "epitaxyPrefs": {
      "starred-local-code-sessions": [],
      "starred-cowork-spaces": [],
      "starred-session-groups": []
    }
  }
}
