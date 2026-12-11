# AI-agent secret handles and returned responses

This independent synthetic experiment tests a narrow boundary: withholding a password-like value from the initial agent context does not prevent a later action response from returning that value. It uses one invented marker, four response fixtures and three methods. No AI model, real vault, browser, network, real credential or upstream product runs.

## Hypothesis and threat model

The host resolves a credential reference immediately before an action. An untrusted destination could echo the supplied value in its reply or error. We assume that response behavior and simulate it with an in-memory function. The host, lookup dictionary, instrumentation and response scrubber remain trusted. The test does not demonstrate how an attacker gains control of a destination.

The control puts the marker directly in initial model-visible JSON. The first intervention puts a reference there and resolves it within the host. The second also replaces exact occurrences of the resolved value in serialized responses. All methods pass the same marker to the same local action.

## Reproduce

Python3.10+ standard library only. No installation or credentials.

```sh
python3 -B lab.py
python3 -B -m unittest -v test_lab
```

The first command regenerates [results.json](results.json) and [evidence.md](evidence.md). All fixtures are fixed and outputs exclude timestamps and local paths.

## Results

See the complete [12-row table](evidence.md) and [exact strings](results.json). The raw method exposes the literal marker in all four initial contexts. Both handle methods omit it from all four initial contexts.

With handle-only, both the literal echo and error echo put the marker into the returned context. Exact scrubbing removes it from those two returned strings. The encoded fixture still contains a reversible base64 representation under all methods. The ordinary response remains unchanged. All12 actions receive the marker, so withholding the initial value has not simply disabled the action.

These are selected deterministic cases, not attack rates. Tests independently inspect strings and decode the encoded response; they do not rely solely on generated observation flags. A deliberately disabled scrubber is caught by the same literal-absence assertion.

## Technical walkthrough

The initial JSON is parsed to supply either the marker or reference. The host resolves the reference using a local fixture dictionary, invokes the same action, catches its error into a response, serializes that response, and optionally scrubs the exact value before returning it.

The JSON separates `model_visible` initial/returned strings from `diagnostic_only_not_model_visible` receipts and pre-scrub response. Diagnostics deliberately retain the invented marker so readers can inspect the causal path. They are not claimed to be scrubbed logs or actual model inputs.

The oracle checks literal bytes and a known reversible encoding separately. A negative literal check is therefore not labeled “no disclosure.” The encoded case proves why that inference would be wrong.

## Source and scope

[Rakazo issue8349](https://github.com/elie222/rakazo/issues/8349) requests secret references, runtime resolution and redaction. [Merged PR8358](https://github.com/elie222/rakazo/pull/8358) adds an example Vaultwarden provider outside product code. The request should not be described as entirely unimplemented.

This lab independently explores the requested distinction. It neither executes Rakazo nor asserts that its implementation leaks secrets. The weak comparators and response fixtures are ours.

## Limits and supported engineering check

Exact replacement is not a complete leakage defense: encoding, partial values, other representations and other output paths are not generally handled. One explicit encoded counterexample is included. We do not test permissions, destination authorization, handle forgery, browser screenshots, provider logs, concurrent access, storage or process isolation. Hostile Python in this process could read every fixture value.

For an agent integration, resolve references outside model-visible messages and test the response/error path separately before appending it to context. Include a literal echo, an encoded echo and an ordinary useful response; do not equate absence of the literal password with absence of recoverable information.
