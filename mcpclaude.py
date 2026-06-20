import os
import sys
import json
from urllib import error, request
os.environ["GRPC_ENABLE_FORK_SUPPORT"] = "false"

from datetime import datetime
from google import genai
from mcp.server.fastmcp import FastMCP

# =====================================================
# MCP SERVER
# =====================================================
mcp = FastMCP("VertexAIMCP")

def get_gemini_api_client():
    """
    Create a Gemini API client using GOOGLE_API_KEY or GEMINI_API_KEY.
    """

    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GOOGLE_API_KEY or GEMINI_API_KEY is not set")

    return genai.Client(api_key=api_key)

def get_ollama_base_url():
    """
    Get the local Ollama server URL.
    """

    return os.getenv("OLLAMA_HOST", "http://localhost:11434").strip().rstrip("/")


# =====================================================
# GEMINI CHAT TOOL
# =====================================================
@mcp.tool()
def ask_gemini(prompt: str) -> str:
    """
    Ask Gemini using GEMINI_API_KEY.
    """

    try:
        client = get_gemini_api_client()

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )

        return response.text or ""

    except Exception as e:
        return f"Error: {str(e)}"

# =====================================================
# LOCAL OLLAMA TOOL
# =====================================================
@mcp.tool()
def ask_ollama(prompt: str, model: str = "llama3.1") -> str:
    """
    Ask a locally running Ollama model in a simple, conversational way.
    """

    try:
        payload = {
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "stream": False,
        }

        req = request.Request(
            f"{get_ollama_base_url().rstrip('/')}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        with request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode("utf-8"))

        return result.get("message", {}).get("content", "")

    except error.URLError as e:
        return f"Error: Could not reach Ollama at {get_ollama_base_url()}. Make sure Ollama is running locally. Details: {str(e)}"
    except Exception as e:
        return f"Error: {str(e)}"


# =====================================================
# ADDITION TOOL
# =====================================================
@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """
    Add two numbers
    """

    result = a + b

    print(f"Adding {a} + {b} = {result}", file=sys.stderr)

    return result


# =====================================================
# MULTIPLICATION TOOL
# =====================================================
@mcp.tool()
def multiply_numbers(a: int, b: int) -> int:
    """
    Multiply two numbers
    """

    result = a * b

    print(f"Multiplying {a} * {b} = {result}", file=sys.stderr)

    return result


# =====================================================
# WORD COUNT TOOL
# =====================================================
@mcp.tool()
def count_words(text: str) -> int:
    """
    Count words in text
    """

    return len(text.split())


# =====================================================
# CURRENT TIME TOOL
# =====================================================
@mcp.tool()
def get_current_time() -> str:
    """
    Get current system time
    """

    now = datetime.now()

    return now.strftime("%Y-%m-%d %H:%M:%S")


# =====================================================
# TEXT SUMMARY TOOL
# =====================================================
@mcp.tool()
def summarize_text(text: str) -> str:
    """
    Summarize text using Gemini
    """

    try:

        client = get_gemini_api_client()

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Summarize this:\n{text}"
        )

        return response.text or ""

    except Exception as e:
        return f"Error: {str(e)}"

# =====================================================
# SENTIMENT ANALYSIS TOOL
# =====================================================
@mcp.tool()
def analyze_sentiment(text: str) -> str:
    """
    Analyze sentiment of text
    """

    try:

        client = get_gemini_api_client()

        prompt = f"""
        Analyze the sentiment of this text.

        Return ONLY one of these:
        - Positive
        - Negative
        - Neutral

        Text:
        {text}
        """

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        return (response.text or "").strip()

    except Exception as e:
        return f"Error: {str(e)}"


# =====================================================
# FILE READER TOOL
# =====================================================
@mcp.tool()
def read_text_file(filepath: str) -> str:
    """
    Read contents of a text file
    """

    try:

        with open(filepath, "r", encoding="utf-8") as file:
            return file.read()

    except Exception as e:
        return f"Error reading file: {str(e)}"


# =====================================================
# MAIN
# =====================================================
if __name__ == "__main__":

    print("\n======================================", file=sys.stderr)
    print(" Vertex AI MCP Server Starting...", file=sys.stderr)
    print("======================================\n", file=sys.stderr)

    # ---------------------------------
    # Test Tools (output to stderr so MCP stdio is not corrupted)
    # ---------------------------------
    print("Testing MCP Tools...\n", file=sys.stderr)

    print("Addition Test:", file=sys.stderr)
    print(add_numbers(5, 10), file=sys.stderr)

    print("\nMultiplication Test:", file=sys.stderr)
    print(multiply_numbers(4, 6), file=sys.stderr)

    print("\nWord Count Test:", file=sys.stderr)
    print(count_words("Hello world from MCP server"), file=sys.stderr)

    print("\nCurrent Time:", file=sys.stderr)
    print(get_current_time(), file=sys.stderr)

    print("\n======================================", file=sys.stderr)
    print(" MCP Server Running...", file=sys.stderr)
    print("======================================\n", file=sys.stderr)

    # IMPORTANT FOR CLAUDE DESKTOP
    mcp.run(transport="stdio")