# Replace/extend this runtime with each model's licensed dependencies.
FROM python:3.15-slim
WORKDIR /app
COPY pyproject.toml ./
COPY src ./src
RUN pip install --no-cache-dir . && useradd --uid 10001 --create-home runner
COPY examples ./examples
USER runner
ENTRYPOINT ["firebench"]
CMD ["validate", "examples/run.json"]
