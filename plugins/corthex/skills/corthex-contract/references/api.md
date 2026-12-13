# API (`api`)

| Slot | This stage |
| --- | --- |
| Inputs | The functional spec (SPEC), the schema (TBL), and wireframe/screen specification draft (SCR) when screens exist |
| Outputs | `openapi.yaml`, by default `api/openapi.yaml`: an OpenAPI contract in which each operation carries an API ID and the SPEC IDs it implements and lists every response it can return, each with an example, the API's error codes and the contract's mock server |
| Human view | On a project on NEXUS, by default NEXUS's list of the operations, with a contract viewer beside it; otherwise a contract viewer, by default Swagger UI, as set in `human` |
| Sync | Contract first: change the contract, then the code. The contract file is the source; a document generated from the code is for reference. The front end builds against a mock server made from the contract, contract tests check the back end against it, and test cases come from its responses. In a Notion view, create the inline database first. Keep each API operation and its response details together in one row, with only the review outline below the database. |
| Human checkpoints | Contract review before implementation, response by response, and every breaking change |
| Trace IDs | API-001…, with a response written as `API-001#401` |

## Steps

1. Use OpenAPI 3.1 unless the project's generators and tools already support a newer version.
2. Write one operation per behaviour the screens or clients need, with an `operationId` for code and an `x-corthex` extension for the trace IDs. Use the standard methods (get, list, create, update, delete) where a behaviour maps cleanly to one. A state change governed by transition rules, such as approve, cancel or retry, gets an operation of its own, such as `POST /orders/{id}/cancel`, rather than an update that sets the state field, so that the contract lists the states it is allowed from and the 409 for the others.
3. Define request and response schemas from the schema (stage `erd`) and the glossary. Give each field the limits of the column it fills: length, range, format and allowed values (`maxLength`, `minimum`, `maximum`, `pattern`, `enum`). Contract tests try only the limits the contract states.
4. Define the error shape and the error codes once for the whole API (see Errors below), and the security rule of each operation.
5. Decide where errors end and successes begin, and record each decision (DEC): for example, whether a request that changes nothing succeeds, whether an ID that does not exist gets 404 and an ID in the wrong format 400, and whether a reached limit is an error or a success with a notice. Until a decision closes it, mark an open question, such as a token lifetime, with `Open:` in the description it concerns.
6. Write each operation's responses before any code, from the table below. Give every response at least one named example using the shared case name; the mock server, the front end and the tests use them.
7. Compare with the previous contract and list breaking changes: removed operations, fields, responses or error codes, changed types, new required inputs, changed meanings.
8. Give integration the reviewed contract, named response examples, errors, mock server and compatibility results. The handoff and QA drafts are frozen at integration, not by API review alone.

## Responses

Every operation accounts for each response in this table: it lists the response, or names it under `x-corthex.omit` with the reason the operation cannot return it.

| Response | Needed when |
| --- | --- |
| 200, 201 or 204 | Always, for success |
| 400 or 422 | The server can reject the input. The project picks one of the two for validation errors and uses it in every operation |
| 401 | The operation needs a signed-in caller |
| 403 | Callers differ in what they may see or do |
| 404 | The path names a resource by ID |
| 409 | The request can clash with the current state, such as a duplicate or an outdated version |
| `default` | Always, for any other error, with the error shape |

Add 429 where the project limits request rates, and any other code a SPEC row needs. An operation that calls an AI model also lists what the caller gets when the model fails, is too slow, the server has no key for it or a usage limit is reached, each with an error code of its own, such as 503 `ai_unavailable` or 429 `ai_limit_reached`, as the AI call entry in the functional spec (stage `functional-spec`) says. When the server's check before a write tool fails, such as on identity, ownership or evidence, the operation lists that response too, such as 403 or 409 with an error code of its own, and nothing is written.

## Errors

Every error response has one shape. By default it is Problem Details (RFC 9457), sent as `application/problem+json`, with the members `type`, `title`, `status`, `detail` and `instance` and two more: `code`, the error code, and `traceId`, the ID the server writes to its log for the request. `status` is always the HTTP status of the response. Framework defaults do not necessarily use this shape. Adapt validation errors, routing errors such as 404 and 405, application errors and unexpected 500s at their appropriate boundaries; preserve required headers such as `Allow`. Test the actual response status, media type, schema, code and trace ID. A stream needs its own error/end protocol once headers have been sent.

The error codes are listed once, under `components.x-corthex.errors`: for each code, its HTTP status, what it means, the message the user sees and what the client does. The `code` member allows only these codes, so the contract tests fail when the server sends another one. The back end returns these codes, the completed screen specification shows their messages (integration), and test cases expect them (stage `qa`).

Validation diagnostics expose only approved field locations and safe codes: omit submitted values, arbitrary field names, exception context, secrets and internal messages. Map provider SDK exceptions to application errors inside the provider adapter, with specific subclasses before their base class; the HTTP renderer consumes application errors. Do not turn an upstream provider rate limit into the product's user quota error without the contract saying so. Log safe codes and trace IDs, not raw SDK exceptions or request/response dumps.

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

- Every operation has an API ID and at least one SPEC ID.
- Every SPEC row that needs the server has an operation.
- No update operation sets a state field governed by transition rules directly; each such transition has its own operation.
- Every operation accounts for each response in the table, and every response has an example that matches its schema; at integration every response is linked to a named case in the final functional spec, with no invented status codes.
- Every kind of case that applies to an operation has its responses.
- Every error response uses the error shape, and every error code in an example is in the list with the same status.
- Every request field has the limits of its column.
- Security is defined for every operation, and every operation that needs a signed-in caller has a 401 response.
- The contract loads in the mock server and in the contract test tool.
- Breaking changes are listed and decided by the user before they ship.

## Output template

```yaml
paths:
  /orders:
    post:
      operationId: createOrder
      x-corthex:
        id: API-001
        spec: [SPEC-001]
        omit:
          "403": every signed-in customer may order
          "404": the path names no resource
          "409": a new order cannot clash with an existing one
      security:
        - bearerAuth: []
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: "#/components/schemas/NewOrder"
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
                  value: {title: Sign in to order, status: 401, code: unauthenticated, traceId: 0af7651916cd43dd}
        "422":
          description: Order rejected
          content:
            application/problem+json:
              schema:
                $ref: "#/components/schemas/Problem"
              examples:
                empty-cart:
                  value: {title: The cart is empty, status: 422, code: invalid_order, traceId: 00f067aa0ba902b7}
                card-declined:
                  value: {title: The card was declined, status: 422, code: payment_failed, traceId: 4bf92f3577b34da6}
        default:
          description: Unexpected error
          content:
            application/problem+json:
              schema:
                $ref: "#/components/schemas/Problem"
              examples:
                server-error:
                  value: {title: Something went wrong, status: 500, code: internal, traceId: 53995c3f42cd8ad8}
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
