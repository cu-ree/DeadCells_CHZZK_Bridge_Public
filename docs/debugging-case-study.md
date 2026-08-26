# From Network Investigation to a Working Bridge

## 1. Initial Problem

Dead Cells Streamer Mode supports audience interaction through a Twitch-compatible chat connection. CHZZK provides realtime chat through a different service boundary, so a CHZZK audience could not directly participate through the game's existing Streamer Mode flow.

The problem was therefore not simply “forward chat.” The working integration had to preserve the connection and message behavior the game expected while sourcing events from CHZZK.

## 2. Runtime Investigation

The project began with observation in the real runtime environment rather than with generated code. The developer reproduced the failed integration, observed the game's connection behavior, and investigated the path from Streamer Mode startup to message delivery.

This established concrete boundaries to test instead of treating the game, network, authentication, and chat processing as one undifferentiated problem.

## 3. Tracing the Connection Path

The connection path was followed stage by stage:

```text
Dead Cells Streamer Mode
→ expected Twitch-compatible destination
→ local routing and TLS connection
→ IRC-style session establishment
→ chat message delivery
```

On the source side, CHZZK authorization and realtime chat reception were examined separately. The two paths then had to meet at a compatibility boundary. No particular traffic-inspection application is claimed because the repository does not preserve that tool-level history.

## 4. Isolating the Failure Boundary

Failures were narrowed down incrementally. The developer distinguished whether a failed run stopped before CHZZK authentication, during local routing or TLS establishment, during the IRC-style handshake, or during message formatting and delivery.

This prevented a broad rewrite. Each experiment targeted a smaller boundary, and the working behavior of other stages was preserved.

## 5. Forming and Testing Hypotheses

Candidate explanations were tested one at a time:

- Could the bridge receive authenticated CHZZK chat events?
- Could the game's fixed connection destination be routed to a local service?
- Could the local endpoint satisfy the required TLS connection?
- Which IRC-style commands and responses were necessary for the game session?
- Could CHZZK identity and message content be represented in the expected message format?
- Would commands, votes, disconnects, and reconnections behave correctly through that boundary?

An observation produced a hypothesis; one relevant element was changed; the result was run again in the real environment. Unsuccessful hypotheses were not treated as features or documented as confirmed protocol facts.

## 6. Bridge Design

The investigation led to a narrow local compatibility bridge:

- CHZZK OAuth and realtime chat provide the event source.
- A bounded asynchronous queue separates event intake from the current game socket.
- Local hosts routing directs the game's expected IRC hostname to the bridge.
- A local TLS endpoint accepts the game connection.
- A focused Twitch-style IRC subset establishes the session and delivers `PRIVMSG` messages.
- Most game commands pass through unchanged; the implemented `!say` input receives its documented transformation.

This design adapts the boundary between two existing systems without modifying the game or reproducing all of Twitch IRC.

## 7. Iterative Debugging

The core loop was:

```text
Observe
→ Trace
→ Hypothesize
→ Change one element
→ Run
→ Verify
→ Repeat
```

Later changes also addressed bounded queue behavior and reconnection sessions so a recovered game connection would not receive messages retained from an earlier session.

## 8. Real-world Validation

The developer completed the integration test with an actual CHZZK connection and Dead Cells environment. Authentication, connection establishment, normal messages, `pickme`, choice and vote inputs, `!say`, disconnect, reconnect, old-session queue clearing, and system cleanup were confirmed.

The result is recorded without credentials or personal channel data in the [Manual Integration Test](manual-integration-test.md). The [YouTube demo](https://www.youtube.com/watch?v=OAD_tFJE5Mo&t=1578s) shows the working bridge in the real project context.

## 9. How AI Was Used

AI coding agents accelerated the conversion of investigated hypotheses into code. Their role included implementation drafts, repetitive code refinement, error interpretation, alternative approaches, code explanation, and debugging-hypothesis support.

Suggestions were evaluated against runtime observations. AI output was not treated as evidence that a network path or game behavior was correct.

## 10. What Remained Human-driven

The developer retained responsibility for:

- Discovering and framing the incompatibility.
- Tracing the connection path.
- Reproducing failures.
- Isolating the failing boundary.
- Selecting which hypothesis to test.
- Choosing and approving the bridge architecture.
- Running the actual CHZZK and Dead Cells experiments.
- Deciding whether behavior was correct and ready to publish.

## 11. Lessons Learned

The most useful role for AI in this project was not to replace understanding of the system. It was to shorten the distance between an investigated fact, a developer-owned hypothesis, and a testable implementation.

That distinction matters for integration work: code can be generated quickly, but the evidence still comes from tracing real boundaries, designing controlled experiments, and validating the result in the systems being connected.
