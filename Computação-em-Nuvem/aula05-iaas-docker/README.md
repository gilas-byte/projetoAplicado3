# Aula 5: IaaS com Docker (Radar ENEM)

Usa o aplicativo real do Projeto Aplicado (`app/`, Streamlit), com o `Dockerfile` da raiz.

## No GitHub Codespaces

1. Crie o codespace na branch `atividades-computacao-em-nuvem` (a `main` não tem o
   `Dockerfile`): **Code > Codespaces > ... > New with options**.
2. Os dados não estão no Git (`docs/privacidade.md`, R1). Envie para `data/analytics/`
   do codespace: `dist_notas.parquet`, `dist_exata.parquet` e `dist_territorial.parquet`,
   mais os arquivos `_manifesto*.json`. Não faça commit desses arquivos.
3. No terminal: `bash Computação-em-Nuvem/aula05-iaas-docker/coletar.sh`
4. Na aba **Ports**, mantenha a visibilidade da 8080 como **Private** e abra o link com a
   sua conta do GitHub.
5. Tire os dois prints (`docker ps` no terminal e o app no navegador com a URL visível).
6. Remova o contêiner e apague o codespace:

```bash
docker stop radar-container && docker rm radar-container
```

## Cuidados

- `dist_exata.parquet` guarda frequências internas que não podem ser publicadas (R3). A
  porta encaminhada atende só o aplicativo. Não exponha a pasta de dados por outro serviço.
- Os artefatos ficam restritos à equipe, ao codespace temporário e ao projeto privado do
  Replit.
- O codespace é um ambiente temporário: a publicação oficial continua no Replit.
