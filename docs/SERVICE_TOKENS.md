# Service tokens

FormCite answers two kinds of caller. The FormCite window holds the window key it traded for the launch code, and may do anything. Another app on this computer (FormTxt, FormCel, form.md, FormSubstrate, FormPDF, FormAT) or a person's own agent holds a service token that the person approved, and may only use the routes under `/api/cite/v1/` and `/mcp`. No token, no answer: every method on those paths, GET included, asks for one.

One exception since 0.16.0: a token that may write may also make and fill collections through the window's own routes, because these are ordinary library writes like adding an item. Exactly `POST /api/library/collections`, `PATCH /api/library/collections/{id}` (rename or move) and `POST` or `DELETE /api/library/collections/{id}/items` take `Authorization: Bearer` with a write token in place of the window key, and each such write goes into the service log. A read token on them is refused with its usual sentence. Deleting a collection over HTTP, and every other write under `/api/library`, stays with the window; an agent deletes a collection only through the MCP tool `delete_collection`, which names the collection and is marked destructive so the agent's client asks the person.

## The model

- A token is `fc_` followed by 32 random bytes in URL-safe text, sent as `Authorization: Bearer fc_...`.
- A token has a scope: `read` or `write`. A write token may also read. Reading includes the text of the library's PDFs, but not the text of notes, and a read token never gets a file's path.
- A token is shown once, when it is made. FormCite keeps only its SHA-256 hash, with an id (`tok_...`), the host and name that asked, the scope, the time it was made, the time it was last used (updated at most once a minute) and a revoked flag. Hashes are compared in constant time.
- Tokens live in `service.json` in the FormCite data folder, beside `network.json`, not inside any one library, so a token keeps working when the person switches library. The file is written atomically (a temporary file, then a rename) under a lock file, `service.lock`, so the engine and the terminal can both change it. It is readable by its owner only.
- A refusal answers 403 with one plain sentence in `detail`:
  - no token: "This needs a FormCite service token, and none was sent."
  - unknown token: "This service token is not known to FormCite."
  - revoked token: "This service token was revoked by the person who uses FormCite."
  - read token on a write route: "This service token may only read, and this asks to write."

## Pairing, step by step

The engine port is in `engine.json` in the data folder; 8330 below is the default.

1. The app asks. `host` and `name` are 1 to 64 letters, digits, spaces, dots, dashes or underscores; `scope` is `read` (the default) or `write`.

   ```
   curl -s -X POST http://127.0.0.1:8330/api/cite/v1/pair \
     -H 'content-type: application/json' \
     -d '{"host":"formtxt","name":"FormTxt","scope":"read"}'
   {"request_id":"req_f71b89914243","secret":"qLLX...","status":"pending","expires_at":"2026-11-27T00:44:51-05:00"}
   ```

   The app keeps `secret` to itself. FormCite keeps only its hash.

2. The app waits, asking now and then (every few seconds is plenty):

   ```
   curl -s http://127.0.0.1:8330/api/cite/v1/pair/req_f71b89914243 \
     -H 'X-FormCite-Pair-Secret: qLLX...'
   {"request_id":"req_f71b89914243","status":"pending","detail":"Waiting for a person to approve or deny this request in FormCite."}
   ```

3. The person decides (next section).

4. After approval the next poll answers the token, exactly once:

   ```
   {"request_id":"req_f71b89914243","status":"approved","token":"fc_dcWJ...","id":"tok_fdaa5d4e7582","host":"formtxt","name":"FormTxt","scope":"read",...}
   ```

   The token is made at that moment, so it never exists in clear anywhere but in this one answer. A later poll answers `"status":"delivered"` without the token.

5. The app uses it:

   ```
   curl -s http://127.0.0.1:8330/api/cite/v1/status -H 'Authorization: Bearer fc_dcWJ...'
   ```

Other answers to a poll: `"denied"` (the person said no), `"expired"` (nobody answered within fifteen minutes, or an approved token was not collected within fifteen minutes of the approval; ask again). A wrong or missing secret is 403; an unknown request id is 404.

Limits on asking: at most ten requests wait at once, and the eleventh is refused with 429 until some are answered or expire. Every ask makes a new request with its own id, secret and scope, and never changes one that is already waiting, even from the same host and name. An app that lost the answer can simply ask again and poll the new request; the earlier one stays listed until it is answered or expires. If two rows carry the same name and you cannot tell which is yours, deny both and ask again from your app. Answered requests are forgotten after a day.

## What a person sees and decides

The person sees each waiting request: the host and name the app gave, the scope it asked for, and when the request expires. The host and name are what the app says about itself; FormCite cannot prove them, so approve only a request you expected, such as one you just started from the other app. The person approves, choosing `read` or `write` whatever the app asked, or denies.

In the window, on routes that need the window key on every method (GETs too, because they list credentials):

- `GET /api/service/requests` lists waiting requests
- `POST /api/service/requests/{id}/approve` with `{"scope":"read"}` or `{"scope":"write"}` (leave it out to grant what was asked)
- `POST /api/service/requests/{id}/deny`
- `GET /api/cite/v1/pair/approved/waiting` lists requests that are approved and not yet collected (same window key rule, though it sits under the pairing path; answers 403 without the key). The Connections view shows them as "Approved, waiting for the app to collect" until the app collects its token, which moves the row to the connected apps, or fifteen minutes pass. The row has a "Withdraw approval" button.
- `POST /api/service/requests/{id}/withdraw` withdraws an approval while it is approved and no token was made. The request ends as `denied`, so the app's next poll answers `"denied"` and no token is ever made. After the app has collected, it answers 422; revoke the token instead.
- `GET /api/service/tokens` lists tokens, never their values
- `DELETE /api/service/tokens/{id}` revokes one

At the terminal, without the engine:

```
./formcite cli service requests
./formcite cli service approve req_f71b89914243 --read
./formcite cli service deny req_c6c22b7cebfd
./formcite cli service tokens
./formcite cli service revoke tok_fdaa5d4e7582
./formcite cli service issue mybot --name "My agent"
```

`issue` makes a token directly for a person at the terminal, who is their own consent; the token is printed once on stdout.

## Revoking

`./formcite cli service revoke ID` or `DELETE /api/service/tokens/{id}` from the window. A revoked token is refused at once on its next call. It stays listed as revoked so the person can see what was connected.

## Limits

- A token is as good as the file permissions of whoever holds it. FormCite cannot tell who presents a token; anyone who reads the app's copy can use it. Revoke a token you think was copied.
- The engine listens on this computer only, and the local guard refuses requests addressed to another host or sent from a foreign web page. Tokens add consent on top of that; they do not open the engine to the network.
- The host and name in a request are not verified (see above).
- On a system without POSIX file locks the lock file is not used and only the engine's own lock guards the file; there, change tokens from the window or the terminal, not both at the same moment.
