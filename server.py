from mcp.server.mcpserver import MCPServer

from client import AsterixError, run_query

mcp = MCPServer("asterixdb")


@mcp.tool()
def list_datasets(dataverse: str = "TinySocial") -> list[str]:
    """List the datasets in an AsterixDB dataverse."""
    r = run_query("SELECT VALUE d.DatasetName FROM Metadata.`Dataset` d "
                  "WHERE d.DataverseName = $1 ORDER BY d.DatasetName;",
                  args=[dataverse])
    return r["rows"]


@mcp.tool(structured_output=True)
def run_readonly_query(statement: str) -> dict:
    """Run one read-only SQL++ query. Returns rows (at most 100), warnings,
    and a 'truncated' flag. Data-changing statements are refused by the server."""
    try:
        return run_query(statement)
    except AsterixError as e:
        # The agent needs the error as data so it can fix its query and retry.
        return {"status": "error", "error_code": e.error_code, "message": e.msg}


if __name__ == "__main__":
    mcp.run()
