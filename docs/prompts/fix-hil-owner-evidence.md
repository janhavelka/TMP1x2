# Fix both HIL owner verification findings in one pass

Implement, test, independently review, commit and push both Python runner
corrections in TMP1x2. Work from the repository root. Read the two findings
under “What remains open” in [the audit review](../audit-review-2026-12-29.md).
The review was published in `63c7d4d`. Check the current checkout first.
If a finding has since been fixed, prove that with tests and avoid duplicating
the change. Keep the resolved historical findings closed.

## Repository and team

1. Follow `AGENTS.md` and any applicable nested instructions. Before editing,
   fetch and inspect the branch, upstream and working tree. Fast-forward only
   when safe. Read `.github/workflows/ci.yml`, `CMakeLists.txt`,
   [testing](../testing.md), [owner operations](../owner-operations.md) and
   [the HIL guide](../hil-runner.md).
2. **Spawn two subagents in parallel.** Give the first sole editing ownership
   of `tools/test_hil_tmp1x2_runner.py` for the regression cases below. Have
   the second work read-only, tracing actual CLI output, token lifetime,
   framing, report outcomes and cleanup. Ask each for evidence and edge
   cases. The lead owns `tools/hil_tmp1x2_runner.py`, documentation,
   integration, self-review and all Git mutations. Keep everyone on the
   existing branch in this checkout. Preserve unrelated work.
3. Before changing the runner, run the new failing cases against the original
   implementation. Record the starting SHA, test names and observed false
   passes. Coordinate with the test author so the baseline is reproducible.
   At the end, spawn a fresh read-only reviewer for the complete diff.

Limit production changes to the host runner. Keep the C++ driver, shared CLI
output, adapters, public API, package metadata, dependencies, CI and reference
archive unchanged. Use Python 3.10+ and the existing standard-library fixtures.
No flashing, physical serial traffic, new PlatformIO installation or release.

## 1. Require complete evidence for manual terminal errors

Trace `Cli::cancelWork`, `pollOperation` and `finishOperation` in
`examples/common/Tmp1x2CliDiagnostics.cpp`, `printOperationResult` in
`examples/common/Tmp1x2CliOutput.cpp` and `status` and `feed` in
`examples/common/Tmp1x2Cli.cpp`. In the runner inspect `response_complete`,
`classify`, `expected_error`, `SerialSession.command`, `Runner.expect_error`
and `Runner.owner`. Today a single expected error plus a prompt and a fresh
`hilmark` can pass because identity is checked only if a result is present.

Enforce these three existing owner-suite expectations.

| Action after admission | Status before and after the result | Admitted kind | Result write-attempted |
| --- | --- | --- | --- |
| First `job cancel` after the zero- and one-transfer polls | `CANCELLED` | `SHUTDOWN` | `no` |
| Second `job cancel` after the two-transfer poll | `CANCELLED` | `SHUTDOWN` | `yes` |
| `job step 0` after the 1 ms read job expires | `OPERATION_TIMEOUT` | `READ` | `no` |

- After existing ANSI and CRLF normalization, require exactly two complete
  matching error records with exactly one complete operation result between
  them. Parse whole lines, including numeric detail, elapsed milliseconds and
  the write flag. Do not rely on a substring or fixed English diagnostic
  prose. For the expired step require one preceding
  `Poll: budget=0 transfers=0 done=yes next=<milliseconds> ms` record.
- In the session, correlate the result token and kind with the corresponding
  accepted `job start`. Derive identity from admission. In `Runner.owner`,
  verify the write flag for each row above. A standalone `Result` lacks the
  earlier admission and write history. Keep the existing counter, dirty-state
  and hardware-effect checks. A marker proves framing only.
- Validate before a result can be promoted to PASS. Share the record checks
  between session handling and expected-error handling so direct calls to
  `expected_error` cannot accept an incomplete terminal reply. Treat missing,
  malformed, duplicated, reordered or mismatched terminal evidence as
  INCONCLUSIVE at command level. Retain the output and a specific reason.
  Genuine unexpected device failures must still fail. Never accept mixed
  statuses, a contradictory OK, a failed diagnostic or a restart as success.
- Preserve `framing_lost` and the existing block on further writes after
  ambiguous replies, including cleanup. Keep the baseline and transcript.
  Do not retry, send another cancellation or claim restoration. An
  unverified required restoration can make the overall report FAIL even
  when the command is INCONCLUSIVE.
- Keep valid nonterminal `job step 0/1/2` replies working. Preserve a single
  expected rejection for `job step 256` and `job start read 0`, disconnect
  errors and `MEASUREMENT_NOT_READY` during cleanup. Keep the distinct
  `stop` and full-test restoration protocols, fragmented responses, double
  prompts, nonce checks, bounded deadlines and evidence limits intact.

## 2. Separate operation token ordering from wrapping timestamps

Check `TMP1x2::admit` in `src/TMP1x2Operations.cpp`, `unbind` in
`src/TMP1x2.cpp` and `_nextToken` in `include/TMP1x2/TMP1x2.h`.
The instance rejects further admissions at exhaustion. Rebinding does
not reset the counter.

- Within one uninterrupted `SerialSession`, require every accepted automatic
  operation and manual `job start` token to be in `1..0xFFFFFFFF` and strictly
  greater than the previous accepted token. Allow any valid first token and
  positive gaps, including jumps greater than half the 32-bit range. Update
  remembered identity only on a valid admission. Preserve kind validation
  and matching terminal identity.
- Reject zero, overflow, reuse, regression and `0xFFFFFFFF` followed by `1`.
  Preserve the existing inconclusive outcome and no-further-writes behavior
  for invalid admission evidence. Do not reset ordering to accommodate a
  detected restart. A fresh session may start with a different token.
- Keep `advances_u32` wrap-aware for `Runner.soak` acquisition timestamps.
  Replace the incorrect wrap expectation in
  `test_operation_tokens_advance_and_allow_uint32_wrap` and rename the test.
  Do not change the driver to match the old runner test.

## Proof required

Add cases to `ParserTests` in the existing unittest file. Keep the current
`hil_runner` CTest registration, fixture argument and timeout unchanged. Use
`FakeSerial` and `Clock` for deterministic command cases and `ProcessSerial`
for the compiled shared CLI. Never stub the classifier or force a verdict.

1. Extend `test_manual_terminal_error_requires_its_two_status_records_and_one_result`
   and the session tests. Include a lone error, either status missing, no
   result, duplicate or malformed result, wrong order, wrong token or kind,
   contradictory status, wrong write flag and missing or inconsistent poll.
   Test valid fragmented, colored replies and the legitimate single-error
   and nonterminal controls above. Assert that an ambiguous session sends
   no subsequent command bytes.
2. Reproduce the audit through `Runner.run()` and `build_report()` with the
   native `--hil-fixture` and `--suite owner`. In a test-only serial wrapper,
   drop the result line and the second error for the first cancel or the
   expired poll, separately, in fresh runs. Preserve the first error,
   prompt, any poll line and real nonce exchange. Handle chunk boundaries
   deterministically. Assert the intended reply was actually altered.
   Both altered runs must fail to certify the suite and report. Check the
   command reason, retained baseline, cleanup state and `hardware_run=false`.
   An untouched run must pass with verified restoration. Cover post-write
   cancellation too, including evidence of the attempted write.
3. Test automatic and manual token sequences in both orders. Include a valid
   gap, `1 → 0xFFFFFFFF`, equal and decreasing tokens, zero, overflow and
   `0xFFFFFFFF → 1`. Verify that a rejected command cannot replace a valid
   identity. Demonstrate that a wrapping acquisition timestamp still passes
   and a stale timestamp still fails.

## Verify and finish

Update [the runner guide](../hil-runner.md) with the enforced rules and
replace its temporary manual workaround once verified. Add a dated resolution
to [the audit review](../audit-review-2026-12-29.md), preserving the old
reproduction results. Update references that still call these findings open
in `README.md`, `docs/README.md` and `docs/library-comparison.md`. Record the
fixes under Unreleased / Fixed in `CHANGELOG.md`. Keep historical test counts
and physical qualification limits intact.

Run from the root with a dedicated ignored build directory. These commands
use Ninja and GCC on Windows. Use the equivalent documented generator and
executable path on other platforms. Check each exit status.

```powershell
cmake -S . -B build/hil-owner -G Ninja -DTMP1X2_BUILD_TESTS=ON -DCMAKE_BUILD_TYPE=Debug "-DCMAKE_CXX_FLAGS=-Wall -Wextra -Wpedantic -Wconversion -Wsign-conversion -Werror"
cmake --build build/hil-owner --parallel
$fixture = (Resolve-Path -LiteralPath 'build/hil-owner/tmp1x2_cli_tests.exe').Path
python tools/test_hil_tmp1x2_runner.py --cli-fixture "$fixture"
ctest --test-dir build/hil-owner --output-on-failure
python tools/check_contracts.py
python tools/check_doxygen.py
git diff --check
```

Confirm the compiled fixture cases actually ran. Audit the final diff yourself
against both findings and every control above. Have the independent reviewer
try to produce a false pass or reject a valid reply, check token and clock
boundaries, and inspect cleanup after lost framing. Resolve substantiated
issues and rerun affected checks. Do not weaken assertions to obtain a pass.

The lead stages only this work, checks the staged diff, commits and pushes
each meaningful completed chunk per `AGENTS.md`, then confirms upstream
synchronization. Follow the repository's impact-based CI policy for the
exact final commit. Never force-push or add AI attribution. Report the two
before/after results, tests run and skipped, review findings and dispositions,
commit IDs, sync and CI status, and any remaining limitations. Mark physical
HIL as unrun.
