# TAI Vision for Microsoft 365 Copilot

A declarative agent that connects Microsoft 365 Copilot to the Treedis MCP
server (`https://treedis.com/mcp`). It has the same four skills as the Claude
plugin (`treedis/tai-claude-plugin`).

## Status (2026-12-17): installs and signs in, but Copilot runs no tools

Tested with 1.0.2 in Copilot Chat, in a tenant without a paid Copilot licence:

- Works: upload, install, the Treedis sign-in, and the token exchange.
- Does not work: Copilot picks a tool, but no `tools/call` request reaches the
  Treedis server. The answer says "the request failed" and gives no reason.
- A test agent with the public Microsoft Learn MCP server (no sign-in, no
  skills) fails in the same way, so the cause is not this package or the
  Treedis server. It looks like the open Microsoft bug
  [RemoteMCPServer runtime never calls the MCP server](https://github.com/OfficeDev/microsoft-365-agents-toolkit/issues/16643).
  The reporter there has a paid Copilot licence.

## Set up the sign-in (once)

1. `client.json` must be public at the exact URL in its `client_id`, with no
   redirect. The Treedis server reads it to accept Copilot as a client.
2. In the Teams developer portal (https://dev.teams.microsoft.com/tools), open
   **OAuth client registration** and make a new registration:

| Field | Value |
| --- | --- |
| Registration name | TAI Vision |
| Base URL | `https://treedis.com/mcp` |
| Restrict usage by org | My organization only (test) |
| Restrict usage by app | Any Teams app |
| Client ID | `https://raw.githubusercontent.com/treedis/tai-copilot-agent/main/client.json` |
| Client secret | `no-secret-pkce-only`. Filler text, not a secret: the portal wants 10 characters or more, Treedis uses PKCE and ignores it |
| Authorization endpoint | `https://treedis.com/admin/oauth/authorize?resource=https%3A%2F%2Ftreedis.com%2Fmcp` |
| Token endpoint | `https://api-cw.treedis.com/v1/api/oauth2/token` |
| Refresh endpoint | `https://api-cw.treedis.com/v1/api/oauth2/token` |
| Scope | `read:cw write:cw` |
| PKCE | On |

The `resource` value is in the authorization endpoint because the Treedis
consent page refuses a request without it, and the Microsoft pages do not say
that Copilot sends it.

## Package rules of the portal

- The app `version` must not start with 0.
- `agent_skills` folders have no leading `./`. The Microsoft docs show one, but
  the portal then does not find `SKILL.md`.
- Each function in `plugin.json` needs a description. The build adds it.

## The tool list

The package holds a fixed list of the 24 tools that the skills use. The names
are in `appPackage/plugin.json`. The build reads the descriptions and inputs
from the private `treedis/cw` repo and writes `mcp-tools.json` into the package
only, never into git. It keeps only simple JSON Schema words in the inputs; the
Treedis server still checks the full rules. After a tool changes in production,
build again and upload a higher version.

This is not proven to be necessary: no tool call has worked yet, with this list
or with the live list of the server.

## Build and test

1. `scripts/package.sh <auth config ID from the portal> [cw branch on prod]`
   makes `build/tai-copilot.zip`. It needs `gh` with read access to `treedis/cw`.
2. In https://dev.teams.microsoft.com/apps choose **Upload app**, then
   **Override** when the app exists.
3. Remove the old copy in Copilot (**Plugins > TAI Vision > Uninstall**). Teams
   does not replace an installed copy.
4. Choose **Preview in Teams > Add** and wait for "Added successfully". The
   Teams setup policy of the user must allow custom app upload. The new copy
   gets a new address in Copilot, so open it from the Plugins page.
5. Ask "Check the setup". Send `-developer on` first to see the app version and
   the tools that ran.

The person who signs in must be Treedis staff and a member of a Workspace that
has MCP on.
