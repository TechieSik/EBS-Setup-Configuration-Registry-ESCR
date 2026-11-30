# EBS transport and identity service

## Separate the layers

The console calls the local registry API. A host agent may use SQLcl MCP to
connect to an existing approved Oracle database connection. An application-tier
connector or supported browser UI is a different route with separate identity,
capabilities and permissions. A browser session, MCP tool name or saved database
label is not proof of the other layers.

The registry does not implement a replacement EBS login, password manager,
Fusion OAuth client, PKCE callback or wallet enrollment flow. Keep secrets in
the approved connection/secret facility. Project records contain references and
expected identities, never reusable plaintext credentials.

## Target identity

Capture actual evidence for `db_name`, `instance_name`, `service_name`,
`session_user`, `current_schema` and `ebs_release`. Preserve `server_host` or
container evidence when collected; do not invent fields absent from the check.
Compare the actual result to the project's expected target before accepting
validation or execution evidence. Timestamp and identify the collection source.

`verification.identity` is a saved observation. Displaying it does not establish
a fresh live session. Receipt authors must supply actual host-observed identity
and timestamps; copying a reference profile is not independent validation.

## Effect classification

Classify the declared operation's behavior, not only its HTTP verb, filename or
SQL prefix. A SELECT invoking a side-effecting function can mutate state. A
read-semantic API action can use POST. A rollback rehearsal calls mutation APIs
even when its transaction is later rolled back; it is not a read-only preflight.

The initial read adapters use bounded task-specific queries. A configure route
must identify a supported API, concurrent program, FNDLOAD control/entity,
interface or reviewed manual action, together with its source and target
contract. Do not grant arbitrary SQL or shell execution through an action name.

## Installed capabilities and EBS context

Before relying on a package or program, inspect current metadata: object
validity, callable signature, intended public/support status, arguments and
relevant responsibility/request-group access. Database nullability alone does
not identify every mandatory business/API input.

When a supported API needs an EBS audit context, resolve the intended active EBS
user, application and responsibility from the current target. Initializing
`FND_GLOBAL` context is not independent proof of authorization or an instruction
to assign privileges. Preserve the approved context and operation scope.

For profile validation, separate stored values at their exact levels from
effective values in the relevant user/application/responsibility context.
Absent overrides and explicitly NULL values may have different meanings.

## Application-tier operations

Database metadata can establish an EBS setup object. It cannot prove that an
application-tier control file exists, is readable or belongs to the intended
environment. A FNDLOAD handoff must carry independently verified application
tier/environment evidence, the exact control file/entity and approved payload.
Use the approved connector; do not copy browser cookies or infer shell access
from a SQLcl connection.

## Failure boundary

Return transport failure separately from target mismatch, unsupported interface,
privilege failure, input/schema failure and business/API rejection. Once a
write may have been dispatched, retain an unknown outcome instead of retrying
automatically. A successful reconnection does not establish whether the first
operation committed.

## FSCR adaptation evidence

The source OAuth client binds tokens to a selected service context and prevents
off-origin forwarding. Its EBS analogue is exact connection/target/context
binding, not a renamed OAuth property file. Source Run Book transport distinguishes
read semantics from mutation and preserves indeterminate dispatched writes.
Source implementation-user SCIM role provisioning is not carried into EBS
responsibility or UMX assignment without a separate verified interface.
