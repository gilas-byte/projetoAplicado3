# Painel do Replit em 30/11/2026

Capturas do painel da conta e da publicação do Radar ENEM (prints 01 a 18) e da segurança da
conta do PO no GitHub (print 19), tiradas em 30/11/2026, entre
14:50 e 15:30 (horário de Brasília), só com leitura: nenhuma configuração foi alterada. A
publicação estava no build `ae45ab86` (código `c212a7f`, v1.0.1).

Antes de entrar no repositório, três trechos foram cobertos com uma tarja cinza: os
dígitos finais do cartão (print 10), o e-mail do PO (print 12) e os endereços de rede
interno e externo da VM que o Streamlit escreve no log (print 4). Nenhuma imagem mostra
senha, token, chave ou segredo.

| Print | O que mostra | Item do checklist |
| --- | --- | --- |
| `01-publicacao-visao-geral.jpg` | Publicação **Ao vivo**, região South America, 0,5 vCPU / 2 GiB RAM, compartilhamento público do app e histórico de publicações | 13, 14 |
| `02-publicacao-configuracoes-a.jpg` | E-mail de tempo de atividade **ligado**, alertas de monitoramento **ligados**, recarga automática não configurada | 6, 7 |
| `03-publicacao-configuracoes-b.jpg` | Corrigir automaticamente desligado, bloquear vulnerabilidades críticas ligado, análises, widget de feedback e selo **desligados** | 2, 4 |
| `04-publicacao-registros.jpg` | Aba Registros: `healthcheck failed` durante a partida e `Uvicorn server started` | 5 |
| `05-monitoramento-http-latencia.jpg` | Status HTTP em 24 h e histograma das durações das requisições na semana | 5, 9 |
| `06-monitoramento-cpu-memoria-6h.jpg` | CPU (cerca de 8%, picos na partida) e memória (cerca de 1.890 MiB de 2 GiB) nas últimas 6 horas | 5, 8, 12 (DL-12) |
| `07-uso-resumo.jpg` | Uso da conta no ciclo de 06/11 a 05/12: US$ 8,79 gastos, US$ 11,21 restantes, gasto diário | 7 |
| `08-uso-por-recurso.jpg` | Custo por recurso: VM sempre ativa (267,88 h, US$ 5,57), Agent (US$ 1,53), tráfego (3,36 GiB, US$ 0,17) | 7 |
| `09-uso-por-projeto.jpg` | Custo por projeto: projetoAplicado3 US$ 7,27; Neo Trajetória (outro projeto do PO) US$ 1,52 | 7, 18 |
| `10-faturamento-plano.jpg` | Plano Replit Core (preço de tabela US$ 20 por mês) e recarga automática **desativada** | 7 |
| `11-faturamento-recibos.jpg` | Recibos do plano (US$ 10,00 por mês, com o desconto de estudante) | 7 |
| `12-replit-colaboradores.jpg` | Espaço de trabalho "Projeto Aplicado 3 - Radar Enem": um único membro (PO, administrador) e nenhum convidado | 4 |
| `13-app-inicio-visao-simples.jpg` | App de ponta a ponta: Matemática 650 em 2022, 81,4%, barra desenhada e rodapé `c212a7f` | 13 |
| `14-app-inicio-visao-tecnica.jpg` | Visão técnica da mesma consulta, com o histograma da distribuição | 13 |
| `15-app-territorial-resultado.jpg` | Consulta representativa (item 9): Recorte territorial, SC, Matemática 650: SC 76,4%, Sul 77,8%, Brasil 81,4% | 9, 13 |
| `16-app-territorial-barras.jpg` | Visão simples do territorial com as três barras | 13 |
| `17-conta-avancado-autenticacao.png` | Configurações da conta, Avançado: SSO SAML, provisionamento de membros e logs de auditoria exigem o plano Enterprise (captura do PO) | 4 |
| `18-conta-avancado-seguranca-privacidade.png` | Configurações de segurança e de privacidade da conta (auto-proteção de dependências, verificação de segurança obrigatória, publicações privadas), também do plano Enterprise (captura do PO) | 4 |
| `19-github-2fa-po.png` | GitHub do PO (`kiraabin`), Senha e autenticação: autenticação em dois fatores com **aplicativo autenticador configurado** e códigos de recuperação já visualizados (nenhum código, QR code ou e-mail aparece) | 4 |
