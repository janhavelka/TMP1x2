# Changelog

All notable changes are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Unified author, copyright and contact metadata: THYMOS Solution s.r.o.,
  Jan Havelka, info@thymos.cz.
- Qualify eight-address discovery with CONFIG fixed bits and explicit candidate,
  absent, incompatible and transport-error counts; preserve selection and health.
- Select native USB console defaults per IDF target and assert S2 monitor DTR;
  remove the unverified S3 PSRAM flag and retain explicit UART console support.
- Audit CLI and test procedures against sixteen sibling I2C libraries; document
  concrete thermal, ALERT, ARA, reset, shutdown-hold and shared-owner bench tests.
- Share configuration normalization and CONFIG-word checks across synchronous,
  diagnostic and cooperative paths; remove unused apply state and verification
  options while preserving transport and configuration-trust behavior.
- Use one conversion timestamp for owner scheduling and one driver-owned
  pending-conversion flag for shared CLI watch/stress sampling.
- Remove unreachable CLI branches and the superseded SDK-header-only helper;
  native ESP-IDF validation uses full firmware builds.
- Document mux routing, parked operations and timestamp conversion for shared
  bus owners, including the planned FieldCore-node integration boundary.

### Fixed

- Require two matching errors, a result for the pending job and the expected
  write flag before the HIL owner suite accepts cancellation or deadline expiry.
  Reject merged records, duplicate polls and contradictory progress statuses
  before sending further commands.
- Require strictly increasing HIL operation tokens across automatic and manual
  jobs while allowing the soak acquisition clock to wrap.
- Stop recompiling the Arduino framework on every PlatformIO build:
  `generate_version.py` also runs as a `post:` script and adds the build time
  and commit to project sources only. Without the `post:` entry it warns and
  keeps the old global defines.
- Correlate HIL command completion with fresh bus-silent CLI markers; reject
  stale, duplicate, wrong-kind and late evidence without retrying lost framing.
- Check all diagnostic detail rows, batch temperature extrema and advancing
  soak acquisitions; incomplete requested suites cannot produce overall PASS.
- Checkpoint the captured HIL profile before testing changes settings and retain
  start/end host source identity separately from flashed firmware identity.
- Bound example console output service during host stalls, retain partial writes,
  expose output loss and backend identity, and avoid blocking USB TX waits.
- Support ROM CDC startup on IDF 5.3 and its separate console component in IDF 6.
- Accumulate watch elapsed time across 32-bit clock wrap for long-running tests.
- Fail CLI snapshot/settings/self-check diagnostics when successful reads expose
  configuration drift or untrusted temperature, rather than reporting PASS.
- Require snapshot trust and actual transfer accounting in HIL results; reject
  unexpected firmware restarts and leave interrupted restoration unverified.
- HIL operation results must match both token and final status. Expected
  disconnect errors cannot hide unrelated errors or incomplete responses.
- Preserve HIL evidence for serial setup failures, bound startup/response
  buffering, and prevent concurrent runs from overwriting a report.
- Generate the documentation landing page and guides without broken local links.
  Keep private members and vendor source out of the generated public HTML.
- Select the root README explicitly so Doxygen 1.9.x does not treat every guide
  named README as another main page, and prevent its broken navigation link to
  hidden private nested classes.
- Preserve configuration and temperature-format evidence from tracked word reads,
  including transient EM changes before subsequent recovery.
- Retain the observed low-threshold verification mismatch when reading the high
  threshold fails, separately from the transport failure.
- Preserve prior temperature-format evidence when synchronous setters or rebinding
  adopt an externally changed EM value; the matching marker can still hold an old payload.
- Reject CLI setup replacement during active work and preserve the session on invalid
  replacement; clear stale input/results/statistics on successful idle reuse.
- Preserve observed temperature-format uncertainty through partial observations,
  failures and recovery; adopting an observed EM setting requires a fresh sample.
- Keep CLI target bindings and desired settings consistent after rejected commands.
- Stop background I2C when a watch stops or times out, and retain pending one-shots
  after transient read failures.
- Accept tab-separated input and explicit decimal/hex integers; discard malformed
  control-character lines. Expose dirty-state causes and pending conversion state.
- Synchronize the CMake version, support renamed native-IDF component directories,
  and keep generated example artifacts out of release packages.

### Added

- Shared CLI help topics, `detect` alias and cached `console` statistics.
- Explicit HIL detection and quiet duration soaks with bounded aggregate history,
  complete-batch checks, console-loss rejection and DTR/RTS selection.
- Console queue regressions and physical USB stall/disconnect test procedures.
- Shared CLI manual owner polling, operation deadlines, zero/one/multiple-transfer
  assertions, explicit device-state invalidation and cached bus context.
- Stable firmware identity output and native ESP-IDF example build metadata,
  with runner checks that distinguish flashed firmware from host source.
- HIL suites for invalid-input isolation, raw/tracked registers and owner budgets,
  cancellation, deadlines and recovery; manual/blocking one-shot workflows.
- Testing guide with host, sanitizer, framework, package and hardware procedures.
- Doxygen checks for warnings, local links, public API coverage and private API
  exclusion, with host regressions and a CI job.
- Explicit Python 3.10 test prerequisite, CTest/CI time limits and a regression
  that checks the generated Doxygen version.
- Standalone CMake integration guidance and framework boundary checks covering
  the shared CLI as well as the core; no application repository is required.
- Example bus frequency, timeout and Arduino serial baud overrides, with
  transport-specific range checks.
- A TMP112D address-select regression for internal thermostat configuration
  without a physical ALERT pin.
- Build-time example model/address selection with capability checks, applied
  before initial I2C access on both Arduino and native ESP-IDF.
- Serial HIL suites with bounded command completion, baseline restoration,
  machine-readable results and transcripts; host tests also exercise the real
  shared CLI output. Physical execution remains pending.
- Byte-by-byte partial-write fault matrices and stalled hardware-conversion tests.
- Separate core and shared CLI implementation files by responsibility while retaining
  their public APIs and shared configuration engine; update all build/package paths.
- Complete chip/peer feature matrix and field-integration guide; consistent
  `init`, bound-profile initialization and common settings/sample/register names.
- Pure configuration validation/encoding and expected register words, unit/count
  helpers, cached sample timestamp/fresh-conversion provenance and age checks,
  health snapshots, statistics reset and explicit outside-change invalidation.
- Bookended live register snapshots with explicit temperature trust flags.
- Explicit shared-bus general-call reset and receive-only SMBus Alert Response,
  preserving raw status and model-specific alarm-cause semantics.
- Cooperative discovery/scan/self-check and a full configuration test with
  baseline restoration, plus field-oriented readback and freshness CLI commands.
- Cooperative initialization, configuration, recovery, shutdown and read jobs,
  with bounded transfers per poll, operation deadlines, cancellation, staged
  desired settings and retained exactly-once results. Legacy synchronous APIs
  share the configuration state machine.
- TMP112D address-select model for 0x40..0x43, capability-aware ALERT GPIO
  validation, eight-address discovery and native IDF handle support.
- Shared CLI operation/result/cancel commands, raw register diagnostics,
  conversion/threshold helpers, finite mixed stress, quiet sampling, run statistics, transport-counter
  reset and optional physical ALERT sampling.
- Independent owner-operation failure/deadline/budget tests and exhaustive
  model/address validation.
- Managed PlatformIO native ESP-IDF S2/S3 example builds and unbuffered CLI console.
- Regression coverage for format provenance, CLI failure workflows, version sync,
  framework-free headers, IDF component naming and isolated release consumers.
- Cross-library audit and clarified callback lifetime/configuration timing contracts.

## [1.0.0] - 2026-09-22

### Added

- TMP102 and TMP112 typed register driver with normal/extended temperature decoding,
  conversion rates, shutdown/one-shot operation, thresholds and ALERT configuration.
- Framework-neutral transport injection, passive health tracking, explicit recovery
  and configuration verification.
- Arduino and native ESP-IDF diagnostic examples with shared CLI conventions.
- Native protocol/failure tests and archived TI reference material.
