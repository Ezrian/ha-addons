# syntax=docker/dockerfile:1
FROM python:3.13-slim-bookworm AS base

FROM base AS build
WORKDIR /src
# Ezrian/pai, based on 3.8.1. Keep the commit and archive digest in sync.
ADD --checksum=sha256:3de0975345ac3054c18c1229669c2dbbb1a86042650a5e04d667cf485e92907b https://codeload.github.com/Ezrian/pai/tar.gz/69cd3f69e213b3c52b9ef6509ff163f84dc8acbf /tmp/pai.tar.gz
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
ENV PAI_ENHANCED_VERSION=3.8.1-beta.10
CMD ["/opt/pai/bin/pai-service"]
