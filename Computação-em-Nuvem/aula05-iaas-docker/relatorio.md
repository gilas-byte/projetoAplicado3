# Aula 5: Relatório sintético

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

O Radar ENEM (aplicativo Streamlit do Projeto Aplicado) foi executado em um contêiner
Docker em um servidor do GitHub Codespaces com Ubuntu 24.04.5 LTS, 7,8 GiB de memória
RAM e 32 GB de disco, em 29/11/2026. O contêiner `radar-container`, criado a partir da
imagem `radar-enem-app`, usou 63,9 MiB de RAM logo após iniciar. Esse consumo cresce
quando as páginas são abertas: no teste local, a página inicial levou o contêiner a
153 MiB e o Recorte territorial a 1,17 GiB. A porta 8501 do contêiner foi mapeada na
porta 8080 do servidor (`-p 8080:8501`) e publicada pela aba Ports. Os dados agregados
foram montados como volume somente leitura e não fazem parte da imagem nem do
repositório.

Exceção temporária: nesta execução de 29/11/2026, os artefatos de dados foram enviados ao
codespace e a porta 8080 foi publicada pela aba Ports para registrar a evidência. Nas
próximas execuções a porta fica privada.

Repositório: https://github.com/gilas-byte/projetoAplicado3/tree/atividades-computacao-em-nuvem
