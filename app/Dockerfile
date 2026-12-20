# Estágio 1: Builder (instala dependências isoladas)
FROM python:3.12-slim AS builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Estágio 2: Runtime minimalista Chainguard (sem shell, nonroot, foco em zero CVEs)
FROM cgr.dev/chainguard/python:latest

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