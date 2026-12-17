# TAI Vision for Microsoft 365 Copilot

A declarative agent that connects Microsoft 365 Copilot to the Treedis MCP
server (`https://treedis.com/mcp`). It has the same four skills as the Claude
plugin (`treedis/tai-claude-plugin`).

## Status (2026-12-17): works, with a Microsoft 365 Copilot licence

Tested with 1.0.3 in Copilot Chat:

- Works: install, the Treedis sign-in, and real data from Treedis tools. Tested
  with a personal copy and with a copy that is shared by link.
- Each user needs a Microsoft 365 Copilot licence. Without it, Copilot picks a
  tool but sends no `tools/call` request, and the answer only says "the request
  failed". A new licence took about 10 minutes to reach Copilot.
- Does not work yet: the copy that was added in the Microsoft 365 admin center
  for the organization. After **Allow** it asks **Allow** again. Others report
  a similar problem with organization apps:
  [issue 16643](https://github.com/OfficeDev/microsoft-365-agents-toolkit/issues/16643).
  Use the shared copy until then.

On the first use, Copilot can say "Something went wrong" after **Allow**. Choose
**Try again**; then the Treedis sign-in shows.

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
- Each function in `treedis-action.json` needs a description. The build adds it.

## The tool list

The package holds a fixed list of the 24 tools that the skills use. The names
are in `appPackage/treedis-action.json`. The build reads the descriptions and inputs
from the private `treedis/cw` repo and writes `mcp-tools.json` into the package
only, never into git. It keeps only simple JSON Schema words in the inputs; the
Treedis server still checks the full rules. After a tool changes in production,
build again and upload a higher version.

The live list of the server was not tested with a licence.

## Build and test

1. `scripts/package.sh <auth config ID from the portal> [cw branch on prod]`
   makes `build/tai-copilot.zip`. It needs `gh` with read access to `treedis/cw`.
2. Install it with the Microsoft 365 Agents Toolkit CLI
   (`npm install @microsoft/m365agentstoolkit-cli`, then `atk auth login m365`):
   - For you only:
     `atk install --file-path build/tai-copilot.zip --scope Personal`
   - To share by link:
     `atk install --file-path build/tai-copilot.zip --scope Shared`, then
     `atk share --scope tenant` to open the link to the organization.
3. Open the new copy from the Plugins page in Copilot and ask "Check the setup".

Do not name a file in the package root `plugin.json`. The install then fails,
because Microsoft reads that name as a different package format.

The person who signs in must be Treedis staff and a member of a Workspace that
has MCP on.
