FROM skill-flaskr
USER root
RUN rm /src/flaskr_trial.py /src/source.tar.gz && mkdir /work && chmod 755 /work
USER 65534:65534
ENV PYTHONDONTWRITEBYTECODE=1 HOME=/tmp
WORKDIR /work
ENTRYPOINT ["python", "-IB"]
