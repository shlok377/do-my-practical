# Docker Execution Recipes

Run every compiler, interpreter, capture tool, and PDF builder inside `docker run --rm`. Mount only the task directory (`<vault_root>/work/<subject_slug>/<P_ID>`) into `/work`.

## Language Runtimes

All examples assume `$PWD` is `<vault_root>/work/<subject_slug>/<P_ID>`:

- **C (`gcc:13`)** — compile binary to `/tmp/app` so `src/` stays clean:
  ```bash
  docker run --rm -v "$PWD:/work" -w /work/src gcc:13 \
    sh -c 'gcc main.c -Wall -Wextra -o /tmp/app && /tmp/app' > outputs/stdout.txt 2>&1
  ```
- **C++ (`gcc:13`)**:
  ```bash
  docker run --rm -v "$PWD:/work" -w /work/src gcc:13 \
    sh -c 'g++ -std=c++17 main.cpp -Wall -Wextra -o /tmp/app && /tmp/app' > outputs/stdout.txt 2>&1
  ```
- **Python (`python:3.11-slim`)**:
  ```bash
  docker run --rm -v "$PWD:/work" -w /work/src python:3.11-slim \
    python3 main.py > outputs/stdout.txt 2>&1
  ```
- **Node.js (`node:20-slim`)**:
  ```bash
  docker run --rm -v "$PWD:/work" -w /work/src node:20-slim \
    node index.js > outputs/stdout.txt 2>&1
  ```
- **PHP (`php:8.2-cli`)**:
  ```bash
  docker run --rm -v "$PWD:/work" -w /work/src php:8.2-cli \
    php index.php > outputs/stdout.txt 2>&1
  ```
- **Java (`eclipse-temurin:21-jdk`)** — compile classes to `/tmp/classes`:
  ```bash
  docker run --rm -v "$PWD:/work" -w /work/src eclipse-temurin:21-jdk \
    sh -c 'mkdir -p /tmp/classes && javac -d /tmp/classes *.java && java -cp /tmp/classes Main' > outputs/stdout.txt 2>&1
  ```
- **SQLite (`python:3.11-slim` with stdlib `sqlite3`)**:
  ```bash
  docker run --rm -v "$PWD:/work" -w /work/src python:3.11-slim \
    python3 -c 'import sqlite3, pathlib; conn = sqlite3.connect(":memory:"); conn.executescript(pathlib.Path("schema.sql").read_text())'
  ```

For interactive CLI programs, feed scripted test inputs via stdin (`printf "10\n20\n" | ...`) and record both prompt lines and program output into `outputs/stdout.txt`.

## PDF Pipeline (`do-my-practical-pdf:latest`)

Mount the practical work dir as `/work`, `personal.yaml` as `/config/personal.yaml`, and `templates/report_base.css` as `/config/report_base.css`:

```bash
# 1. Terminal card PNG
docker run --rm -v "$PWD:/work" -w /work do-my-practical-pdf:latest \
  python3 /opt/dmp/render_terminal.py \
  --input outputs/stdout.txt \
  --output outputs/term.png \
  --theme dark \
  --title "Execution Output"

# 2. Render PDF + HTML audit file
docker run --rm \
  -v "$PWD:/work" \
  -v "<vault_root>/personal.yaml:/config/personal.yaml:ro" \
  -v "<skill_dir>/templates/report_base.css:/config/report_base.css:ro" \
  -w /work do-my-practical-pdf:latest \
  python3 /opt/dmp/render_pdf.py \
  --manifest report.json \
  --personal /config/personal.yaml \
  --css /config/report_base.css \
  --output "<ExportName>.pdf" \
  --html-out report.html

# 3. Deterministic Audit
docker run --rm -v "$PWD:/work" -w /work do-my-practical-pdf:latest \
  python3 /opt/dmp/audit_pdf.py \
  --pdf "<ExportName>.pdf" \
  --html report.html \
  --expect "<RollNo>" \
  --expect "<P_ID>"
```

## Clean Export Exclusions
`scripts/package_export.py` automatically strips build/cache junk when building the final `.zip`:
- Directories: `node_modules`, `__pycache__`, `.git`, `.pytest_cache`, `.venv`, `venv`, `dist`, `build`, `.mypy_cache`
- Files: `*.pyc`, `*.pyo`, `*.o`, `*.obj`, `*.class`, `*.out`, `a.out`, `*.exe`, `*.tmp`, `.DS_Store`, `Thumbs.db`
