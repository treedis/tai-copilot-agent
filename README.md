# TAI Vision for Microsoft 365 Copilot

A declarative agent that connects Microsoft 365 Copilot to the Treedis MCP
server (`https://treedis.com/mcp`). It has the same four skills as the Claude
plugin (`treedis/tai-claude-plugin`). Status: not tested in Copilot yet.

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

## Build and test

1. `scripts/package.sh <auth config ID from the portal>` makes
   `build/tai-copilot.zip`.
2. In Teams: **Apps > Manage your apps > Upload an app > Upload a custom app**.
   The tenant must allow custom app upload.
3. Open TAI Vision in https://m365.cloud.microsoft/chat and ask "Check the setup".

The person who signs in must be staff in a Treedis Workspace that has MCP on.
