# Estágio 1: Builder (instala dependências isoladas)
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14 AS builder

WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir --require-hashes --prefix=/install -r requirements.lock

# Estágio 2: Runtime minimalista Chainguard (sem shell, nonroot, foco em zero CVEs)
FROM cgr.dev/chainguard/python:latest@sha256:1dca1874f8172e0dcd241189a0677e59295b9615983dd29eed68a012d33d3613

WORKDIR /app

# Copia apenas os pacotes instalados no builder
COPY --from=builder /install /usr/local
# Copia o código da aplicação (somente leitura para o usuário nonroot)
COPY --chown=nonroot:nonroot app.py .

ENV PYTHONPATH=/usr/local/lib/python3.12/site-packages
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

USER nonroot

EXPOSE 5000

CMD ["app.py"]