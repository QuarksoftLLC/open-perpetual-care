# Stdlib-only app: the base image is the entire dependency surface.
FROM python:3.12-slim

# Run unprivileged. /data must exist AND be owned by this uid in the image: when
# Docker first creates the named volume it seeds ownership from the image's
# directory. Without this the volume lands root-owned 0755, the app cannot
# append to submissions.jsonl, and every RSVP fails with a 500.
RUN useradd --system --uid 10001 --create-home --home-dir /home/app app \
 && mkdir -p /data && chown 10001:10001 /data
WORKDIR /app
COPY app.py /app/app.py

ENV PORT=8080 DATA_DIR=/data PYTHONUNBUFFERED=1
EXPOSE 8080
VOLUME ["/data"]
USER app

HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD python3 -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/api/health',timeout=3).status==200 else 1)"

CMD ["python3", "/app/app.py"]
