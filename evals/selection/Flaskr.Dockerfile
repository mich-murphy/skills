FROM python:3.13.15-slim@sha256:7c61056e61ac89e852de05f3dc6fa51a6dd2181797bceed46aa725dd7cb2cd3b
COPY wheels /wheels
RUN pip install --no-index --find-links=/wheels Flask==3.1.2 opentelemetry-sdk==1.41.1 pytest==8.4.2
COPY source.tar.gz /src/
RUN cd /src && echo '41fb36e5e022870ff304336f7f6bc1e69b5927f448da2f62e2a15d9319b99d09  source.tar.gz' | sha256sum -c - && tar xzf source.tar.gz --strip-components=2 flask-2c1b30d0503cfb064f1cb252e6614a06915a362a/examples/tutorial
COPY flaskr_trial.py /src/
USER 65534:65534
WORKDIR /tmp
ENTRYPOINT ["python", "-IB", "/src/flaskr_trial.py"]
