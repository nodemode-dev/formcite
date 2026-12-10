# MCP over local HTTP

This page is the section `## Over local HTTP` meant for `docs/MCP.md`. That page did not exist when this was written, so the text lives here until it is moved under its heading.

## Over local HTTP

The engine answers MCP at one address on this computer:

```
http://127.0.0.1:8330/mcp
```

The engine listens on 127.0.0.1 only, as the specification advises for a local server. The port is `FORMCITE_ENGINE_PORT` when set, 8330 otherwise. The path is `/mcp` at the root, not under `/api`.

Source of the transport rules: the Streamable HTTP section of the MCP specification's Transports page, revision 2025-11-25, fetched on 2026-11-27 from `https://modelcontextprotocol.io/specification/2025-11-25/basic/transports`. FormCite's protocol handler speaks revisions 2025-11-25 and 2025-06-18. The newer revision 2026-07-28 removes the `initialize` handshake and changes the request headers; FormCite does not speak it and refuses it with 400.

### The token

No token, no answer. Every request, a GET included, needs a FormCite service token in the `Authorization` header:

```
Authorization: Bearer fc_...
```

A person at the terminal makes a read token with `./formcite cli service issue HOST`. The token is printed once. A token that may write is approved only in the window's Connections view, after an app asks through pairing. Since 0.17.0 the engine also writes a fresh agent key at each start to `agent-key` in its data folder, readable only by you, and keeps only its digest; it reaches `/mcp` and nothing else, and `./formcite mcp --allow-write` reads it to send changes to the engine.

A read token lists and calls the read-only tools. A write token, or the agent key, also lists the tools that change the library, and each call to one is asked about in the window first (see `docs/MCP.md`). Each tool in `tools/list` carries `annotations.readOnlyHint`: `true` for a tool that only reads, `false` for one that writes.

A missing, unknown or revoked token answers 403 with a plain sentence in `{"detail": ...}`. FormCite answers 403 and not 401 bc 401 in the MCP authorisation guidance comes with a challenge that sends a client to look for an OAuth authorisation server, and FormCite has none: its tokens come from a person's approval on this computer.

### A walk with curl

```
T=fc_your_token
U=http://127.0.0.1:8330/mcp
H='Accept: application/json, text/event-stream'

curl -s -X POST $U -H "Authorization: Bearer $T" -H "$H" -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"curl","version":"1"}}}'

curl -s -X POST $U -H "Authorization: Bearer $T" -H "$H" -H 'Content-Type: application/json' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","method":"notifications/initialized"}'

curl -s -X POST $U -H "Authorization: Bearer $T" -H "$H" -H 'Content-Type: application/json' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/list"}'

curl -s -X POST $U -H "Authorization: Bearer $T" -H "$H" -H 'Content-Type: application/json' \
  -H 'MCP-Protocol-Version: 2025-11-25' \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"search","arguments":{"text":"transport"}}}'
```

`initialize` answers the protocol version, the `tools` capability and the server's name. The notification answers 202 with no body. `tools/list` answers the tools the token may use. `tools/call` answers the tool's `content`, with `isError: true` and a plain sentence when the call could not be done.

### The rules this endpoint keeps

- `POST /mcp` takes one JSON-RPC message per request and answers `application/json`. A request gets its response; a notification, or a response sent by the client, gets 202 with no body. A JSON array is refused with 400: revision 2025-11-25 allows one message per POST and no batches.
- A body that is not JSON answers 400 with the JSON-RPC parse error (-32700). A body that is JSON but not a JSON-RPC 2.0 message answers 400 with -32600.
- The `MCP-Protocol-Version` header must name 2025-11-25 or 2025-06-18. `initialize` may come without it. Any other message without it is read as 2025-03-26, as the specification says, and refused with 400 like any version FormCite does not speak.
- An `Origin` header that is not on this computer is refused with 403, as the specification asks, to stop DNS rebinding. A request with no `Origin` (curl, an agent) passes this check.
- An `Accept` header that allows neither `application/json` nor a wildcard answers 406.
- A body larger than 1 MiB answers 413. A call that runs longer than 30 seconds answers the JSON-RPC error -32603 with a plain sentence.

### A client config

For a client whose settings take the address and headers of a Streamable HTTP server, in the common `mcpServers` JSON shape:

```json
{
  "mcpServers": {
    "formcite": {
      "type": "http",
      "url": "http://127.0.0.1:8330/mcp",
      "headers": { "Authorization": "Bearer fc_your_token" }
    }
  }
}
```

Read your client's own documentation for the exact file and field names.

### What is not offered

- No event stream: every answer is one JSON object. `GET /mcp` answers 405 with `Allow: POST`, which the specification gives a server that offers no stream.
- No sessions: no `MCP-Session-Id` is issued, one sent is ignored, and `DELETE /mcp` answers 405, which the specification allows a server that does not let clients end sessions.
- No requests from the server to the client: no sampling, elicitation or roots, and no notifications.
- No batches and no resumable streams.
