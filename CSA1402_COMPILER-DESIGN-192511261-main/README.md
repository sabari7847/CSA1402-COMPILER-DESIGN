# Aegis SOC

A localhost security operations workbench for the project **Development of a Domain-Specific Compiler Front-End using LEX for Federated Cyber Threat Detection in Security Operations Centers**. The original Java rule compiler, parser, semantic checks, intermediate-code optimizer, configurable simulation, web editor and performance evaluator are included. The new operations console adds a second scanner for raw event text and a persistent investigation workflow.

## Start on Windows

1. Extract the entire ZIP. Open the folder containing `Start-Aegis.cmd`.
2. Install **Python 3.10 or newer** and **JDK 17 or newer**. JDK 25 is supported. Check `py -3 --version` and `java -version`. If Windows selects an older JVM, set `JAVA_HOME` to your installed JDK directory.
3. Double-click **Start-Aegis.cmd**. At the first prompt enter a new administrator password of at least 12 characters. The password stays hidden while you type.
4. Open **http://127.0.0.1:8080**. Sign in as **admin** with the password you created. Keep the terminal open while using the platform. Ctrl+C stops the service.

The source distribution includes two runnable JARs. No Python packages, npm packages, paid API, online map service, Maven installation or cloud account are required for the default run. The dashboard starts with zero events. The internal Java compiler may need several seconds to start.

### Command-line equivalents

From the same directory in Command Prompt:

```bat
py -3 -m backend.server
py -3 -m backend.server --add-user analyst1 --role analyst
```

On Linux/macOS substitute `python3` for `py -3`. Run the user-creation command in a second terminal. It asks for a password interactively. A preprovisioned deployment may inject `AEGIS_ADMIN_PASSWORD` for initial bootstrap. The setting only applies when there is no admin. No example account or shared default password is embedded. Configuration options include `AEGIS_DATA` (private state directory), `JAVA_HOME`, `AEGIS_COMPILER_PORT` (default 18081) and `--port` (gateway port). Use `--no-compiler` for log-only operation without the original rule workbench.

## Five-minute demonstration

1. **Operations overview → Run demonstration.** This generates timestamped synthetic logs and sends them through the actual scanner and database at up to three active local nodes. Counts and charts update from committed results.
2. **Event explorer → Open.** Inspect the original text, colored lexemes, byte columns, input line number, categories and lexical errors. Export the token table.
3. **Lexical analyzer → Generate sample → Analyze input.** Follow “Inspect this batch.” Submit a manual line containing `port=99999` to see field validation. Generated examples retain their synthetic label when submitted unchanged. Uploading files ending in `.synthetic.log` also labels them synthetic.
4. **Investigations → Open.** Review the rule, threshold, time window, keyed source identifier, origin, defensive action and links to node-local evidence. Compare the outcome of one isolated failure with a six-failure window.
5. **Federation.** Select nodes and inspect shared correlations. Retire or restore a node as administrator. Retiring preserves historical evidence and prevents further ingestion there.
6. **Automata lab.** Select the port-field machine, enter `port=443`, then step or play. Review the complete Flex pattern catalogue beneath the visualizer.
7. **Technical evaluation → Run evaluation.** The test pipeline runs on an isolated temporary database. A measured report is saved locally. The bundled evaluation snapshot records the development run separately.
8. **Lexical analyzer → Open Java compiler workbench.** Compile the sample CyberRule, inspect generated instructions, then change a rule or its configured SOC events. These simulations are independent of the persistent gateway logs.

## Data format and detection semantics

Use UTF-8, one event per line, in ascending event-time order per source and node. The scanner accepts arbitrary input and produces diagnostics. The classifier needs a valid UTC timestamp, an explicit `src=IPv4` and a recognized event. Scalar values outside their domains produce error tokens. Examples:

```text
2026-11-20T12:00:00Z login_ok src=192.0.2.17 protocol=ssh port=22
2026-11-20T12:00:01Z auth_fail src=192.0.2.17 protocol=ssh
2026-11-20T12:00:02Z waf_block src=192.0.2.17 signature=xss
```

The indicators for injection and scripting use upstream WAF decisions and signature labels. They do not inspect arbitrary application payloads. Privilege-change indicators combine an event and a command. Authentication, denial, watchlist, port diversity and request-volume rules look at a source's event window. The port rule counts distinct ports. Alert suppression combines node, scope, keyed source, rule and time window. Evidence links contain up to 12 matching local event rows. A rule match requires analyst interpretation. The editor supports adding or modifying event, contextual signal, threshold, window, severity and action. Rule changes apply to new ingestions.

**Federation is a local simulation.** Nodes have separate logical event scopes in one SQLite database. Indicator exchange uses a stable keyed HMAC of the IP, the matched rule, timestamp and node identity. Correlation requires distinct nodes and a five-minute span. Synthetic demonstration runs are isolated from each other and from operator submissions. Authorized analysts can inspect local raw evidence across the simulated nodes.

The offline map accepts an operator-supplied `geo.csv` in `AEGIS_DATA` (default `private/`). Columns are `ip,lat,lon,label`. Use only locations supported by your own data. Only mapped submitted alerts are plotted. Unknown locations and synthetic records stay off the map. No external service receives IPs.

## Architecture and layout

| Directory | Responsibility |
| --- | --- |
| `compiler/` | Original Spring/JFlex CyberRule project, source, tests, examples and built JAR. The gateway guard protects direct HTTP access to the Java service. |
| `lexer/` | Native Flex raw-log specification and portable generated Java scanner with rebuild material. Selection prefers the native executable if present. |
| `backend/engine.py` | Bounded scanner batches, field validation, indexed time-window classification, summary-only federation, SQLite schema and aggregates. |
| `backend/server.py` | Loopback HTTP, sessions, roles, uploads, rule configuration, node lifecycle, audit events, read APIs and guarded compiler proxy. |
| `backend/reports.py` | Streaming whole-batch CSV and JSON token exports. |
| `backend/evaluation.py` | Independent labeled cases, confusion matrix and timed benchmark. |
| `frontend/` | Dependency-free web UI, lazy-loaded interactive charts, offline map and automata visualizer. |
| `samples/`, `tests/` | Example inputs, labels, benchmark snapshot and automated checks. |
| `private/` | Created at first run. Database, indicator key, optional geolocation lookup and last local evaluation. Excluded from the distribution. |

**Module 1** performs recognition, then validates fields such as IPs and ports. The Java rule compiler separately parses the detection DSL into an intermediate representation. **Module 2** evaluates normalized records against rules in node-local windows. **Module 3** correlates shared summaries and serves dashboards, evidence views, reports and evaluation results.

## Performance and evaluation

Files stream from the HTTP body one line at a time. A maximum of 64 bounded lines enter a scanner subprocess at once. Each file commits atomically. Limits are 4 MiB per file and 4096 UTF-8 bytes per line. Files upload sequentially and progress reports completed files. Remaining records from a failed file roll back. SQLite WAL permits reads during local ingestion. Writes are serialized. Window, node, timestamp, indicator and batch indexes serve the principal queries. Lists use 30-row pages. Token inspection renders a moving window of rows. Charts use bounded time series and the browser checks a small revision endpoint between updates.

Dashboard timings include scanner startup, normalization, classification and row insertion. The throughput label uses generated tokens divided by accumulated ingestion wall time. The evaluation compares scanner process-per-line against process-per-batch on the same 16 lines, after warmup, using median elapsed time across three measurements. Python traced allocation excludes JVM/native RSS, Python interpreter overhead and database page cache. System-wide memory or production throughput cannot be inferred from it. The development snapshot and the live machine's measurements remain separate.

Accuracy, FPR and FNR use one Boolean classification per default rule per labeled synthetic scenario. The fixture corpus is small and authored alongside the rules. These numbers assess regression behavior. The benchmark compares two execution strategies in this release. A comparable historical raw-log implementation was absent from the original rule compiler.

## Security and operating boundaries

- PBKDF2-HMAC-SHA256 with per-account random salts and 600,000 iterations, constant-time digest comparison, random eight-hour sessions, server-side session digests, HttpOnly/SameSite cookies, same-origin POST validation, strict loopback Host validation and a login attempt limit.
- Administrators manage nodes and rules, inspect audit records and run benchmarks. Analysts ingest, investigate, export and compile rules. All identities belong to one local workspace. The Java HTTP service requires a per-launch secret passed by the authenticated gateway.
- Logs are rendered as text or escaped HTML. Database queries use bound parameters for user data. CSV exports protect spreadsheet formula-leading values. Uploads are size-limited, line-limited and restricted to UTF-8 text. Raw uploads are never executable.
- Use a private OS account and an encrypted disk for sensitive logs. SQLite and the HMAC key are stored on disk. On Windows, choose a per-user data directory protected by filesystem ACLs. No built-in retention or database encryption is provided. Back up the entire private directory with the service stopped.
- The assistant uses local, deterministic explanations and current workspace context. The dashboard polls every seven seconds. PDF reports use the system print dialog's Save as PDF option. Table exports describe their scope. The analyzer also offers complete streamed batch token exports.
- The scanner recognizes the documented vocabulary and IPv4/UTC format. Per-rule DFAs illustrate selected families, while the production scanner resolves the full rule set. Records arriving late can affect subsequent matches but do not trigger retrospective re-evaluation. Re-uploading the same file intentionally produces a new analysis. Node retirement retains its audit and analytical history.
- This release targets a trusted single-host lab. A shared internet service would require TLS-aware gateway integration, stronger tenant isolation, an operations-ready application server, centralized secrets, retention policy and independent load/security assessment.

## Build, test and deploy

Run platform tests from the extracted root:

```sh
python -m unittest discover -s tests -v
```

Build the faster native Flex executable on Linux with Flex, GCC and Make toolchain available:

```sh
cd lexer
flex -o scanner.c scanner.l
cc -O2 scanner.c -o scanner
cd ..
python3 -m unittest discover -s tests -v
```

For Windows native builds use WinFlexBison's `win_flex --wincompat -o scanner.c scanner.l` and a compatible C compiler targeting `lexer/scanner.exe`. The bundled JFlex scanner is the default when a native binary is absent. See the lexer rebuild notes for reproducibility.

To rebuild the guarded Spring application install Maven and run `mvn clean package` inside `compiler/`. Replace `compiler/compiler.jar` with `compiler/target/cyberrule-compiler-0.1.0-SNAPSHOT.jar`. The original compiler documentation inside that directory describes the legacy standalone interface. The guarded distribution serves it through the authenticated gateway.

To deploy privately on a Linux host, extract this distribution under a dedicated OS account, install Python and Java, set `AEGIS_DATA` to a persistent directory accessible only by that account, and run `python3 -m backend.server` there. Use a service supervisor after initial admin setup. From the presentation laptop, establish `ssh -L 8080:127.0.0.1:8080 user@your-host` and visit **http://127.0.0.1:8080**. This keeps both application ports bound to loopback and transports the session through SSH. A static-only host cannot execute these scanners or persist the SQLite backend.


## Verification on the development machine

Seven original Java compiler tests and eight platform tests passed. The latter exercised the HTTP gateway over an in-memory transport, real generated scanner processes and SQLite. The demo integration test produced 189 synthetic records, 15 alerts and three critical alerts across three nodes. The browser connection to the listening local service was blocked in the development environment. Browser rendering and the optional native C build still require verification on the target machine.

The 16 labeled cases yielded 10 true positives, 134 true negatives, zero false positives and zero false negatives across 144 rule–scenario pairs. Measured scanner throughput on this Windows JDK 25 machine was 12.9 lines/s with a new JVM for each line and 198.1 lines/s with a 16-line batch. The full timings and measurement timestamp are in samples/evaluation-snapshot.json.

Implementation references: [Flex matching semantics](https://westes.github.io/flex/manual/Matching.html) and [OWASP password storage guidance](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html).
