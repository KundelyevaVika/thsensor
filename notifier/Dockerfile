# recipe for dish

FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.7 /uv /bin/uv

WORKDIR /app

COPY pyproject.toml uv.lock ./

# create guest, so commands run not from root but from guest user (prevent hacker attacks)
RUN groupadd --gid 1000 pythonista \
    && useradd --uid 1000 --gid 1000 --no-create-home pythonista \
    && uv sync --locked --no-dev --no-cache

COPY certs/ certs/
COPY src/ .

ENV PATH="/app/.venv/bin:$PATH"

USER pythonista

HEALTHCHECK \
    --interval=30s \
    --timeout=10s \
    --retries=3 \
    CMD python /app/healthcheck.py || exit 1

CMD [ "python", "main.py" ]