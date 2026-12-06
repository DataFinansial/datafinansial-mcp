# Connection, access and recovery

The plugin uses the named `datafinansial` MCP server at `https://mcp.datafinansial.com/mcp`. A connected existing DataFinansial account is required for protected research tools. Let the host manage account linking and token refresh. Never request passwords, personal access tokens, refresh tokens or OAuth codes in chat, print credentials, or send them to other services.

OAuth discovery requests the provider's `email` identity scope. That scope does not itself authorize research. The server separately requires a signed `mcp:read` application permission bound to this MCP resource and the user's active connection/grant. Do not ask the provider for an unsupported custom `mcp:read` OAuth scope or describe an ordinary website/email-scoped token as sufficient. PAT clients retain their separate `mcp:read` scope checks.

Account entitlement and usage policy are server decisions shared with DataFinansial's website. Do not invent remaining units or monthly limits. If the server reports a promotion or unlimited allowance, explain that actual state. For an access denial, provide a neutral account link (`https://datafinansial.com/account`) and preserve useful partial results. Do not pitch an upgrade, add a surcharge, or initiate a digital-subscription checkout.

| Condition | Response |
| --- | --- |
| Expired, revoked, invalid or missing connection | Stop protected calls and use the platform's reconnect action. Continue independent explanation if useful. |
| Account entitlement or usage denial | State the returned access condition and account link. Do not repeatedly retry or substitute another credential. |
| Rate limit | Respect returned retry timing. Retry only a bounded transient failure; if still limited, keep partial results and explain the wait. |
| Invalid issuer, metric or period | Inspect accepted names/formats or suggestions, correct an unambiguous input once, and clarify remaining material ambiguity. |
| No published facts, missing report, old row extraction | State which coverage is absent. Use a returned source-page path where available without treating absence as zero. |
| Upstream/broker failure | Report a temporary retrieval failure and request ID if provided. Do not label it missing financial coverage or repeat an unchanged failure indefinitely. |
| Response-size cap | Use `meta.next_cursor` or explicitly returned `not_returned` IDs. Keep identical query/filter inputs with a cursor. |
| `invalid_cursor` after query or data changes | Restart the screen, directory or statement-row request without a cursor, preserving the intended inputs. Discard the old page sequence for completeness claims; deduplicate retained partial rows by issuer/report/row identity. Use the new returned cursor, and stop after a bounded restart if the data keeps changing. Do not alter, decode or repeatedly replay the rejected cursor. |

Use tool names discovered from the enabled plugin; hosts may namespace them. If the MCP dependency is unavailable, explain how to connect the DataFinansial plugin instead of silently replacing it with browser scraping or another plugin. Research requests authorize reads, not publishing, trading, account changes, notifications, or contacting others.
