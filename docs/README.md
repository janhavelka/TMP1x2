# Documentation

## Integrate the driver

- [Integration](integration.md) covers callback lifetime, bus ownership, health,
  configuration trust and conversion timing.
- The [example guide](../examples/README.md) explains Arduino and ESP-IDF
  board selection, startup and CLI commands. Set the model and address before flashing.
- [Cooperative owner operations](owner-operations.md) shows how to budget
  transfers, handle deadlines, cancel jobs and collect results.
- [Field helpers](field-helpers.md) covers validation, register readback,
  sample age, health counters and unit conversion.
- [Shared-bus operations](bus-operations.md) describes the effects of
  general-call reset and SMBus Alert Response on other devices.
- [Feature coverage](feature-coverage.md) maps chip features to APIs.
  [Code organization](code-structure.md) maps those APIs to source files.

## Test and qualify a board

Start with the [testing guide](testing.md) for host tests, firmware builds,
package checks and API documentation. The [validation record](validation.md)
lists completed checks and their limits. Physical qualification is **NOT_RUN**.

1. Choose the board, sensor package and measurement requirements using the
   [open questions](open-questions.md) and [TI reference archive](reference/README.md).
2. Run the [serial hardware-in-the-loop tests](hil-runner.md) separately for
   each firmware and fixture. Keep the report and transcript.
3. Use the [hardware checklist](hardware-validation.md) for instrumented tests,
   including temperature accuracy, bus timing and ALERT behavior.

The source checkout includes TI documents, vendor sources and checksums.
The PlatformIO package omits these files. Run `python tools/check_doxygen.py`
from the repository root to generate and check `build/doxygen/html/index.html`.

## Review history

The [December 29 review](audit-review-2026-12-29.md) revisits earlier findings,
replays reported failures and records the two HIL runner fixes. The original
reports describe the revisions inspected at the time.

- [2026-12-25 functional audit](functional-audit-2026-12-25.md)
- [2026-10-11 maintainability audit](audit-2026-10-11.md)
- [2026-10-03 pre-HIL audit](audit-2026-10-03.md)
- [2026-09-26 cross-library audit](audit-2026-09-26.md)
- [Sibling library comparison and design choices](library-comparison.md)
