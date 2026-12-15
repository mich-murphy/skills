FROM python:3.13.15-slim@sha256:7c61056e61ac89e852de05f3dc6fa51a6dd2181797bceed46aa725dd7cb2cd3b
COPY wheels /wheels
RUN pip install --no-index --find-links=/wheels opentelemetry-sdk==1.41.1
WORKDIR /app
COPY check.py boundaries.py /app/
USER 65534:65534
ENTRYPOINT ["python", "-IB", "/app/check.py"]
