FROM gcc:13-bookworm AS cpp-builder
WORKDIR /build
COPY sim/bdestone_bridge.cpp ./
RUN g++ -std=c++20 -O3 -Wall -Wextra -DBDE_HEADLESS_ONLY bdestone_bridge.cpp -pthread -o bdestone_bridge_headless \
    && ./bdestone_bridge_headless 5570 --self-test

FROM python:3.12-slim-bookworm
WORKDIR /app
COPY --from=cpp-builder /build/bdestone_bridge_headless /usr/local/bin/bdestone_bridge_headless
COPY pyproject.toml README.md LICENSE ./
COPY src/ ./src/
RUN pip install --no-cache-dir -e .

EXPOSE 8080/tcp 8765/tcp 5570/udp
CMD ["bdestone", "serve", "--http-host", "0.0.0.0", "--http-port", "8080", "--udp-host", "bdestone-bridge", "--udp-port", "5570", "--ws-port", "8765"]
