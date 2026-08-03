import logging
from typing import Dict, Any, List, Optional
from app.mcp.mcp_server import CareerToolsMCPServer

logger = logging.getLogger(__name__)

class MCPClient:
    """
    MCP Client wrapper enabling agentic orchestrator to interact with local and remote MCP servers.
    """
    def __init__(self, server: Optional[CareerToolsMCPServer] = None):
        self.server = server or CareerToolsMCPServer()

    def discover_tools(self) -> List[Dict[str, Any]]:
        """Queries connected MCP server for available tool schemas."""
        return self.server.list_tools()

    def execute_mcp_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches tool execution request to MCP Server via standardized protocol."""
        logger.info(f"MCP Client dispatching call to tool: {tool_name}")
        return self.server.call_tool(tool_name, arguments)
