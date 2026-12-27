FROM python:3.13-slim
COPY . /opt/holehe
RUN pip install --no-cache-dir /opt/holehe
ENTRYPOINT ["holehe"]
