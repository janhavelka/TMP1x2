# Audit findings reviewed on 2026-12-29

**No reported driver or CLI defect remains open on the evidence reviewed
at `9cd8afe`.** The review covers 30 findings in the dated tables, eight
September follow-up items, the December conclusion and the separate
library comparison. Rows follow the order of each original list.

The review identified two issues in the Python hardware-in-the-loop (HIL)
runner. Both are now fixed. Physical qualification remains
[open](hardware-validation.md).

## Resolution on 2026-12-29

The new `ParserTests` cases reproduced both findings on the original runner
at `eca7cec8dd47c74f65765eba1d861a2692db95db`. The table below preserves
the original observations. The [runner guide](hil-runner.md) describes the
checks now enforced.

1. **Manual results.** `test_manual_terminal_error_requires_its_two_status_records_and_one_result`
   showed that a lone cancellation or timeout error could pass.
   `test_real_cli_owner_requires_complete_manual_results` reproduced both
   false passes through the compiled CLI, owner suite and report. The old
   runner also accepted a false write flag on the first cancellation and
   expired poll. Now either truncated reply or a wrong flag on any of the
   three actions makes the command and suite INCONCLUSIVE. The runner keeps
   the baseline and reply, sends no further commands and reports FAIL because
   required restoration is unverified. The unchanged control passes with
   verified restoration. All runs used the native model with `hardware_run=false`.
2. **Token ordering.** `test_operation_tokens_strictly_increase_without_wrap`
   showed that the original runner rejected a jump from `1` to `0xFFFFFFFF`
   and accepted the reverse. It now permits the forward jump and rejects
   wrap, reuse, regression and out-of-range values across manual and automatic
   admissions. `test_device_failure_still_consumes_its_admission_token` also
   reproduced reuse after an I2C failure. The runner now counts admitted
   operations even when they fail. A rejected command leaves the previous
   identity intact. Soak tests still accept clock wrap and reject stale
   acquisition times.

Review also exposed two ways to reuse evidence. A manual start carrying
an unexpected result could be followed by a second completion of that job.
The runner now rejects the ambiguous start. Configuration jobs announced
by the full self-test and its restoration also advance the session token,
so a later command cannot reuse the last configuration token.

A follow-up review of `2d81ddf` reproduced owner passes with a contradictory
`OK` at admission or during an unfinished poll, a duplicate poll and two
records merged onto one line. A damaged cancellation code could also let
cleanup proceed without a result. The runner now checks record boundaries
and progress before accepting the reply. It checks automatic results even
on device failure and tracks the CLI's `begin`, `init` and `request` commands
in the same token sequence. A valid rejection or an idle poll still reports
the device error without losing framing.

## Original runner findings

### 1. The owner suite accepted incomplete cancellation and timeout replies

**Confirmed false pass.** The [runner contract](hil-runner.md) requires the
result to identify the admitted operation. In the native CLI fixture a
manual cancellation or expired poll prints an error, a result with token
and kind, then the same error again. A fresh command marker establishes
the end of the reply. It cannot establish that the middle record arrived.

The replay used the `owner` suite, `ProcessSerial` in
`tools/test_hil_tmp1x2_runner.py` and the compiled CLI with `--hil-fixture`.
To repeat it, remove the result line and the second error from the selected
replies in the simulated serial stream. Keep the first error, prompt, fresh
marker and any poll line. Leave all other output, including transfer counters
and cleanup, unchanged.

| Reply changed | Remaining error | Expected verdict | Observed suite and report |
| --- | --- | --- | --- |
| None, control run | Both original replies intact | PASS | PASS |
| First `job cancel`, before a write | `CANCELLED` | Inconclusive | PASS |
| `job step 0` after the 1 ms read deadline | `OPERATION_TIMEOUT` | Inconclusive | PASS |
| Both of those replies | One error per reply | Inconclusive | PASS |

With just the result removed and **both** errors retained, the original
parser rejected the reply. It also rejected a result bearing a different
token. The post-write cancellation already checked `write-attempted=yes`.

In the [runner](https://github.com/janhavelka/TMP1x2/blob/477b08f466b3b233765d5ad35ef741638ed6879f/tools/hil_tmp1x2_runner.py),
`SerialSession.command` checks identity only when it sees a result
(lines 707–713). `expected_error` accepts a single error (363–379), and
`Runner.expect_error` turns it into a pass (962–971). The affected calls
are in `Runner.owner` (1023 and 1044).

The missing check concerned terminal actions. A single error is still
sufficient for a rejected command such as `job step 256`, which never
completes a job.

### 2. The runner permitted operation tokens to wrap

**Verifier mismatch, low impact.** The runner test
`test_operation_tokens_advance_and_allow_uint32_wrap` accepted
`0xFFFFFFFF` followed by `1`. The [owner contract](owner-operations.md)
and `TMP1x2::admit` reject further admissions at exhaustion. The token
counter survives unbind. Within one uninterrupted instance, reject a
decreasing token. Keep wraparound handling for millisecond timestamps.
This discrepancy requires inconsistent input and does not show token
reuse by the driver.

## December 25 functional review

The [December report](functional-audit-2026-12-25.md) listed **zero
confirmed defects**. The two runner cases above warranted corrections
after that review. Only the audit and repository
guidance changed from `477b08f` to `9cd8afe`.

| Claim or area | Verdict and evidence |
| --- | --- |
| Eight native tests passed | Reproduced for that selection. The four Python entries, including `hil_runner`, were outside the original eight. All twelve passed in this review. |
| Transport, lifecycle and configuration trust | Supported in the tested paths. `health`, `formatFailureMatrix` and `trackedWordObservations` distinguish physical callbacks from local errors, dirty state and raw diagnostics. |
| Encoding, conversion and ALERT | Supported by `decoding`, `thresholds`, `conversionRequiresHardwareCompletion`, `extendedAndAlert` and `modelSpecificCause`. AL is comparator status. A continuous read cannot establish a fresh conversion. |
| Deadlines, cancellation and retention | `deadlinesAndWrap`, `oneShotWaitScheduling`, `cancellationAndTeardown` and `admissionAndResults` support the owner contract. Caller-supplied time cannot measure elapsed time inside a callback. `readBlocking` has a separate polling budget. |
| General-call reset | Explicit bus command. The CLI invalidates its local state. The helper cannot identify or invalidate every affected device. See [bus operations](bus-operations.md). |
| CLI sampling, tests and cleanup | CLI and runner fixtures exercise stop, read faults and restoration of the desired settings. Cleanup after a lost frame or restart is deferred. Successful restoration does not establish that every preceding reply was complete. |

## September 26 cross-library audit

The [first table](audit-2026-09-26.md) compares `a3e5674` with `3670132`.
“Fixed” means the trigger was valid on the older code. “Narrowed” retains
only the evidenced part of the claim. “Risk” indicates a possible outcome
without a demonstrated incident.

| Original row | Verdict | Evidence and limits |
| --- | --- | --- |
| 1. Adopt an observed extended mode (EM) change | Fixed | A stale 25 °C payload decoded as 50 °C. `observedFormatRecovery` covers five observation paths. Direct adoption and tracked word reads needed later fixes. |
| 2. Another read fails after EM was observed | Fixed | `interruptedFormatObservation` injects failure at TLOW, THIGH or the second recovery CONFIG read. The driver now retains the earlier EM evidence. |
| 3. Rejected command loses CLI settings | Narrowed | After `unbind`, rejected shutdown could erase callbacks. An ended session could overwrite a changed target with an old binding. `end()` alone retains callbacks. The CLI now copies settings from a valid binding. |
| 4. Recovery uses the previous address | Fixed | After `end`, `addr 0x49`, `recover`, the callback used `0x48`. Selection now rebinds without I2C and recovery uses `0x49`. |
| 5. Idle polling after stop or timeout | Narrowed | The CLI called `tick` every idle turn. Transfers required a pending conversion eligible for polling. Five idle ticks gave one read for a finished shot and five for a stuck shot. Both now give zero. |
| 6. Read failure during a shutdown watch | Narrowed | The next attempt in the same watch could return BUSY. A new watch already checked the driver. `tickRunSample` now resumes the pending conversion within the same run. |
| 7. Tabs, control bytes and integers | Fixed | The old byte parser merged tab-separated tokens and accepted a write with an embedded NUL. `Cli::feed` discards malformed lines. Integer parsing treats `010` as ten and accepts `08`, with explicit hex still available. |
| 8. Renamed ESP-IDF checkout | Fixed | A literal component dependency could disagree with the directory name. The example CMake file derives it. `idf_component_contract` tests registration. A renamed standalone CMake consumer exercises a different build path. |
| 9. CMake version drift | Fixed, conditional | The discrepancy required changing the manifest version. `test_version_sync.py` changes a copy, detects stale output, syncs and checks it again. No incorrect published version was shown. |
| 10. Prompt without newline | Risk | Buffered stdout could delay the prompt. No lost physical prompt was demonstrated. The example first disabled buffering and later adopted a bounded console queue. |
| 11. Normalized settings and health display | Mixed | `test/cli/test_cli.cpp` checks 1.01 °C displayed as 1.0000 °C and offline threshold zero normalized to one. Adding dirty cause and pending flags improved visibility. The counters were not shown to be wrong. |
| 12. Macro test and package exclusions | Mixed | `core_no_arduino` was absent from CTest. Export filters lacked nested PlatformIO and generated-file exclusions. CI now runs the test and `check_package.py`. No contaminated release was identified. |
| 13. Callback lifetime and cooperative configuration | Mixed | The old lifetime guidance ended too early. Probes, raw calls and recovery can use the binding after `end()`. The comparison described an owner convention ambiguously. Only the later `start*` and `poll` API provides budgeted configuration. |

The CLI checks above used the same register fixture with the old and new
command processors. At `a3e5674`, `unbind`, `shutdown`, `begin` resulted in
zero initialization transfers. At `3670132` and `9cd8afe` it issued eight.
The malformed write went from one write to zero, and a tab-separated
register read went from zero reads to one.

### September follow-up items

| Original bullet | Verdict | Evidence and limits |
| --- | --- | --- |
| 1. Owner jobs | Feature | `3670132` added bounded polls. The job failure matrices inject faults at transfer positions in modeled sequences. They cannot cover every physical failure mode. |
| 2. Statistics, quiet output, counters, raw access and GPIO | Features | CLI tests distinguish retained samples, adapter totals and tracked driver health. Missing these commands in the first version was a parity gap. |
| 3. Mixed stress and GPIO validation | Feature and checks | `tickMixed` advances by phase. The threshold phase can use three transfers. Pin checks cover SDK validity and I2C conflicts within the example. |
| 4. TMP112D address selection | Feature | `variants` checks four addresses per model and ALERT capability. The union of eight addresses is for discovery. An ACK cannot select the model. |
| 5. Rebind or recovery abandons a manual shot | Fixed | `bind` and `recover` return BUSY. `manualConversionOwnership` checks recovery and retained evidence. `end()` retains uncertainty. Explicit `unbind()` clears it by contract. |
| 6. Arduino LOW/HIGH macro collision | Historical build report | The first committed owner phases already use `WRITE_LOW` and `WRITE_HIGH`. The macro regression is present. The intermediate failure cannot be replayed from those commits. |
| 7. Reset, Alert Response and field helpers | Features | `b2d45c2` added explicit bus helpers and aliases. `bus` tests all 256 response bytes and model-specific cause decoding. They do not exercise physical arbitration. |
| 8. Scan, self-check and full test | Narrowed | `b2d45c2` added 18 cases plus a restore attempt. Some settings may equal the baseline. The CLI captures the desired profile. A second cancellation or failed restore can leave it dirty. |

### September additional findings

These are the three rows added in `2a5b0eb` after `b2d45c2`.
Comparing definitions across the same split also confirmed all 87
out-of-line `TMP1x2` method signatures were preserved.

| Original row | Verdict | Evidence and limits |
| --- | --- | --- |
| 1. Direct format adoption | Fixed | Without a preceding diagnostic, a setter or reinitialization of a bound driver lost the previous EM. `changedDesiredFormatKeepsPreviousEvidence` checks both directions, clock options and three entry paths. Staged owner configuration already worked. |
| 2. Interrupted `readThresholds` | Fixed | A changed TLOW followed by a failed THIGH left sampling enabled. `thresholdObservationFailureEvidence` checks 16 combinations. The driver keeps the mismatch and preserves both output arguments on failure. |
| 3. Repeated CLI setup | Fixed | `Cli::setup` could replace session state before admission. CLI tests reject replacement during a job, watch, full test or manual shot and preserve the session on invalid input. This did not require a change to the core callback API. |

## October 3 pre-HIL audit

The [four findings](audit-2026-10-03.md) compare `2a5b0eb` with `781f368`.

| Original row | Verdict | Evidence and limits |
| --- | --- | --- |
| 1. Tracked register diagnostics | Fixed | `readRegister` returned a word without retaining a mismatch. `trackedWordObservations` covers all four registers. A wrong temperature requires a stale payload and a plausible marker. Raw reads still bypass observation by design. |
| 2. Interrupted `verifyConfiguration` | Fixed, narrower impact | A THIGH timeout already made the configuration dirty. The lost information was the earlier TLOW mismatch and its raw word. `verificationPreservesMismatchEvidence` checks the saved cause separately from the returned timeout. |
| 3. Physical test above 128 °C | Corrected procedure | The old step also required staying within operating limits. Both conditions could not be met on the catalog parts. Use synthetic words beyond 127.9375 °C and keep physical tests within the fitted part's rating. |
| 4. Example startup target | Fixed, conditional | Both adapters apply `BoardConfig.h` before CLI setup. An unintended target was possible where the default address belonged to another device. The default remains TMP102 at `0x48`. Compile-time checks cannot verify wiring or identify the installed chip. |

MSB-only write acceptance and a conversion that never becomes ready were
new test conditions. `formatFailureMatrix` originally ran 11 transfer
positions in two directions under two write policies (44 iterations).
The third policy in `781f368` brings this to 66. Read failures repeat
across policies. These counts describe test iterations, not independent
defects. See also `thresholdPartialWriteFailureMatrix`.

### Replaying the six driver failures

For each revision, the same native harness used the `Bus` model from
`test/test_core.cpp` at `9cd8afe` with that revision's headers and sources.
Each case started with a separate successful normal-mode initialization
at 25 °C. All four temperature paths returned OK, even for wrong values.

| Trigger | `a3e5674` | `3670132` | `b2d45c2` | `2a5b0eb` | `781f368` | `9cd8afe` |
| --- | --- | --- | --- | --- | --- | --- |
| External EM change, typed CONFIG read, adopt EM | 50 °C | 25 °C | 25 °C | 25 °C | 25 °C | 25 °C |
| External EM change, fail TLOW during `readThresholds`, adopt EM | 50 °C | 25 °C | 25 °C | 25 °C | 25 °C | 25 °C |
| External EM change, adopt EM directly | 50 °C | 50 °C | 50 °C | 25 °C | 25 °C | 25 °C |
| Tracked CONFIG word sees EM change, restore EM with stale payload, recover | 12.5 °C | 12.5 °C | 12.5 °C | 12.5 °C | 25 °C | 25 °C |
| TLOW differs, THIGH times out in `readThresholds` | Clean | Clean | Clean | Dirty, mismatch | Dirty, mismatch | Dirty, mismatch |
| Same fault in `verifyConfiguration` | Dirty, timeout | Dirty, timeout | Dirty, timeout | Dirty, timeout | Dirty, mismatch | Dirty, mismatch |

The first three paths start with TEMP `0x1900` and let the model change
only its marker to `0x1901`. The fourth supplies `0x0C80` after reverting
to normal format. The final two rows report saved configuration trust
and cause. Both APIs still return the transport timeout to the caller.

## October 11 maintainability audit

The [ten cleanup rows](audit-2026-10-11.md) describe maintenance. None
demonstrates a separate runtime failure. Rows 1–8 are in `c8c93dd` and
rows 9–10 in `b4e38e1`, starting from `b4c624e`.

| Original row | Assessment |
| --- | --- |
| 1. Profile normalization | Confirmed duplication. `normalizeConfig` shares threshold quantization across binding, update and admission. Only binding and admission previously adjusted a zero offline threshold. |
| 2. CONFIG comparisons | Confirmed duplication. `checkConfigurationWord` shares fixed-bit and writable-bit comparisons. Recovery and threshold observations still have specific handling. |
| 3. Dead state and option | Confirmed. The old code only wrote `_apply.committed` and called `verify(true)`. The first write attempt still commits the desired profile. |
| 4. Typed CONFIG observation | Confirmed. `readRegister` already recorded uncertainty. `readConfiguration` still checks validity before publishing its output. |
| 5. Wait timestamps and deadlines | Confirmed. `_conversionStartMs` drives waiting and scheduling hints. `oneShotWaitScheduling` covers callback time, external time, silent waits and wraparound. |
| 6. CLI pending flag | Confirmed. `conversionStarted()` replaced the CLI mirror. The earlier BUSY regression had already been addressed in September. |
| 7. Watch and mixed stress | Confirmed. Both use `tickRunSample`. Separate phase counts and run statistics remain necessary. |
| 8. Unreachable getters and unused deadline | Confirmed. Earlier getter dispatch returned first. Run setup replaced the manual-start deadline before use. |
| 9. SDK syntax checker | Narrowed. `a3e5674` already defined the IDF build matrix alongside the checker. The checker preceded recorded successful firmware links. Syntax checking alone never established a link. |
| 10. Version script | Confirmed for this tree. The import was unused and `SECURITY.md` absent. Removing hypothetical support changed no generated file here. |

The retained recovery read, distinct health and trust state, aliases,
independent device models and CLI caches are design decisions.

The FieldCore-node notes at `fb38bed1` describe planned integration.
The connector list has no ALERT conductor. The five follow-ups belong
to the application under the [owner contract](owner-operations.md).

| Follow-up | Boundary |
| --- | --- |
| Mux routing | The application selects and verifies the channel before continuing a sensor operation. |
| Fair scheduling | The driver retains a job and its token. The owner chooses when to service other heads. |
| Transport adapter | The callback must check byte counts and return a terminal status within its budget. |
| Clock conversion | The application maps its wider clock to wrapping milliseconds and supplies a bounded relative deadline. |
| Head replacement | The application chooses the part, consumes any cancelled job, invalidates the device and recovers. No application run was shown. |

## Library comparison and October follow-ups

The [comparison](library-comparison.md) mixes observations about peers
with recommendations for TMP1x2. The cited source paths exist at all
16 inventory revisions. Historical checkout cleanliness and local tool
runs cannot be established from those commits alone.

| Comparison claim | Verdict for TMP1x2 |
| --- | --- |
| ADS1115 owner commands | Supported at `1390991`. The Arduino CLI has `own` routes missing from native IDF. TMP1x2 uses a shared dispatcher. |
| OPT4001 runner grammar | Partly incorrect at `082754b`. Native IDF rejects `range 12` and `ctime 600` but explicitly accepts `mode 3`. Only the range and conversion-time examples support the finding. |
| LDC161x filenames | Use the paths at `6ec9043`. That revision still used `Ldc1614Cli.cpp` and `ldc1614_hil_runner.py`. Later family names are unsuitable for reproducing this comparison. |

The six transferable findings cover work in `d957305` and existing
contracts. The five detection, help and long-run items correspond to
`b25968b` and the S2 console correction in `aff6c67`.

| Item | Disposition and evidence |
| --- | --- |
| Owner scheduling | Implemented. Manual job steps and adapter counters expose the zero, one and two transfer cases. The resolution above covers terminal replies. |
| Configuration trust | Fixed diagnostic reporting. `observedStatus` and the snapshot checks prevent a readable but untrusted profile from passing the live diagnostic. |
| Strict command admission | Implemented for the tested inputs. `Runner.negative` compares settings, health, operation state and transfer counts around its rejection matrix. |
| Reproducible reports | Native IDF provenance gap addressed by `BuildIdentity.cmake` and `idf_component_contract`. A host checkout alone cannot identify flashed firmware. |
| Diagnostic context | Added `bus` and console context. Adapter counters also include probes and raw traffic, so equality with driver health is not expected in general. |
| Stress and restoration | Implemented for bounded runs. The runner checks readback after restoring a captured profile and stops automatic cleanup after restart or loss of framing. |
| Protocol-qualified detection | Implemented. Discovery probes an address and checks CONFIG fixed bits after ACK. Tests cover absence, incompatibility and transport errors. |
| Discovery limits | Valid limitation. Scan establishes ACK and discovery checks plausibility. Neither identifies a model or automatically retargets the driver. |
| Navigable help | Usability change. `printHelp` supports topics and the shared presentation. No device defect was demonstrated. |
| Sustained testing | Implemented with finite batches and aggregated results. The fake-clock soak verifies accounting and retention only. |
| USB and serial behavior | Target-specific configuration and buffering changes. S2 and S3 use different backends. `console` tests software loss handling. Host receipt, stalls and reconnection need a bench. |

The seven Python runner items correspond to `4466fff`.

| Item | Disposition and evidence |
| --- | --- |
| Correlated serial responses | Implemented with a fresh `hilmark` and prompt. Marker checks establish framing. They cannot guarantee complete operation content. |
| Exactly one evidence record | Overstated for manual terminal errors at the reviewed revision. The runner checked uniqueness for many named records but accepted the missing results reproduced above. |
| Deadline enforcement | Supported by the delayed response and logging tests. `SerialSession.command` checks time around serial I/O and retains late bytes. |
| Measurements across batches | Supported. `Runner.soak` checks batch extrema and mean plus advancing acquisition times. An acquisition timestamp is not a continuous conversion counter. |
| Recoverable evidence | Supported. `checkpoint` saves the baseline before suite mutations. `build_report` records start and end host identity separately from firmware. |
| Incomplete selected suites | Supported. The report tests reject unfinished suites and unverified required restoration. An incorrect individual pass can still propagate to the report. |
| Compiled CLI tests | Supported. The two-campaign test reuses one running command processor with a register model. No physical serial or sensor behavior follows from this result. |

## Verification basis

The [reference archive](reference/README.md) matched all 34 SHA-256 entries.
The TI document revisions matched the archived specifications. The relevant
operating limits, alert response, modes and register definitions are in
[TMP102 SBOS397I](https://www.ti.com/lit/ds/symlink/tmp102.pdf) §§5.3, 6.3.7,
6.4–6.5 and [TMP112 SBOS473L](https://www.ti.com/lit/ds/symlink/tmp112.pdf)
§§6.3, 7.3.2.5, 7.4–7.5 and Table 7-4. The Q1 checks used
[SBOS702E](https://www.ti.com/lit/ds/symlink/tmp102-q1.pdf) and
[SLOS887H](https://www.ti.com/lit/ds/symlink/tmp112-q1.pdf) §§6.3, 6.5 and
7.4–7.5. [TI's EM transition guidance](https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/526611/possible-bug-in-the-tmp112-em-mode)
explains why the format marker alone is insufficient. The driver's two
36 ms waits and completed one-shot check are its conservative implementation.

The [host suite](testing.md) passed 12 of 12 entries on Windows with Ninja,
MinGW GCC 15.2, Debug and strict warnings. `python tools/check_contracts.py`
also passed. The revision comparisons and altered replies were separate
local experiments. No firmware was flashed, no serial port was opened and
no hardware, sanitizer or new firmware build result is claimed here.
