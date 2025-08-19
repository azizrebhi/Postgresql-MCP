import os
import asyncio
import nest_asyncio
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

nest_asyncio.apply()
load_dotenv()

class MCPClient:
    def __init__(self):
        self.session: ClientSession = None

    async def list_tools_and_prompts(self):
        """List tools and prompts from the MCP server."""
        tools_response = await self.session.list_tools()
        prompts_response = await self.session.list_prompts()

        print("\n=== Available Tools ===")
        for tool in tools_response.tools:
            print(f"- {tool.name}: {tool.description}")

        print("\n=== Available Prompts ===")
        for prompt in prompts_response.prompts:
            print(f"- {prompt.name}: {prompt.description}")

    async def run_prompt(self, prompt_name: str, **kwargs):
        """Run a specific prompt by name with keyword args."""
        # Auto-fetch schema for SQL prompt
        if prompt_name == "generate_sql_prompt" and "schema" not in kwargs:
            print("[INFO] Fetching schema automatically...")
            schema_result = await self.session.call_tool("get_schema_tool")
            schema_text = schema_result.content if hasattr(schema_result, "content") else schema_result
            kwargs["schema"] = schema_text

        print(f"\n[Running Prompt: {prompt_name}]")
        result = await self.session.call_prompt(prompt_name, arguments=kwargs)
        print(result.content if hasattr(result, "content") else result)

    async def run_tool(self, tool_name: str, **kwargs):
        """Run a specific tool by name with keyword args."""
        print(f"\n[Running Tool: {tool_name}]")
        result = await self.session.call_tool(tool_name, arguments=kwargs)
        print(result.content if hasattr(result, "content") else result)

    async def interactive_loop(self):
        """Simple REPL to interact with tools & prompts."""
        while True:
            cmd = input("\nCommand (list/run/quit): ").strip().lower()
            if cmd == "quit":
                break
            elif cmd == "list":
                await self.list_tools_and_prompts()
            elif cmd == "run":
                typ = input("Type (tool/prompt): ").strip().lower()
                name = input("Name: ").strip()
                args_str = input("Args as key=value pairs (comma separated): ").strip()
                args = {}
                if args_str:
                    for pair in args_str.split(","):
                        k, v = pair.split("=")
                        args[k.strip()] = v.strip()
                if typ == "tool":
                    await self.run_tool(name, **args)
                elif typ == "prompt":
                    await self.run_prompt(name, **args)
                else:
                    print("[ERROR] Unknown type.")
            else:
                print("[ERROR] Unknown command.")

    async def connect(self):
        """Connect to MCP server."""
        server_params = StdioServerParameters(
            command="uv",
            args=["run", "nlp_sql_server.py"],  # Replace with your server script
        )
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                self.session = session
                await session.initialize()
                print("[Connected to MCP server]")
                await self.interactive_loop()


async def main():
    client = MCPClient()
    await client.connect()


if __name__ == "__main__":
    asyncio.run(main())
