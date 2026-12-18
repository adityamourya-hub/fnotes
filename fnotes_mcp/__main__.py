"""Run the fnotes MCP server.

  python -m fnotes_mcp                      # stdio, for Claude Desktop / Claude Code
  python -m fnotes_mcp --http --port 8000   # streamable HTTP at /mcp, for ChatGPT or remote clients
"""
import argparse
import os
import sys


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python -m fnotes_mcp", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--http", action="store_true", help="serve streamable HTTP instead of stdio")
    parser.add_argument("--host", default="127.0.0.1", help="HTTP bind address (default 127.0.0.1)")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8000)))
    parser.add_argument("--allowed-host", action="append", default=[], metavar="HOST",
                        help="public hostname a proxy or tunnel forwards, e.g. abc.ngrok.app "
                             "(repeatable); enables Host-header checks for those names")
    args = parser.parse_args(argv)

    if not args.http:
        os.environ["FNOTES_MCP_ALLOW_PATHS"] = "1"  # local stdio: the client's own files are fair game
    from .server import mcp

    if not args.http:
        mcp.run()
        return
    os.environ.pop("FNOTES_MCP_ALLOW_PATHS", None)
    security = None
    if args.allowed_host:
        from mcp.server.transport_security import TransportSecuritySettings
        hosts = args.allowed_host + [f"{h}:*" for h in args.allowed_host]
        security = TransportSecuritySettings(enable_dns_rebinding_protection=True, allowed_hosts=hosts,
                                             allowed_origins=[f"https://{h}" for h in args.allowed_host])
    print(f"fnotes MCP listening on http://{args.host}:{args.port}/mcp", file=sys.stderr)
    mcp.run(transport="streamable-http", host=args.host, port=args.port, stateless_http=True,
            json_response=True, transport_security=security)


if __name__ == "__main__":
    main()
