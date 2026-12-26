#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

DATA_DIR="${DATA_DIR:-/workspace/data/events.parquet}"
RESULTS_DIR="${RESULTS_DIR:-/workspace/results}"
NUM_ROWS="${NUM_ROWS:-600000}"
NUM_COLS="${NUM_COLS:-50}"
EVICT_XMX="${EVICT_XMX:-1280m}"
RAM_XMX="${RAM_XMX:-4g}"
SPARK_MASTER="${SPARK_MASTER:-local[4]}"
ASPROF_DIR="${ASPROF_DIR:-/opt/async-profiler}"
APP_CP="${APP_CP:-/workspace/target/cache-spark-fail-1.0.0.jar:/workspace/target/lib/*}"
FORCE_REGEN="${FORCE_REGEN:-0}"

ASPROF_LIB="${ASPROF_DIR}/lib/libasyncProfiler.so"
JFRCONV_BIN="${ASPROF_DIR}/bin/jfrconv"
RAW_DIR="${RESULTS_DIR}/raw"

if [[ ! -f "${ASPROF_LIB}" ]]; then
    echo "ERROR: async-profiler library not found at ${ASPROF_LIB}" >&2
    exit 1
fi

if [[ ! -x "${JFRCONV_BIN}" ]]; then
    echo "ERROR: async-profiler jfrconv binary not found or not executable at ${JFRCONV_BIN}" >&2
    exit 1
fi

JAVA_OPENS=(
    "--add-opens=java.base/java.lang=ALL-UNNAMED"
    "--add-opens=java.base/java.lang.invoke=ALL-UNNAMED"
    "--add-opens=java.base/java.lang.reflect=ALL-UNNAMED"
    "--add-opens=java.base/java.io=ALL-UNNAMED"
    "--add-opens=java.base/java.net=ALL-UNNAMED"
    "--add-opens=java.base/java.nio=ALL-UNNAMED"
    "--add-opens=java.base/java.util=ALL-UNNAMED"
    "--add-opens=java.base/java.util.concurrent=ALL-UNNAMED"
    "--add-opens=java.base/java.util.concurrent.atomic=ALL-UNNAMED"
    "--add-opens=java.base/sun.nio.ch=ALL-UNNAMED"
    "--add-opens=java.base/sun.nio.cs=ALL-UNNAMED"
    "--add-opens=java.base/sun.security.action=ALL-UNNAMED"
    "--add-opens=java.base/sun.util.calendar=ALL-UNNAMED"
    "--add-opens=java.security.jgss/sun.security.krb5=ALL-UNNAMED"
)

mkdir -p "${RAW_DIR}" "$(dirname "${DATA_DIR}")"

# Record benchmark parameters for report provenance
cat > "${RAW_DIR}/run_config.txt" <<EOF
data_dir=${DATA_DIR}
num_rows=${NUM_ROWS}
num_cols=${NUM_COLS}
ram_xmx=${RAM_XMX}
evict_xmx=${EVICT_XMX}
spark_master=${SPARK_MASTER}
force_regen=${FORCE_REGEN}
asprof_dir=${ASPROF_DIR}
java_version=$(java -version 2>&1 | head -n 1)
EOF

# 1. Generate dataset once if missing or FORCE_REGEN=1
if [[ "${FORCE_REGEN}" == "1" || ! -f "${DATA_DIR}/_SUCCESS" ]]; then
    echo "=== Generating Parquet dataset at ${DATA_DIR} (rows=${NUM_ROWS}, cols=${NUM_COLS}) ==="
    rm -rf "${DATA_DIR}"
    java "${JAVA_OPENS[@]}" -Xmx4g -cp "${APP_CP}" \
        com.example.sparkcache.CacheBenchmarkApp \
        --mode=generate \
        --data-dir="${DATA_DIR}" \
        --rows="${NUM_ROWS}" \
        --cols="${NUM_COLS}" \
        --master="${SPARK_MASTER}"
    if [[ ! -f "${DATA_DIR}/_SUCCESS" ]]; then
        echo "ERROR: Dataset generation did not produce ${DATA_DIR}/_SUCCESS" >&2
        exit 1
    fi
else
    echo "=== Reusing existing dataset at ${DATA_DIR} (set FORCE_REGEN=1 to regenerate) ==="
fi

# 2. Auto-detect async-profiler CPU event mode (cpu via perf_events, else ctimer)
PROBE_DIR="$(mktemp -d /tmp/asprof_probe.XXXXXX)"
trap 'rm -rf "${PROBE_DIR}"' EXIT

cat > "${PROBE_DIR}/AsprofProbe.java" <<'JAVA'
public class AsprofProbe {
    static volatile long sink = 0;
    public static void main(String[] args) {
        long end = System.nanoTime() + 300_000_000L;
        long acc = 0;
        while (System.nanoTime() < end) {
            acc += (acc ^ 0x9e3779b97f4a7c15L) + 1;
        }
        sink = acc;
    }
}
JAVA

PROF_EVENT=""
PROF_REASON=""
PROBE_CPU_OUT="${PROBE_DIR}/cpu_probe.log"
PROBE_CPU_HTML="${PROBE_DIR}/cpu_probe.html"

set +e
java "-agentpath:${ASPROF_LIB}=start,event=cpu,file=${PROBE_CPU_HTML}" \
    "${PROBE_DIR}/AsprofProbe.java" >"${PROBE_CPU_OUT}" 2>&1
PROBE_CPU_RC=$?
set -e

if [[ "${PROBE_CPU_RC}" -eq 0 ]] \
    && [[ -s "${PROBE_CPU_HTML}" ]] \
    && ! grep -Eiq "perf_event_open|No access to perf events|Failed to initialize|\[ERROR\]|Permission denied" "${PROBE_CPU_OUT}"; then
    PROF_EVENT="cpu"
    PROF_REASON="perf_events probe succeeded"
else
    PROBE_CPU_ERR="$(tr '\n' ' ' < "${PROBE_CPU_OUT}" | sed 's/  */ /g' | cut -c1-300)"
    echo "=== event=cpu unavailable (rc=${PROBE_CPU_RC}); falling back to event=ctimer ==="
    PROBE_CTIMER_OUT="${PROBE_DIR}/ctimer_probe.log"
    PROBE_CTIMER_HTML="${PROBE_DIR}/ctimer_probe.html"
    set +e
    java "-agentpath:${ASPROF_LIB}=start,event=ctimer,file=${PROBE_CTIMER_HTML}" \
        "${PROBE_DIR}/AsprofProbe.java" >"${PROBE_CTIMER_OUT}" 2>&1
    PROBE_CTIMER_RC=$?
    set -e
    if [[ "${PROBE_CTIMER_RC}" -ne 0 ]] || [[ ! -s "${PROBE_CTIMER_HTML}" ]]; then
        echo "ERROR: Both event=cpu and event=ctimer probes failed." >&2
        echo "--- cpu probe ---" >&2
        cat "${PROBE_CPU_OUT}" >&2
        echo "--- ctimer probe ---" >&2
        cat "${PROBE_CTIMER_OUT}" >&2
        exit 1
    fi
    PROF_EVENT="ctimer"
    if [[ -n "${PROBE_CPU_ERR}" ]]; then
        PROF_REASON="fallback from cpu (rc=${PROBE_CPU_RC}: ${PROBE_CPU_ERR})"
    else
        PROF_REASON="fallback from cpu (rc=${PROBE_CPU_RC}, probe produced empty output)"
    fi
fi

echo "=== Using async-profiler event=${PROF_EVENT} (${PROF_REASON}) ==="

# Helper to convert JFR profiles using async-profiler 4.2 native jfrconv
convert_jfr() {
    local jfr_file="$1"
    local out_dir="$2"

    echo "=== Converting ${jfr_file} using ${JFRCONV_BIN} ==="
    "${JFRCONV_BIN}" --cpu -o html "${jfr_file}" "${out_dir}/cpu.html"
    "${JFRCONV_BIN}" --cpu -o collapsed "${jfr_file}" "${out_dir}/cpu.collapsed"
    "${JFRCONV_BIN}" --alloc -o html "${jfr_file}" "${out_dir}/alloc.html"
    "${JFRCONV_BIN}" --alloc -o collapsed "${jfr_file}" "${out_dir}/alloc.collapsed"

    for artifact in cpu.html cpu.collapsed alloc.html alloc.collapsed; do
        if [[ ! -s "${out_dir}/${artifact}" ]]; then
            echo "ERROR: Expected non-empty converter output ${out_dir}/${artifact}" >&2
            exit 1
        fi
    done
}

run_scenario() {
    local scenario="$1"
    local xmx="$2"
    local auto_cache="$3"
    local storage_level="$4"
    shift 4
    local extra_jvm_args=("$@")

    local scenario_dir="${RAW_DIR}/${scenario}"
    rm -rf "${scenario_dir}"
    mkdir -p "${scenario_dir}"

    echo "=== Running scenario: ${scenario} (Xmx=${xmx}, autoCache=${auto_cache}, storageLevel=${storage_level}) ==="
    java "${JAVA_OPENS[@]}" \
        "-Xmx${xmx}" \
        ${extra_jvm_args[@]+"${extra_jvm_args[@]}"} \
        "-Xlog:gc*,gc+heap=info:file=${scenario_dir}/gc.log:time,uptime,level,tags" \
        "-agentpath:${ASPROF_LIB}=start,event=${PROF_EVENT},alloc=512k,jfr,file=${scenario_dir}/profile.jfr" \
        -cp "${APP_CP}" \
        com.example.sparkcache.CacheBenchmarkApp \
        --mode=run \
        --scenario="${scenario}" \
        --auto-cache="${auto_cache}" \
        --storage-level="${storage_level}" \
        --data-dir="${DATA_DIR}" \
        --out-dir="${scenario_dir}" \
        --rows="${NUM_ROWS}" \
        --cols="${NUM_COLS}" \
        --master="${SPARK_MASTER}"

    for req in profile.jfr gc.log timings.json spark_metrics.json outputs.json; do
        if [[ ! -s "${scenario_dir}/${req}" ]]; then
            echo "ERROR: Missing or empty ${scenario_dir}/${req} after scenario ${scenario}" >&2
            exit 1
        fi
    done

    convert_jfr "${scenario_dir}/profile.jfr" "${scenario_dir}"
}

# 3. Execute the 3 scenarios in fresh separate JVMs (strictly MEMORY_ONLY / NO disk spill)
run_scenario "uncached"     "${EVICT_XMX}" "false" "NONE" \
    "-Dspark.memory.fraction=0.30" \
    "-Dspark.memory.storageFraction=0.30"
run_scenario "cached_ram"   "${RAM_XMX}"   "true"  "MEMORY_ONLY"
run_scenario "cached_evict" "${EVICT_XMX}" "true"  "MEMORY_ONLY" \
    "-Dspark.memory.fraction=0.30" \
    "-Dspark.memory.storageFraction=0.30"

# 4. Differential flamegraphs are always generated by generate_report.py from real .collapsed stacks
DIFF_GENERATOR="generate_report.py (from .collapsed stacks)"
echo "=== Differential HTML flamegraphs will be generated by ${DIFF_GENERATOR} ==="

cat > "${RAW_DIR}/profiler_mode.txt" <<EOF
event=${PROF_EVENT}
alloc=512k
reason=${PROF_REASON}
converter=jfrconv
diff_generator=${DIFF_GENERATOR}
EOF

# 5. Generate Markdown reports and differential HTML flamegraphs
echo "=== Generating reports in ${RESULTS_DIR} ==="
python3 -B "${SCRIPT_DIR}/generate_report.py" --results-dir "${RESULTS_DIR}"

# 6. Verify all expected top-level and diff artifacts exist and are non-empty
for out in \
    "${RESULTS_DIR}/summary.md" \
    "${RESULTS_DIR}/explain_diff.md" \
    "${RESULTS_DIR}/flamegraph_diff.md" \
    "${RAW_DIR}/diff_cpu_cached_ram_vs_uncached.html" \
    "${RAW_DIR}/diff_cpu_cached_evict_vs_uncached.html" \
    "${RAW_DIR}/diff_alloc_cached_ram_vs_uncached.html" \
    "${RAW_DIR}/diff_alloc_cached_evict_vs_uncached.html"; do
    if [[ ! -s "${out}" ]]; then
        echo "ERROR: Expected non-empty output ${out}" >&2
        exit 1
    fi
done

echo "=== Benchmark suite complete. See ${RESULTS_DIR}/summary.md ==="
