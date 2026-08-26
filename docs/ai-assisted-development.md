# AI-assisted Development

## Evidence boundary

This repository does not contain issue history, prompts, agent transcripts, pull-request discussion or other records that establish how AI was used during the original implementation.

**TODO: 사용자 확인 필요** — 원 개발 과정에서 AI Coding Agent를 사용한 시점, 맡긴 작업, 검토 방식과 실제 통합 테스트 기록.

The portfolio-readiness pass documented in this file used an AI coding agent to inspect the repository, compare implementation and documentation, improve public-facing documentation, add conservative CI, and review secret-exposure risks. It did not rewrite authentication, message processing, IRC bridging or game commands.

## Problem definition

The documented product problem is to bridge CHZZK realtime chat into the Twitch IRC-shaped input expected by Dead Cells Streamer Mode. For this pass, the narrower problem was to make the implementation, constraints and verification boundary understandable without changing working behavior or inventing outcomes.

## Where the AI agent was used in this pass

- Repository inventory and identification of the documented runtime entry point.
- Static tracing of OAuth, chat events, transformation, queueing, TLS IRC and shutdown paths.
- Comparison of claims in the existing documentation with files actually present.
- Drafting architecture, decisions, release notes and product case study from code evidence.
- Adding a minimum CI workflow and a safe `.env.example`.
- Static checks for credential-file patterns, certificates, keys, personal paths and generated data.

The agent was not used to add product functionality, redesign the protocol or publish a GitHub release.

## Developer-owned decisions

The developer remains responsible for:

- Defining the user problem and supported feature boundary.
- Choosing the localhost/TLS/IRC architecture and accepting its system-level trade-offs.
- Registering the CHZZK application and protecting its credentials.
- Confirming which game commands constitute acceptance criteria.
- Testing with a real CHZZK account and a real Dead Cells session.
- Assessing platform-policy and security implications.
- Deciding whether the project is ready to release, commit and push.

## How AI-produced changes were verified

- `python -m compileall` checks Python syntax.
- Entry-point import validation checks that module initialization succeeds without starting OAuth or the server.
- README local links are checked against files in the repository.
- Workflow YAML is parsed when a YAML parser is available and its commands are also executed locally where possible.
- Core source files are left unchanged in this documentation pass.
- Secret review reports file presence and suspicious patterns without printing secret values.

The following were **not** verified by the agent in this environment:

- Live CHZZK OAuth and chat connection.
- Live Dead Cells Streamer Mode connection.
- Game behavior for each command and vote choice.
- Certificate-store and hosts changes.
- Recovery behavior during real network failures.

## Benefits and limitations observed

AI accelerated repository-wide tracing, documentation cross-checking and repetitive consistency work. It was also useful for separating code-supported facts from assumptions. It could not substitute for access to accounts, the running game, historical intent or release authority. Human review and real integration testing therefore remain release gates.
