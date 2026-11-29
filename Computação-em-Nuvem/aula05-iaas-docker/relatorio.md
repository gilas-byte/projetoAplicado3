# Aula 5: Relatório sintético

Integrantes: Guilherme da Silva Anselmo, Vinícius Joacir dos Anjos, Samuel Silva de Rezende.

O Radar ENEM (aplicativo Streamlit do Projeto Aplicado) foi executado em um contêiner
Docker em um servidor do GitHub Codespaces com o sistema operacional [SO], [RAM TOTAL]
de memória. O contêiner `radar-container`, criado a partir da imagem `radar-enem-app`,
usou [RAM NO INÍCIO] logo após subir e [RAM APÓS AS PÁGINAS] depois de abrir as páginas
Início e Recorte territorial. A porta 8501 do contêiner foi mapeada na porta 8080 do
servidor (`-p 8080:8501`) e publicada pela aba Ports. Os dados agregados foram montados
como volume somente leitura e não fazem parte da imagem nem do repositório.

Repositório: https://github.com/gilas-byte/projetoAplicado3/tree/atividades-computacao-em-nuvem
