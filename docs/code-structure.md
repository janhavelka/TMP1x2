# Code organization

`include/TMP1x2/` holds the driver interface, typed `Config`, `Status`,
register constants and generated version.
`BusOperations.h` exposes explicit shared-bus commands separately from instance
initialization. Applications own the transport, clocks, GPIOs and serialization.

| Implementation | Responsibility |
| --- | --- |
| `src/TMP1x2.cpp` | Binding/lifecycle, physical register transfers, passive health, configuration evidence and cached settings |
| `src/TMP1x2Configuration.cpp` | Validation and encoding, the shared configuration state machine, typed setters, live readback and snapshots |
| `src/TMP1x2Measurement.cpp` | Signed temperature/threshold codecs, manual one-shots, measurement access and cached-sample freshness |
| `src/TMP1x2Operations.cpp` | Cooperative admission, transfer budgets, deadlines, cancellation and retained results |
| `src/BusOperations.cpp` | Explicit general-call reset and receive-only Alert Response |

Synchronous and cooperative configuration still use the same apply state machine.
All tracked register access goes through the same transport/health functions.
Temperature decoding has one implementation shared by diagnostic, manual and
owner reads. Binding, setters and owner admission share threshold normalization;
CONFIG checks share fixed-bit validation, stable-bit comparison and dirty-state
observation. The core is platform-independent and uses no dynamic allocation
or hidden retries.

Both firmware examples compile one shared CLI class:

| Example implementation | Responsibility |
| --- | --- |
| `examples/common/BoardConfig.h` | Shared build-time board defaults and checks for model, address, pins and bus settings |
| `examples/common/ConsoleBuffer.h` | Bounded output queue, partial writes and console loss counters |
| `examples/common/Tmp1x2Cli.cpp` | Setup, line parsing and command dispatch |
| `examples/common/Tmp1x2CliDiagnostics.cpp` | Cooperative operations, diagnostics, configuration tests and sampling runs |
| `examples/common/Tmp1x2CliOutput.cpp` | Help, ANSI styling, cached status and result rendering |
| Arduino / native IDF `main.cpp` | Framework transport adapters, board initialization and console servicing |

CLI setup validates replacements before changing callbacks and rejects active
work or pending manual conversions. Successful idle reuse clears the old session's
input, results and statistics while retaining driver format uncertainty.
Watch and mixed stress share the same sampling path and query the driver's
pending-conversion state directly.

Standalone CMake and native IDF register the same explicit core source list.
The Arduino PlatformIO environments include `src/**` and `examples/common/**`.
A custom build must compile all five core source files. Include all three shared
CLI sources when using the example processor. The package check requires these
sources and links an isolated consumer against the core. Native ESP-IDF examples are validated
with full firmware builds for both targets, as described in the
[testing guide](testing.md).
