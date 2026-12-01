# Custos, riscos de cobrança e contenção (item 7)

Checklist Unificado de Computação em Nuvem, item 7 (planilha de custos mensais, riscos de
cobrança inesperada e medidas de contenção; EaD 5). A planilha está em
[`custos.tsv`](custos.tsv) (valores separados por tabulação; abre em qualquer planilha). Valores reais conferidos no painel do Replit em
30/11/2026 (prints 07 a 11 de `docs/deploy/evidencias/painel-2026-11-30/`).

## 1. Custo real e projeção

| Item | Ciclo de 06/11 a 05/12/2026 (real) | Mês cheio (projeção) |
| --- | --- | --- |
| VM sempre ativa (Reserved VM compartilhada, 0,5 vCPU, 2 GiB), US$ 0,0208 por hora | US$ 5,57 (267,88 h, desde 19/11) | US$ 15,18 (730 h) |
| Agent do Replit (configurar e conferir a publicação) | US$ 1,53 | US$ 0 a 2 (só quando há republicação) |
| Tráfego para os visitantes, US$ 0,05 por GiB | US$ 0,17 (3,36 GiB) | cerca de US$ 0,25 |
| Armazenamento | US$ 0,00 | US$ 0,00 |
| **Total do Radar ENEM** | **US$ 7,27** | **cerca de US$ 15,4 a 17,4** |

Desde 19/11, o gasto diário ficou em cerca de US$ 0,52 (print 07), o que confirma a
estimativa de cerca de US$ 15 por mês feita em 16/11 (`docs/av6/nuvem.md`, seção 6).

**Quem paga.** O plano Replit Core do PO tem preço de tabela de US$ 20 por mês
(print 10), mas custa US$ 10 com o desconto de estudante (print 11) e inclui os mesmos US$ 20 de
créditos de uso. No ciclo, a conta inteira gastou US$ 8,79 e
restam US$ 11,21 (print 07). O custo da VM cabe nos créditos: **para a equipe, o custo
adicional é zero enquanto existir a assinatura do PO**. Esse condicionante é um risco
(seção 3).

## 2. Revisão da estimativa da AV1

| | Plano de Trabalho (AV1) | Produção real |
| --- | --- | --- |
| Hospedagem | Camada gratuita (Streamlit Community Cloud ou Hugging Face Spaces) | Replit, Reserved VM compartilhada |
| Custo previsto | R$ 0,00 | cerca de US$ 15 por mês, coberto por créditos |
| Motivo da mudança | — | As camadas gratuitas publicam a partir do repositório e exporiam os artefatos, que não podem ir para o Git (R1, ADR-001). O Replit aceita os artefatos fora do Git num projeto privado, e a Reserved VM evita a partida a frio do Autoscale (DL-06 e DL-08) |

## 3. Riscos de cobrança inesperada

| Risco | Gatilho | Impacto | Contenção |
| --- | --- | --- | --- |
| VM esquecida ligada depois da avaliação | Ninguém desliga a publicação | cerca de US$ 15 por mês sem uso | DL-11 define quando desligar; `RUNBOOK.md`, seção 12, diz como |
| Troca para VM dedicada ou maior | Falta de memória (DL-12) | De US$ 15 para cerca de US$ 35 por mês | DL-12: primeiro compactar os artefatos na v1.1; trocar só com DL nova |
| Uso do Agent do Replit | Prompts longos ou repetidos | US$ 1,53 no ciclo; pode crescer | Agent só com prompt fechado e sem alterar código (DL-08, item 4); "corrigir automaticamente" **desligado** (print 03) |
| Recarga automática de créditos | Ligar a opção | Gasto além dos créditos sem perceber | **Desativada** (print 10): sem ela, o gasto não passa dos créditos sem ação do PO |
| Autoscale sem revisão | Mudar o tipo de publicação | Custo por requisição e partida a frio | Mudar o tipo exige cancelar e publicar de novo (print 03); decisão por DL |
| Fim da assinatura do PO | PO cancela o Core ou sai do projeto | O app sai do ar | O passo a passo de recriação em outra conta está em `docs/deploy/replit.md` (RTO de 30 a 60 min) |
| Outro projeto na mesma conta | Publicação Autoscale "Neo Trajetória" (outro projeto do PO) | US$ 1,52 no ciclo, dividindo os mesmos créditos | Fora do escopo do Radar ENEM; acompanhada no painel de Uso por projeto (print 09) |

## 4. Acompanhamento

- **Semanal:** painel de Uso (por recurso e por projeto), até o desligamento.
- **Alerta:** não há alerta de gasto configurado nas telas de Uso e Faturamento. O teto de
  US$ 20 com aviso em 70% (US$ 14) proposto na Aula 13 fica como **proposta**; a contenção
  ativa é a recarga automática desligada, que impede gastar além dos créditos sem ação do
  PO.
