# Mailbox workflow

## Check the selected source during setup

Once the reader identifies the provider, account, and label or folder, check only that source. Confirm that the connector serves the intended account before looking up the location. Resolve the name or path to one exact location. Ask which location to use if several match. This check is read-only and works the same during a dry run. The reader organizes their own mail.

Use the location's message count if available. Otherwise, make a read-only request for at most one message scoped to that location. Include both read and unread mail for this check. Report the outcome based on the connector response:

- **Found.** Name the location and report the count if available. If an unread count is available, include it so the reader knows whether a digest can run now. If only a sample was available, say the location contains messages. Use the designated location as the reader's selection of newsletters.
- **Empty.** Say that the location was found and contains no messages yet. Setup can continue. The digest can run when messages arrive.
- **Could not verify.** Say what blocked the check, such as a disconnected mailbox, account mismatch, missing or ambiguous location, or connector error. Ask only for the information or action needed to retry. Keep the lookup scoped to the reader's selection.

Before a later run, confirm the connected account and verify the saved source with the local helper. Use the provider's stable location ID where available. Each provider needs a way to list unread mail scoped to the chosen location, page through all results, and read the selected bodies without marking them read.

## Gmail

Resolve and check the label with the Gmail label list. Use the exact label ID. If the label count is unavailable, request up to one message ID within that label without an unread filter. Follow the [Gmail workflow](gmail.md) for the digest.

## Outlook

Use the connected Outlook profile and the exact folder path or name returned by the folder lookup. If the folder count is unavailable, list up to one message using the exact folder ID. For a digest, list messages in that folder with `isRead eq false`. Use the returned pagination offset until the connector reports no more results. Normalize `receivedDateTime` to UTC milliseconds, then use the helper to select the batch. Use the returned bodies when complete and fetch the selected messages when their bodies are missing or truncated. If the reader authorized marking read, use the read-state action for each successfully processed ID and verify `isRead` in the response or a read-only follow-up.

## Other providers

Use the corresponding connected mailbox tool if it supports the scope and read-only access checks above. Use a stable provider identifier in local settings. If the required connector or access is unavailable, say what capability is missing and ask the reader to connect a suitable mailbox or choose another source. Offer marking read only if the connector exposes an explicit read-state action with a verifiable result.
