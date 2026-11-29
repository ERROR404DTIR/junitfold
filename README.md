# junitfold

JUnit report combiner. Combine JUnit XML test reports into one summary with failure, error, skip and duplicate-case counts.

## Why this tool

Combine JUnit XML test reports into one summary with failure, error, skip and duplicate-case counts. It is designed for local files and CI reports: no account, cloud service, API key, or package installation is required.

## Features

- Standard-library parser and explicit validation errors.
- Human-readable output plus JSON where useful.
- Built-in self-test for the main parsing path.
- Read-only input handling; exports are written only when requested.

## Run

    python3 main.py --help
    python3 main.py --self-test

Pass the report or source files shown by the help output. Use JSON mode when another tool needs to consume the result.

## Implementation

The parser is isolated from argument handling so it can be reused or tested independently. Unsupported or malformed input is reported instead of silently rewritten.

## Project files

- main.py — parser, analysis logic, CLI, and self-test.
- assets/preview.svg — animated test result aggregation illustration.
- .github/workflows/tests.yml — syntax check and self-test on pushes and pull requests.

## Contributing

Add a small fixture for every new format edge case. Do not commit proprietary reports or files containing private project names.

## License

MIT — see LICENSE.
