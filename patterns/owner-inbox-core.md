# Owner Inbox core

## Status

Owner rule, 2026-12-02. The owner asked for the Inbox to be “a UDA core, so that i don't have to keep telling diff lanes to copy”.

## Problem

Forked copies of an owner Inbox need the same fixes. A lane can ship a refinement without the other lanes seeing it, leaving the owner to coordinate the same change repeatedly.

## Rule

1. A lane that keeps an owner Inbox builds its page from [`templates/owner-inbox/`](../templates/owner-inbox/README.md).
2. Put shared refinements in the core through a UDA pull request so every lane can pick them up.
3. At each turn's Inbox step, compare the published page's core version with the current UDA core version. When the published version is older, rebuild the lane page, republish the account's active Inbox from that file, and record the account, artifact version and core version in the lane's private record.
4. Keep lane-only features in that lane's extensions.

## Bounds

- Account tables, artifact links, the shared record, sync state and any owner data stay in the private lane repository.
- Build the pages from committed core sources. Order core revisions by the UDA commit history when the semantic versions match.
- Follow the lane's account and publishing authority. If a lane shares one active artifact across accounts, use the shared artifact and respect retired copies.

## Example (NON_UNIVERSAL / EXAMPLE_OWNER_DEPLOYMENT)

AskRigor and InnerSignal build separate pages from the same core. InnerSignal supplies a Feedback extension. A shared Priority tab fix goes through UDA and reaches both lanes on their next authorized Inbox refresh.
