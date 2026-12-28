# syntax=docker/dockerfile:1
FROM python:3.13-slim-bookworm AS base

FROM base AS build
WORKDIR /src
# Ezrian/pai, based on 3.8.1. Keep the commit and archive digest in sync.
ADD --checksum=sha256:74d16862362a341b9ce80a9591e0e46847a0f5fd6901e77b5fbd2c702c10ed11 https://codeload.github.com/Ezrian/pai/tar.gz/0575063fdde0a5c8d88422e542ec4013a2ea43c0 /tmp/pai.tar.gz
RUN tar -xzf /tmp/pai.tar.gz --strip-components=1 \
    && python -m venv /opt/pai \
    && /opt/pai/bin/pip install --no-cache-dir . \
    && /opt/pai/bin/pip check

# CI runs this target separately. The final image contains no test dependencies.
FROM build AS test
RUN /opt/pai/bin/pip install --no-cache-dir pytest pytest-asyncio pytest-mock pyyaml
RUN /opt/pai/bin/python -m pytest -q --tb=short

FROM base AS runtime
COPY --from=build /opt/pai /opt/pai
ENV PAI_CONFIG_FILE=/data/options.json
CMD ["/opt/pai/bin/pai-service"]
