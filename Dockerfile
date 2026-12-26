FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    HUB_DB_PATH=/data/household.db \
    HUB_PORT=8080

RUN useradd --create-home --uid 1000 hub && mkdir /data && chown hub:hub /data
WORKDIR /srv/hub

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
RUN chown -R hub:hub /srv/hub
USER hub

EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request,os;urllib.request.urlopen('http://127.0.0.1:%s/healthz' % os.environ.get('HUB_PORT','8080'),timeout=4)"

CMD ["python", "app/main.py"]
