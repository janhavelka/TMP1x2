# Changelog

All notable changes are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Support for the address-select TMP112D X2SON at `0x40`–`0x43`, including
  model and address validation, native IDF handles and internal thermostat
  settings on parts without a physical ALERT pin.
- [Cooperative operations](docs/owner-operations.md) for initialization,
  configuration, recovery, shutdown and reading. The bus owner controls
  transfer budgets, deadlines, cancellation and result collection. At the
  first write attempt, staged settings become the target for recovery.
- Bound-profile initialization, `init` aliases and common settings, sample
  and register accessors. [Field helpers](docs/field-helpers.md) cover pure
  configuration checks, register encoding, unit conversion, timestamp validity,
  one-shot provenance, health snapshots, statistics reset and invalidation
  after external changes. Live snapshots report temperature trust separately.
- Explicit [general-call reset and SMBus Alert Response](docs/bus-operations.md)
  with raw response status and model-specific alarm interpretation.
- Shared Arduino and native ESP-IDF [CLI](examples/README.md) commands for
  discovery, self-checks, a full configuration test with baseline restoration,
  manual job stepping, transfer assertions, register diagnostics and ALERT
  sampling. Added topic help, quiet sampling, mixed stress tests, run statistics,
  bus context, firmware identity and console loss counters.
- Build-time selection of model, address, bus speed and timeout in both examples
  and serial baud rate on Arduino. Invalid model, address and pin combinations
  are rejected before startup I2C access.
- [Serial hardware-in-the-loop runner](docs/hil-runner.md) with detection,
  invalid-input, register, owner, configuration, one-shot, stress, ALERT and
  disconnect checks. Duration soaks use bounded summaries. Reports include
  transcripts, firmware identity, host source details and restoration status.
- [Testing guide](docs/testing.md), [hardware procedures](docs/hardware-validation.md)
  and regression tests for partial writes, stalled conversions, model variants,
  shared CLI output, console stalls, version generation, packaging and public
  API documentation. Physical qualification remains **NOT_RUN**.

### Changed

- Discovery now checks CONFIG fixed bits after an ACK and counts candidates,
  incompatible responses, missing devices and transport errors separately.
  It preserves the selected target and driver health.
- Split core and CLI sources by responsibility. Synchronous and cooperative
  configuration share normalization, verification and state transitions.
  Sampling uses the driver's pending conversion state. Removed redundant CLI
  flags, unreachable branches and unused runner options. Public driver APIs
  remain available.
- Both example consoles use bounded output queues and preserve partial writes.
  Defaults select native USB per target, with DTR asserted for S2 monitoring.
  Native IDF also supports explicit UART selection.
- Test builds require Python 3.10 or later. CI checks the framework boundary,
  runs host tests with time limits, checks Doxygen output and links full
  firmware for both ESP32-S2 and ESP32-S3. Native ESP-IDF builds replace the
  earlier SDK-header-only check.
- Updated author, copyright and contact metadata for THYMOS Solution s.r.o.
  and Jan Havelka (info@thymos.cz). Refreshed the getting-started examples,
  shared-bus guidance and [validation record](docs/validation.md).

### Fixed

- Preserve configuration drift and temperature-format uncertainty across
  tracked reads, partial observations, setter calls, rebinding and recovery.
  A matching EM marker alone cannot establish that the payload is current.
  Retain a low-threshold mismatch even when the high-threshold read fails.
- Reject CLI setup replacement during active work. Keep the existing session
  on invalid replacement and clear stale input, results and statistics on
  successful reuse. Keep target bindings and desired settings consistent
  after rejected commands.
- Report configuration drift and untrusted readings in live CLI diagnostics.
  Accept tab separators and decimal or hexadecimal integers, discard malformed
  control-character input and show dirty-state causes and pending conversions.
- Stop background I2C when a watch ends or times out. Preserve pending
  one-shots after transient read failures and count elapsed time across
  32-bit clock wrap.
- Correlate HIL replies with fresh markers, operation tokens and final statuses.
  Manual cancellation and deadline expiry require two matching errors around
  one result with the expected token, kind and write flag. Reject duplicate
  polls and contradictory progress. Operation tokens must increase, while the
  acquisition clock may wrap.
- Check every diagnostic row, snapshot trust, transfer counts, temperature
  extrema, acquisition progress and console loss. Missing suites, unrelated
  disconnect errors and incomplete batches cannot produce an overall pass.
- Bound serial capture, protect existing reports and preserve setup failures.
  Save the baseline before mutations. Stop sending commands after a firmware
  restart or lost framing and report unverified restoration.
- Prevent Arduino build metadata and HIL reports from attributing exported
  source to a parent repository. Report unknown firmware identity when Git
  cannot verify the checkout.
- Support ROM CDC on IDF 5.3 and IDF 6. Remove the unverified S3 PSRAM flag.
  Limit PlatformIO build identity defines to project sources to avoid rebuilding
  the Arduino framework for timestamp changes.
- Synchronize CMake and Doxygen versions, support renamed IDF component
  directories and exclude generated example files from release packages.
  Fix Doxygen main-page selection, local links and private API exposure.

## [1.0.0] - 2026-09-22

### Added

- TMP102 and TMP112 typed register driver with normal/extended temperature decoding,
  conversion rates, shutdown/one-shot operation, thresholds and ALERT configuration.
- Framework-neutral transport injection, passive health tracking, explicit recovery
  and configuration verification.
- Arduino and native ESP-IDF diagnostic examples with shared CLI conventions.
- Native protocol/failure tests and archived TI reference material.
