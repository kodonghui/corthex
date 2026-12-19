# API (`api`)

| Slot | This stage |
| --- | --- |
| Inputs | Service handoffs or their skip decision, the service and worker inventory, the functional spec (SPEC), the schema (TBL), and wireframe/screen specification draft (SCR) when screens exist |
| Outputs | OpenAPI (default `api/openapi.yaml`), with separate internal contracts and `jobs.md` in the configured source folder when needed, with API IDs, owning and linked SPEC IDs, operation kinds, request and response examples, and the project error catalog. Generate a mock server, one page per operation, and the error-code list from that contract. |
| Human view | On a project on NEXUS, the NEXUS operation list is the default. Use the generated pages and error-code list in the chosen document view and a contract viewer such as Swagger UI for trying calls. For a new or adopted Notion view, use one database for client operations, server-to-server operations and jobs. Give each trace ID one row. |
| Sync | OpenAPI defines HTTP operations and `jobs.md` defines jobs. Update the relevant sources first, regenerate the HTTP pages and error list, reconcile the job rows, then change the code. Build the mock server and response cases from the same revision and check the backend against it. |
| Human checkpoints | Contract review before implementation, response by response, and every breaking change |
| Trace IDs | API-001… for client operations, IAPI-001… for server operations and JOB-001… for job definitions. Keep response references such as `API-001#401` and `IAPI-001#503` distinct from job runs. |

## Steps

1. Use OpenAPI 3.1 unless the project's generators and tools already support a newer version. Inventory each caller, provider, worker and trigger against the service handoffs and the product's actual boundaries. When service flow was skipped, derive the inventory from requirements, the spec and the service list. Give each server-to-server HTTP operation, including a 202 request, an IAPI ID and the same ownership, security, examples and error checks as a client operation. In `x-corthex` add `caller`, `provider` and `startedBy`. For delayed work, write one JOB row with the SPEC IDs it runs, the starter, worker, input, result, retry limit, idempotency rule and terminal failure. Describe other synchronous interfaces and their SPEC, trigger and source in prose for review. Record delayed work as a job regardless of transport. Put internal metadata in an operation under `paths` in its service's OpenAPI document. Keep separate documents for services with the same path. In a configured API source folder, keep only authoritative files such as `public.yaml`, `stock.internal.yaml` and `jobs.md`. Agree on source paths and update tool settings and links together before moving a source. Keep internal addresses out of the public contract.
2. Write one operation per behaviour the screens or clients need, with an `operationId` for code and an `x-corthex` extension for the trace IDs. Use the standard methods (get, list, create, update, delete) where a behaviour maps cleanly to one. A state change governed by transition rules, such as approve, cancel or retry, gets an operation of its own, such as `POST /orders/{id}/cancel`, rather than an update that sets the state field, so that the contract lists the states it is allowed from and the 409 for the others. Record `x-corthex.kind` as `create`, `read`, `update`, `delete` or `transition` by effect. Use `read` for a list. Compare entity effects with the spec before API approval, even if integration is skipped. If a person must start the work, give that action its own request operation. Define the ready state, the action it enables and the response to a premature request. Approval and preparation alone must never start that action.
3. Define request and response schemas from the schema (stage `erd`) and the glossary. Give each field the limits of the column it fills: length, range, format and allowed values (`maxLength`, `minimum`, `maximum`, `pattern`, `enum`). Contract tests try only the limits the contract states.
4. Define the error shape and the error codes once for the whole API (see Errors below), and the security rule of each operation.
5. Decide where errors end and successes begin, and record each decision (DEC): for example, whether a request that changes nothing succeeds, whether an ID that does not exist gets 404 and an ID in the wrong format 400, and whether a reached limit is an error or a success with a notice. Until a decision closes it, mark an open question, such as a token lifetime, with `Open:` in the description it concerns.
6. Write each operation's responses before any code, from the table below. Give every response at least one named example using the shared case name; the mock server, the front end and the tests use them.
7. Compare with the previous contract and list breaking changes: removed operations, fields, responses or error codes, changed types, new required inputs, changed meanings.
8. Generate and review the API pages and error-code list from the same OpenAPI revision. Publish to the chosen human view using the procedure below.
9. Give integration the reviewed contract, named response examples, generated pages and error-code list, mock server and compatibility results. Integration freezes the handoff and QA drafts.

## Requests and background jobs

A synchronous API returns the result of the requested action in the response. An asynchronous request is an HTTP operation that returns 202 Accepted while work is pending. A background job (JOB) is the work a queue listener, worker or scheduled method performs separately. It has no HTTP endpoint of its own. Never call a job an API.

List jobs alongside API operations so reviewers can trace the work to its execution, outcome and failure handling.

A job ID in a 202 response (`jobId` by default) identifies one run. A JOB trace ID identifies the definition across runs. Keep the status lookup as an HTTP operation. Use `also` only for behaviours completed in the same request. Trace later work through the job's `SPEC` cell and the behaviour's `job` role. When both 200 and 202 are possible, keep one row tagged Asynchronous request and describe the immediate-result condition in `x-corthex.notes`. Preserve the documented responses.

Write one or more comma-separated SPEC IDs in `SPEC`. In `Started by` (job) or `startedBy` (IAPI), record every direct starter. Use API, IAPI or JOB IDs, comma-separated in a job row or an array in OpenAPI, or name the actual `event: <name>` or `schedule: <expression>`. For a new schedule, use five cron fields in the project's stated time zone. Quote a YAML scalar containing a colon. Exclude self references. Use distinct service aliases for `caller` and `provider`.

1. Nest each job under the client API that delegates it with a 202 response. Use an actual sub-item row in the same database. Put at most one ID from `Started by` in `Parent` and preserve the direct trigger when a queue delivers the work. Parallel jobs share a parent.
2. When several client requests delegate the same job, keep one job row. Put the request that first starts it in the normal flow in `Parent`. Keep every caller in `Started by` and show them in Callers and triggers. Resolve an unclear choice in review and never infer a parent from list order.
3. When a job's completion starts another job, put the immediate predecessor in `Parent`. Give each successive job its own row and assignee, including after a top-level job.
4. Leave `Parent` empty for independent schedules and events, and give the top-level job its Background job (JOB) tag. Leave it empty when the only starters are synchronous APIs or IAPIs, even if an IAPI returns 202. Show those starters in Callers and triggers.
5. If a person must start the work, model the button or other explicit action as a separate request after readiness.
6. Publish client operations, server-to-server operations and jobs in one database for the WBS timeline. Use the processing and service tags in the publication procedure below.
7. Leave Method, Path and Contract status empty on every job. Call it a job.
8. Keep every API and IAPI at the top level. Use the parent rules for jobs only. Record each called IAPI ID or external service alias in the caller's Called APIs and external services field.

Keep `Started by` on every job. In the job tables below, `Parent` comes immediately after it; a job source without the `Parent` column (11 columns) remains readable. When adopting the hierarchy, add the column and review each direct starter before selecting a parent. Leave an unresolved choice for review and preserve the existing view until it is settled.

## Responses

Every operation accounts for each response in this table: it lists the response, or names it under `x-corthex.omit` with the reason the operation cannot return it.

| Response | Needed when |
| --- | --- |
| 200, 201 or 204 | A synchronous operation succeeds (or another specific 2xx that the contract defines) |
| 202 | An asynchronous request accepts work for later processing. Include the job ID and the job status lookup URL in the JSON schema and named example. Define the status lookup as a normal operation and the completion notification under this operation's `callbacks`. |
| 400 or 422 | The server can reject the input. The project picks one of the two for validation errors and uses it in every operation |
| 401 | The operation needs a signed-in caller |
| 403 | Callers differ in what they may see or do |
| 404 | The path names a resource by ID |
| 409 | The request can clash with the current state, such as a duplicate or an outdated version |
| `default` | Always, for any other error, with the error shape |

Add 429 where the project limits request rates, and any other code a SPEC row needs. An operation that calls an AI model also lists what the caller gets when the model fails, is too slow, the server has no key for it or a usage limit is reached, each with an error code of its own, such as 503 `ai_unavailable` or 429 `ai_limit_reached`, as the AI call entry in the functional spec (stage `functional-spec`) says. When the server's check before a write tool fails, such as on identity, ownership or evidence, the operation lists that response too, such as 403 or 409 with an error code of its own, and nothing is written.

## Errors

Every error response has one shape. By default it is Problem Details (RFC 9457), sent as `application/problem+json`, with the members `type`, `title`, `status`, `detail` and `instance` and two more: `code`, the error code, and `traceId`, the ID the server writes to its log for the request. `status` is always the HTTP status of the response. Framework defaults do not necessarily use this shape. Adapt validation errors, routing errors such as 404 and 405, application errors and unexpected 500s at their appropriate boundaries; preserve required headers such as `Allow`. Test the actual response status, media type, schema, code and trace ID. A stream needs its own error/end protocol once headers have been sent.

If the project chooses a different error JSON format, record the decision (DEC) and follow that format. Define the schema and embedded examples under its response media type. If its status or code fields differ, map their top-level property names in `components.x-corthex.errorFields.status` and `.code`. The generator renders the representative JSON from the contract's example with its declared media type. The table always uses HTTP, business code, message and condition.

The error codes are listed once, under `components.x-corthex.errors`. Use the business code as the key and record `status` (numeric HTTP status), `meaning` (the general condition), `message` (the user-facing message) and `client` (the client action). Document each error a particular operation can return with an embedded named example containing the concrete `status` and `code`, including shared errors and the `default` case. When the condition is specific to the operation, put it in that example's `description`. The generator uses the catalog's `meaning` when the example has no description or summary. The `code` member allows only the registered codes. The back end returns those codes, integration uses their messages in the screen specification, and QA expects them in test cases.

Once the backend exists, run `api-pages.py` with `--error-enum` in its contract CI. Export the actual backend `ErrorCode` members at runtime as a UTF-8 JSON array of `{ "code": "business_code", "status": 409, "message": "…" }` objects, using the same public code, HTTP mapping and message the response handler uses. The check exits nonzero on missing or extra codes, duplicate enum entries, HTTP mismatches or message mismatches. Use a test command that imports the real enum or its production response mapping. An export copied from OpenAPI would compare the contract with itself. Before the backend exists, run the generation and record the enum comparison as pending for development.

Validation diagnostics expose only approved field locations and safe codes: omit submitted values, arbitrary field names, exception context, secrets and internal messages. Map provider SDK exceptions to application errors inside the provider adapter, with specific subclasses before their base class; the HTTP renderer consumes application errors. Do not turn an upstream provider rate limit into the product's user quota error without the contract saying so. Log safe codes and trace IDs, not raw SDK exceptions or request/response dumps.

## Generated API pages

Set `x-corthex.id`, `scope`, `status` and `kind` on each operation. Give `spec` the single SPEC ID of the owning caller as a string. Put other behaviours executed in the same request in `also`, a list of distinct SPEC IDs excluding the owner. An empty `also` may be omitted. Only `team: true` requires an owner at contract approval. Without an owner, keep all related SPEC IDs in a nonempty `spec` list and omit `also`. Never infer ownership from list order. If the caller is ambiguous, mark the description `Open:` and record a decision (DEC) before assigning ownership. Keep independent consumers in their screen and case links. Verify each delegated call there at API review even if integration is skipped. Use OpenAPI `security` for authentication and scopes and `x-corthex.permissions` for any additional role or ownership rule. Put implementation rules in `x-corthex.notes` as short bullets and use embedded examples with safe values. For 202, put the callback retry rule in `x-corthex.async.retry`. By default the job ID and lookup URL fields are `jobId` and `statusUrl`. Set `x-corthex.async.jobIdField` and `statusUrlField` if the contract uses different top-level field names. `x-corthex.status` describes the contract revision only. Keep implementation progress in the WBS source.

For completion callbacks, accept a destination ID scoped to the caller and look up its approved HTTPS endpoint on the server. Build the callback from the approved record. Validate the resolved connection address on every delivery and retry, allow only approved public destinations, and disable redirects.

Run [api-pages.py](../scripts/api-pages.py) from the skill directory installed by the host. Give it the OpenAPI document in JSON serialization. For the default YAML source, serialize that same revision to JSON with the project's local OpenAPI or YAML tool. Keep YAML as the only maintained copy. The script resolves local references. Bundle external references locally first and embed example values in the contract so generation can run offline. Use the profile's language (`--language ko` for Korean labels, `en` for English). Author the operation text and examples in OpenAPI in the project's language.

```bash
python3 '<absolute corthex-contract skill directory>/scripts/api-pages.py' openapi.json --project .corthex/project.json --language ko
```

For example, with the Go `yq` v4 already installed, export the YAML document with `yq -o=json '.' api/openapi.yaml > openapi.json` into a temporary working directory or use the exact output path there. The script also accepts `-` in place of the JSON path for a UTF-8 JSON stream. In backend CI, add `--error-enum` with the path to the export produced by the backend test command. A nonzero result blocks publication and contract CI. Keep the JSON serialization and generated output in temporary files when the project has no designated artifact folder.

For team publication, pass the path to the project settings with `--project`. An operation with a SPEC list and no owner then shows “Owning SPEC · decision needed”. Generate the draft for discussion. Check ownership at the API checkpoint. The flag only changes the display and is optional for contract CI.

Run the generator once per OpenAPI document. Before publication, compare the resulting lists across documents by operation ID and business code. Stop publication on a duplicate operation ID or conflicting error entries. Resolve the source conflict and regenerate the affected lists. Keep internal pages within the agreed audience.

Generate Tags from the documented responses. Use Asynchronous request if 202 is present and Synchronous API otherwise. Append Server-to-server API for operations with distinct caller and provider aliases. Before publication, check that the registered kind and aliases agree. Correct mismatches in the source and regenerate the draft. Publish all reviewed HTTP operations and `jobs.md` rows in one database for the approved internal audience. Publish matching shared error entries once. Keep jobs out of OpenAPI paths, the HTTP generator and the error-code catalog.

The generator checks that the owning SPEC ID and each `also` ID have the trace ID form, and that the `also` IDs are distinct and do not repeat the owner. A `spec` list must be nonempty, with no blank entry and no `also`. Verify lists, project prefixes and active definitions in the hub or source.

The output contains `operations`, sorted by API ID, and `error_codes`, sorted by business code. Each operation has `properties` and a `content` field containing Notion-flavored Markdown. A row's page body starts with a gray summary of method and path, permissions, scope, operation kind when present, owning and linked SPEC IDs and contract status. Show the related IDs together when ownership is unspecified. For a team, show the pending owner decision too. It continues with the request headers and JSON example, Parameters table (field, location, type, required, description), success response, error table (HTTP, business code, message, condition), one representative JSON error and a line saying the remaining errors share its format, then notes and implementation rules. A field is conditionally required if its containing body or object is optional, or if it is required only in a labeled schema alternative. A 202 page shows the acceptance response in place of the success examples and lists the completion callback and retry rule in its notes. All other responses stay in the OpenAPI contract and its integration cases. Use noun headings and bullets. Keep examples and rules in the relevant section without introductory callouts. Show the actual media type for non-JSON responses and indicate when there is no body. For multiple examples the page shows the first embedded request example and first example per applicable success response. Every distinct error case from the embedded JSON examples gets a row in the error table.

### Notion publication

- Follow the entry skill's Notion database-first procedure. Put the API database at the top of its stage page. Match each API, IAPI or JOB by its exact `ID`. In a new view show ID, Name, Tags, Method, Path, Contract status and Errors in that order. Set the view order independently of the generated JSON property order. Sort by ID within each level and omit the number property. Keep permissions, scope, Specification IDs, Owning SPEC ID and Linked SPEC IDs in the full schema. Match the Owning SPEC ID and Linked SPEC IDs text properties by their actual names and keep existing views intact. Use the database's actual property names and preserve the order and visibility of existing columns.
- Use a multi-select for Tags. Copy the generated HTTP tags and assign Background job (JOB) to every job, including top-level jobs. Preserve team tags when replacing the managed choices. Pass the resulting string array as the property value in Notion MCP page writes. Map it to the multi-select format of any other writer. Leave Method, Path, Contract status and Errors empty on job rows. Map the job's `Status` to `Lifecycle`. Describe terminal failure in the job details.
- Write or match every row before linking parents. Resolve each `Parent` ID to its saved row in the same data source and use the actual sub-item relation. Show every starter in Callers and triggers. Keep each job's details on its own row.
- In Korean views use `동기 API`, `비동기 요청`, `서버 간 API` and `비동기 작업(JOB)` for the four tags. Label the two text fields `부르는 곳·시작 계기` (Callers and triggers) and `부르는 API·외부 서비스` (Called APIs and external services).
- Add the `Errors` (`오류`) **text** property. For HTTP rows, copy the generated property as one multiline value. Each line is `HTTP number: condition`. The property excludes 400, 401, 403 and 500, while the page's error table keeps every documented error. Keep the property empty when all errors are common.
- Put the project-wide Error codes (`오류 코드`) database first on its own page, alongside the API stage page. Use Business code (title and stable key), HTTP (number), Message (text) and Common (checkbox). The common flag is true for 400, 401, 403 and 500. Use one generated `error_codes` entry per code. Link the database from the API page's Rules outline.
- For HTTP rows map the generated `properties` to the saved write keys and apply the tag merge above before writing the values and page `content`. For JOB rows use `jobs.md`. Preserve TASK links, owner displays, dates and unrelated blocks. Reconcile tags and parents against the source after each refresh. The generated Common checkbox uses Notion MCP's `__YES__` and `__NO__` values. Map property names to the write keys returned by the data source, such as `userDefined:ID` for `ID`. On an existing operation page, replace the generated section from the latest contract and preserve unrelated blocks. Before writing, verify the contract field mapping by its saved property ID, including older pages where it was called Status or 상태. Preserve TASK relations, assignees, rollups and implementation fields. If the old status column mixes meanings, reconcile it with the team before writing. Compare with the previous publication and apply the entry skill's revision marks next to the changed values and on changed rows. Keep removed API, IAPI and JOB IDs and their removal dates. Review active children before retiring a parent. Keep only the short review outline below the API database.
- Read back the database, rows and changed page bodies. Check the combined database with `notion-check.py` against all operation and job IDs, including retained history. Include `api_trace` evidence for the adopted view. Check error codes separately by business code. Read back the triggers, outgoing calls and the empty Errors property on each job. Spot-check the saved gray summary, section order, multiline Errors property and full error table for operations. If the chosen view cannot accept the generated pages or the saved result is unverified, give the generated output to the reviewer and record what remains to publish or verify.

Apply the combined view to new projects and teams that agree to adopt it. Keep the saved property mappings and views of existing separate databases until their IDs, links, permissions, properties and latest published values have been reconciled. Filters do not control access. When the required audiences differ, agree on the internal view's access before publishing. After a partial write, read the current rows by key and fill in missing rows and relations. Keep existing history and manual edits.

## Mock server and contract tests

These tools read the contract file in the repository. The ones named here are suggestions; the project may use others that do the same.

- **Mock server**, so the front end and QA can start before the back end: for example Prism, `prism mock api/openapi.yaml`. A request gets the success response. The header `Prefer: code=401` returns the 401 response, and `Prefer: code=422, example=card-declined` one named example of the 422 response. A request without credentials or with invalid input gets the documented 401 or validation response with its first example, so put a general example first.
- **Contract tests**, run in stage `development` against a development or staging server, never production: for example Schemathesis, `schemathesis run api/openapi.yaml --url <server>`. It generates requests from the contract and fails on status codes the contract does not list, responses that break their schema, invalid input or missing credentials the server accepts, and server errors. A mock server passes most of these checks by design, so only a real server proves the contract.
- **Traffic check**, between the front end and a real server: `prism proxy api/openapi.yaml <server>` reports requests and responses that break the contract.

## Kinds of cases

Functional spec, integration and QA use the same kinds. For each kind that applies to an operation, the contract lists:

| Kind | What the contract lists |
| --- | --- |
| Access | The security of the operation, 401, and 403 or a 404 that hides another user's item |
| Input | 400 or 422, and the limits of each field |
| Target | 404, and 400 for an ID in the wrong format where the project decides so |
| State changes | 409, with an error code for each reason a change is refused |
| Repeats | How a repeated request is recognized, such as by an idempotency key, and what it gets back |
| Concurrency | 409 for a change based on an outdated version |
| Limits | 429, and the error codes of use and cost limits |
| Outside services | 502, 503 or 504, or the fallback response the spec decides |
| Data exposure | Response schemas that hold only what the screens and clients need |
| Empty and streamed answers | 204 and empty lists, and for a stream its events and how it ends |
| Screen states | Nothing more; integration links each OpenAPI response to its shared case name and screen state in the original functional spec |
| AI answers | The responses of the AI call entry, such as `ai_unavailable` or `ai_limit_reached`, and the response to a failed check before a write tool |

## Checks

- Every HTTP operation has an API or IAPI ID, a method, a path and at least one active SPEC. At the API checkpoint, `team: true` requires exactly one owning SPEC and no open ownership decision per operation. The owner answers for the contract, error cases and contract tests.
- For each server behaviour, verify its own or enclosing operation, the job running it or a documented non-HTTP handoff. Match `job` to the job's `SPEC` cell both ways. Trace each handoff and trigger to its contract and each contract back to its starter. Check each parent against the direct trigger. Reject a missing required parent, multiple parents, inactive or ineligible targets, self-links, cycles and nested HTTP rows. Verify that shared jobs appear once and all callers remain visible. Review each job's worker, input, result, retry limit, idempotency rule and terminal failure with its tests. Verify the operations' kinds, ownership, service boundaries and failure cases against the inventory. Resolve uncovered services before approval. Match `calls` to `spec` and `runs-in` to `also` in both directions. For a flat list compare membership only. Resolve pending links and explain CRUD differences before the contract passes.
- No update operation sets a state field governed by transition rules directly; each such transition has its own operation.
- Every operation accounts for each response in the table, and every response has an example that matches its schema; at integration every response is linked to a named case in the final functional spec, with no invented status codes.
- Every kind of case that applies to an operation has its responses.
- Every error response uses the error shape, and every error code in an example is in the list with the same status.
- The generated pages and error-code list use the reviewed OpenAPI revision. Every 202 example includes the job ID and status lookup URL. The operation has a completion callback and retry rule.
- Once the backend exists, the export of its actual `ErrorCode` enum passes the drift check.
- Every request field has the limits of its column.
- Security is defined for every operation, and every operation that needs a signed-in caller has a 401 response.
- The contract loads in the mock server and in the contract test tool.
- List the screens and clients affected by a breaking change and get the user's decision before making the change.

## Output template

```yaml
openapi: 3.1.0
info:
  title: Orders API
  version: 1.0.0
paths:
  /orders:
    post:
      operationId: createOrder
      summary: Order creation
      x-corthex:
        id: API-001
        spec: SPEC-001
        also: []
        kind: create
        permissions: Signed-in customer
        scope: The customer's own cart
        status: Draft
        notes:
          - Reuse the order ID when a request with the same retry key succeeds again.
        omit:
          "202": the operation completes before it responds
          "400": this API uses 422 for validation errors
          "403": every signed-in customer may order
          "404": the path names no resource
          "409": a retry with the same key returns the original result
      security:
        - bearerAuth: []
      parameters:
        - name: Idempotency-Key
          in: header
          required: true
          schema: {type: string}
          example: order-demo
          description: Key reused when retrying the same order.
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/NewOrder"
            examples:
              order:
                value: {items: [{sku: item_demo, quantity: 1}]}
      responses:
        "201":
          description: Order created
          content:
            application/json:
              schema:
                $ref: "#/components/schemas/Order"
              examples:
                created:
                  value: {id: ord_1, status: paid}
        "401":
          description: Not signed in
          content:
            application/problem+json:
              schema:
                $ref: "#/components/schemas/Problem"
              examples:
                no-token:
                  value: {title: Sign in to continue, status: 401, code: unauthenticated, traceId: trace_demo_1}
        "422":
          description: Order rejected
          content:
            application/problem+json:
              schema:
                $ref: "#/components/schemas/Problem"
              examples:
                empty-cart:
                  description: The cart is empty.
                  value: {title: Check your cart, status: 422, code: invalid_order, traceId: trace_demo_2}
                card-declined:
                  value: {title: Your card was declined. Try another card, status: 422, code: payment_failed, traceId: trace_demo_3}
        default:
          description: Unexpected error
          content:
            application/problem+json:
              schema:
                $ref: "#/components/schemas/Problem"
              examples:
                server-error:
                  value: {title: Something went wrong. Try again, status: 500, code: internal, traceId: trace_demo_4}
components:
  x-corthex:
    errors:
      unauthenticated: {status: 401, meaning: no valid sign-in, message: Sign in to continue, client: open sign-in and come back}
      forbidden: {status: 403, meaning: the caller may not do this, message: You cannot open this, client: explain and link home}
      not_found: {status: 404, meaning: no such item, message: This no longer exists, client: link to the list}
      payment_failed: {status: 422, meaning: the card was declined, message: Your card was declined. Try another card, client: keep the form and show the message by the card}
      invalid_order: {status: 422, meaning: the order is not valid, message: Check your cart, client: show the message by the field it names}
      internal: {status: 500, meaning: an unexpected server error, message: Something went wrong. Try again, client: offer a retry and show the trace ID}
  securitySchemes:
    bearerAuth:
      type: http
      scheme: bearer
  schemas:
    NewOrder:
      type: object
      required: [items]
      properties:
        items:
          type: array
          minItems: 1
          maxItems: 50
          items:
            type: object
            required: [sku, quantity]
            properties:
              sku: {type: string, minLength: 1, maxLength: 64}  # the column order_items.sku is VARCHAR(64)
              quantity: {type: integer, minimum: 1, maximum: 99}
    Order:
      type: object
      required: [id, status]
      properties:
        id: {type: string}
        status: {type: string, enum: [unpaid, paid, cancelled]}
    Problem:
      type: object
      required: [title, status, code, traceId]
      properties:
        type: {type: string, format: uri-reference}
        title: {type: string}
        status: {type: integer}
        detail: {type: string}
        instance: {type: string, format: uri-reference}
        code: {type: string, enum: [unauthenticated, forbidden, not_found, payment_failed, invalid_order, internal]}
        traceId: {type: string}
```

The 202 operation pattern below uses the same project catalog and error shape. Add the status lookup operation and all applicable error responses in the project contract.

```yaml
paths:
  /order-reports:
    post:
      operationId: requestOrderReport
      summary: Order report request
      x-corthex:
        id: API-002
        spec: SPEC-002
        also: []
        kind: create
        scope: Orders of the signed-in customer
        status: Draft
        notes:
          - Look up the callback ID in the caller's approved destinations before creating the job.
          - Check the resolved HTTPS destination on every delivery and reject redirects.
        async:
          retry: Retry timed-out callbacks with the same job ID. Stop after three attempts.
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [callbackId]
              properties:
                callbackId: {type: string, description: ID of the caller's approved completion endpoint}
            examples:
              report-request:
                value: {callbackId: endpoint_demo}
      responses:
        "202":
          description: Report request accepted
          headers:
            Callback-Location:
              description: Approved endpoint resolved by the server from the caller's callback ID.
              schema: {type: string, format: uri}
              example: "https://example.invalid/report-complete"
          content:
            application/json:
              schema:
                type: object
                required: [jobId, statusUrl]
                properties:
                  jobId: {type: string}
                  statusUrl: {type: string, format: uri-reference}
              examples:
                accepted:
                  value: {jobId: job_demo, statusUrl: /order-reports/job_demo}
      callbacks:
        reportCompleted:
          '{$response.header.Callback-Location}':
            post:
              summary: Report completion notification
              requestBody:
                required: true
                content:
                  application/json:
                    schema:
                      type: object
                      required: [jobId, status]
                      properties:
                        jobId: {type: string}
                        status: {type: string, enum: [completed, failed]}
              responses:
                "204": {description: Notification accepted}
```

### Internal operations and jobs

Internal OpenAPI operation metadata:

```yaml
x-corthex:
  id: IAPI-201
  spec: SPEC-201
  also: [SPEC-202]
  kind: read
  caller: order-service
  provider: stock-service
  startedBy: API-101
  scope: Reserved stock for the requested order
  status: Draft
```

```markdown
| ID | Name | SPEC | Started by | Parent | Worker | Input | Result | Retry | Idempotency | Final failure | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JOB-301 | Send receipt | SPEC-301 | API-101 | | notice-worker | order key | delivery receipt | 3 attempts | order key and event version | failed-delivery queue | active |
```

The SPEC rows record `calls: API-101` (SPEC-101), `calls: IAPI-201` (SPEC-201), `runs-in: IAPI-201` (SPEC-202) and `job: JOB-301` (SPEC-301).

The synchronous order operation (API-101) starts JOB-301. The job stays at the top level and lists API-101 in Callers and triggers.

### Audio export example

Approval saves the decision. An hourly check in UTC marks approved recordings `READY_TO_EXPORT` after processing succeeds. Only then does the Export button appear. An early request returns 409. The button sends a separate request that returns 202 with a job ID and status URL. A retry after failure uses the same render job definition.

| ID | Name | SPEC | Started by | Parent | Worker | Input | Result | Retry | Idempotency | Final failure | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JOB-610 | Check readiness | SPEC-610 | schedule: 0 * * * * | | preparation-worker | approved recordings | ready state | 2 attempts | recording revision | hold for review | active |
| JOB-611 | Render audio | SPEC-611 | API-512, API-511 | API-511 | render-worker | export key | audio file | 3 attempts | export key | mark failed | active |
| JOB-612 | Verify audio | SPEC-612 | JOB-611 | JOB-611 | quality-worker | audio file | verified file | 2 attempts | file digest | quarantine file | active |
| JOB-613 | Index export | SPEC-613 | JOB-612 | JOB-612 | index-worker | verified file | indexed export | 3 attempts | export key | mark failed | active |

API-511 first requests the export. JOB-611 is its sub-item even though the retry request API-512 appears first in the caller list. JOB-612 starts when JOB-611 finishes. JOB-613 starts when JOB-612 finishes.
