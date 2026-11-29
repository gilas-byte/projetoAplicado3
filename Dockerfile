# Radar ENEM (app Streamlit do Projeto Aplicado) para o laboratorio de IaaS da Aula 5.
# A publicacao oficial continua no Replit (.replit); este arquivo nao a altera.
#
# Os artefatos de data/analytics/ NAO entram na imagem (docs/privacidade.md, R1 e R3).
# Eles sao montados como volume somente leitura:
#   docker build -t radar-enem-app .
#   docker run -d -p 8080:8501 -v "$PWD/data/analytics:/app/data/analytics:ro" \
#     --name radar-container radar-enem-app
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY .streamlit/config.toml .streamlit/config.toml
COPY app app
COPY scripts scripts

# Versao mostrada no rodape do app e no rotulo da imagem (Aula 7). Fica depois do
# pip install para que trocar a versao nao reinstale as dependencias:
#   docker build --build-arg RADAR_VERSAO=v3 -t radar-enem-app:v3 .
ARG RADAR_VERSAO=""
ENV RADAR_VERSAO=${RADAR_VERSAO}
LABEL org.opencontainers.image.version=${RADAR_VERSAO}

RUN useradd --create-home radar
USER radar

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health', timeout=4)"

CMD ["streamlit", "run", "app/app.py", "--server.address", "0.0.0.0", "--server.port", "8501", \
     "--server.headless", "true", "--server.fileWatcherType", "none"]
