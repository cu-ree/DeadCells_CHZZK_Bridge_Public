# AI-assisted Development

## Working principle

This project followed a human-led investigation and AI-assisted engineering model. The bridge was not produced by giving an AI tool a feature request and accepting the resulting code. Runtime behavior was investigated first; AI coding agents were then used to accelerate implementation and iterative debugging around facts observed by the developer.

## Human-led Investigation

A significant part of this project was investigation rather than code generation. Before the final bridge structure was implemented, the developer manually observed how Dead Cells Streamer Mode established its connection and followed that connection path step by step.

The investigation focused on concrete questions:

- Where did the game attempt to connect?
- What connection flow did Streamer Mode expect?
- At which boundary did a CHZZK-based input stop matching that flow?
- Did the next experiment need to address authentication, local routing, TLS, protocol formatting, or message handling?

Failures were reproduced and narrowed down one stage at a time. Candidate causes were separated, one element was changed, and the result was checked again in the actual Dead Cells and CHZZK environment. This investigation led to the local routing, TLS IRC compatibility layer, and message translation boundaries documented in the architecture.

No specific packet-capture or traffic-inspection product is claimed because the repository does not record which tools were used.

## Iterative engineering cycle

```text
Observe
→ trace the connection path
→ isolate the failure boundary
→ form a hypothesis
→ change one element
→ run in the real environment
→ verify
→ repeat
```

AI coding agents supported code drafting and refinement, error interpretation, implementation alternatives, code explanation, and debugging hypotheses. Observations from the real runtime determined which suggestions were relevant and which change should be tested next.

## Responsibility Split

| Area | Human-led | AI-assisted |
|---|---|---|
| Problem discovery | Identified the incompatibility and target viewer behavior | Helped organize findings into implementation tasks |
| Connection investigation | Traced the runtime connection path and reproduced failures | Helped interpret observations and review hypotheses |
| Root-cause analysis | Narrowed down the failing boundary through experiments | Suggested candidate causes and implementation approaches |
| Architecture | Selected the local bridge direction and validated its constraints | Helped compare implementation alternatives |
| Implementation | Reviewed, integrated, and accepted changes | Drafted or refined implementation code |
| Debugging | Reproduced failures and verified fixes in the real environment | Interpreted errors and proposed focused fixes |
| Validation | Tested with actual CHZZK and Dead Cells | Helped structure test cases and static checks |
| Final decisions | Approved the technical direction, behavior, public scope, and release readiness | Advisory role |

## AI use in the portfolio-readiness pass

The later documentation and public-release pass used an AI coding agent for:

- Repository inventory and static tracing of OAuth, chat events, translation, queueing, TLS IRC, and shutdown paths.
- Comparing documentation claims with files and behavior visible in the repository.
- Drafting architecture, decision, case-study, and release documentation from available evidence.
- Adding conservative CI and reviewing secret-exposure risks.
- Checking links, syntax, imports, workflow structure, and staged public files.

That pass did not redesign authentication, the message bridge, IRC behavior, or game commands.

## Verification and evidence boundary

AI-produced or AI-assisted changes were checked through Python compilation, entry-point import validation, documentation link checks, workflow validation, secret review, and developer review. The developer separately completed the live CHZZK and Dead Cells integration test recorded in [Manual Integration Test](manual-integration-test.md).

Exact historical prompts, agent transcripts, and the names of network-inspection tools used during the original investigation are not present in the repository. This document therefore describes responsibility and method at the level confirmed by the developer without inventing tool-specific evidence.

## Benefits and limits

AI shortened the path from an investigated hypothesis to testable code and helped with repetitive implementation and review. It did not replace access to the real systems, observation of runtime behavior, failure reproduction, technical judgment, or final acceptance. Its value in this project was leverage applied after the problem boundary had been investigated by the developer.
