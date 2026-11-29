# Aula 5: IaaS com Docker (Radar ENEM)

Usa o aplicativo real do Projeto Aplicado (`app/`, Streamlit), com o `Dockerfile` da raiz.

## No GitHub Codespaces

1. Crie o codespace na branch `atividades-computacao-em-nuvem` (a `main` não tem o
   `Dockerfile`): **Code > Codespaces > ... > New with options**.
2. Os dados não estão no Git (`docs/privacidade.md`, R1). Envie para `data/analytics/`
   do codespace: `dist_notas.parquet`, `dist_exata.parquet` e `dist_territorial.parquet`,
   mais os arquivos `_manifesto*.json`. Não faça commit desses arquivos.
3. No terminal: `bash Computação-em-Nuvem/aula05-iaas-docker/coletar.sh`
4. Na aba **Ports**, mude a visibilidade da 8080 para **Public** e abra o link.
5. Tire os dois prints (`docker ps` no terminal e o app no navegador com a URL visível).
6. Volte a porta para **Private**, remova o contêiner e apague o codespace:

```bash
docker stop radar-container && docker rm radar-container
```

## Cuidados

- `dist_exata.parquet` guarda frequências internas que não podem ser publicadas (R3). A
  porta pública expõe só o aplicativo. Não exponha a pasta de dados por outro serviço.
- O codespace é um ambiente temporário: a publicação oficial continua no Replit.
