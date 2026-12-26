FROM maven:3.9.9-eclipse-temurin-17

ARG ASPROF_VERSION=4.2
ARG ASPROF_URL=https://github.com/async-profiler/async-profiler/releases/download/v${ASPROF_VERSION}/async-profiler-${ASPROF_VERSION}-linux-x64.tar.gz

ENV ASPROF_DIR=/opt/async-profiler

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        python3 \
        tar \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p "${ASPROF_DIR}" \
    && curl -fsSL --retry 3 --retry-delay 2 "${ASPROF_URL}" -o /tmp/async-profiler.tar.gz \
    && tar -xzf /tmp/async-profiler.tar.gz -C "${ASPROF_DIR}" --strip-components=1 \
    && rm -f /tmp/async-profiler.tar.gz \
    && test -f "${ASPROF_DIR}/lib/libasyncProfiler.so" \
    && test -x "${ASPROF_DIR}/bin/jfrconv" \
    && "${ASPROF_DIR}/bin/jfrconv" --help >/dev/null

WORKDIR /workspace

COPY pom.xml /workspace/pom.xml
RUN mvn -B dependency:go-offline

COPY src /workspace/src
COPY scripts /workspace/scripts
RUN chmod +x /workspace/scripts/run_benchmarks.sh \
    && mvn -B package -DskipTests \
    && test -f /workspace/target/cache-spark-fail-1.0.0.jar \
    && test -d /workspace/target/lib

ENTRYPOINT ["/workspace/scripts/run_benchmarks.sh"]
