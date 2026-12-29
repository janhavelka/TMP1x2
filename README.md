# TMP1x2

TMP1x2 is a C++17 driver for TI TMP102 and TMP112 temperature sensors. The
application owns the I2C bus, pins, timing and serialization. The driver uses
bounded callbacks and has no Arduino, ESP-IDF or RTOS dependency.

- Read signed temperatures at 0.0625 °C per count in normal or extended format.
- Choose continuous conversion at 0.25, 1, 4 or 8 Hz, or request a one-shot in shutdown.
- Set thresholds, thermostat mode, polarity and fault queue.
- Use synchronous calls or schedule one transfer at a time with deadlines,
  cancellation and retained results.
- Check configuration readback and transport health separately. Recover the
  desired settings explicitly after a partial write or an external reset.

[Integration guide](docs/integration.md) · [Examples and CLI](examples/README.md) ·
[Feature coverage](docs/feature-coverage.md) · [All documentation](docs/README.md) ·
[Changelog](CHANGELOG.md)

## Select the fitted part

| Part or package | `TMP1x2::Model` | 7-bit address | ALERT pin |
| --- | --- | --- | --- |
| TMP102 | `TMP102` | `0x48`–`0x4B` | Yes |
| Classic TMP112 or fixed-address X2SON with ALERT | `TMP112` | `0x48`–`0x4B` | Yes |
| TMP112D X2SON with ADD0 instead of ALERT | `TMP112D_ADDRESS_SELECT` | `0x40`–`0x43` | No |

Check the orderable part, package and address wiring. A fixed-address part
uses one address in the listed range. An ACK or plausible CONFIG value cannot
identify the device. Extended format changes the register range only. Use
the fitted part's specified temperature and accuracy limits.

## Read the latest temperature

Initialize the bus in the application. Provide `Config::i2cWrite` and
`Config::i2cWriteRead` with their `i2cUser` context. The latter must perform
one pointer write and repeated-start read. Both callbacks must finish within
their timeout and must not re-enter the driver. Supply `nowMs` for synchronous
changes of temperature format, settling into shutdown or blocking reads.

This example takes a configuration with those callbacks already set. Call
`initialize` once for a TMP112 at `0x48`, then use `readCelsius(celsius)`
for later readings. Check each returned status before using the output.

```cpp
#include <TMP1x2/TMP1x2.h>

TMP1x2::TMP1x2 sensor;

TMP1x2::Status initialize(TMP1x2::Config config) {
  config.model = TMP1x2::Model::TMP112;
  config.i2cAddress = 0x48;
  config.mode = TMP1x2::Mode::CONTINUOUS;
  return sensor.begin(config);
}

TMP1x2::Status readCelsius(float& celsius) {
  return sensor.readTemperature(celsius);
}
```

A register read can return zero before the first conversion or repeat a
previous reading. A sample timestamp records when the driver read the
register. For a conversion triggered after a particular event, consume any
earlier one-shot first. Use shutdown mode and `readBlocking()` with a clock
hook, or schedule a shutdown-mode read. Check `sample.freshConversion` on
success. See [sample age and provenance](docs/field-helpers.md).

## Schedule work on a shared bus

The [owner API](docs/owner-operations.md) lets a scheduler control transfer
budgets. In this alternative example, pass the fitted model, address and
callbacks in `config`. Call `start` once and `service` on successive turns
while the returned status is `IN_PROGRESS`. On success, `sample` holds the
completed one-shot. Use the same monotonic millisecond clock throughout.

```cpp
#include <TMP1x2/TMP1x2.h>

TMP1x2::TMP1x2 sensor;
TMP1x2::OperationToken token = 0;

TMP1x2::Status start(TMP1x2::Config config, uint32_t nowMs) {
  config.mode = TMP1x2::Mode::SHUTDOWN;
  const auto status = sensor.bind(config);
  if (!status.ok()) return status;
  return sensor.startInitialize(nowMs, 500, token);
}

TMP1x2::Status service(uint32_t nowMs, TMP1x2::Sample& sample) {
  if (sensor.operationActive()) {
    const auto progress = sensor.poll(nowMs, 1);
    if (!progress.done) return progress.status;
  }

  TMP1x2::OperationResult result;
  const auto retrieved = sensor.takeResult(token, result);
  if (!retrieved.ok()) return retrieved;
  if (!result.status.ok()) return result.status;
  if (result.kind == TMP1x2::OperationKind::INITIALIZE)
    return sensor.startRead(nowMs, 500, token);
  if (result.hasSample) sample = result.sample;
  return result.status;
}
```

Each poll uses at most one transfer here. Release the bus between calls.
`end()` stops local management without I2C and retains a cancelled job's
result. Use `shutdown()` or `startShutdown()` to change the device mode and
check the outcome. [General-call reset and SMBus Alert Response](docs/bus-operations.md)
are separate, explicit bus operations.

## Build and test

For CMake consumers, use `add_subdirectory(path/to/TMP1x2)` and
`target_link_libraries(your_application PRIVATE TMP1x2)`. For ESP-IDF,
add the repository to `EXTRA_COMPONENT_DIRS` or to the application's
`components/` directory. Tests are off by default.

From a source checkout, use CMake 3.16 or newer, a C++17 compiler and
Python 3.10 or newer. The host tests include a compiled model of the shared
CLI. They require no board SDK or third-party Python packages.

```sh
cmake -S . -B build/native -DTMP1X2_BUILD_TESTS=ON -DCMAKE_BUILD_TYPE=Debug
cmake --build build/native --parallel
ctest --test-dir build/native --output-on-failure
python tools/check_contracts.py
```

With CMake 3.16–3.19, run `ctest --output-on-failure` from `build/native`
instead of using `--test-dir`. On Windows with Ninja and GCC, add `-G Ninja`
to the configure command.
For Visual Studio, use `--config Debug` when building and `-C Debug` with
CTest. See the [testing guide](docs/testing.md) for framework builds,
sanitizers, package checks and generating API documentation with Doxygen.

The [Arduino and ESP-IDF examples](examples/README.md) use the same CLI on
ESP32-S2 and ESP32-S3. Set the target model, address and pins in
`examples/common/BoardConfig.h` or the build flags **before building and
flashing**. Both examples write to the selected device automatically at startup.

## Validation and sources

[Recorded results](docs/validation.md) cover software tests and firmware builds.
Physical sensor qualification remains **NOT_RUN**. Use the [serial runner](docs/hil-runner.md)
and [hardware checklist](docs/hardware-validation.md) to record results for a
specific board, sensor package and firmware.

The [TI reference archive](docs/reference/README.md) includes source URLs and
checksums. TI materials retain their own licenses. The driver and examples are
MIT-licensed. Use the repository checkout for the tests, build
tools and reference files omitted from the PlatformIO package.
