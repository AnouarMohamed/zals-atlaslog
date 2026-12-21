FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DB_SSLROOTCERT=/etc/ssl/certs/ca-certificates.crt
RUN groupadd --gid 10001 atlasapp && useradd --uid 10001 --gid 10001 --no-create-home atlasapp
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY root.cert.pem /usr/local/share/ca-certificates/atlaslog-root.crt
RUN update-ca-certificates
COPY app.py ./
USER 10001:10001
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--worker-tmp-dir", "/tmp", "app:app"]
