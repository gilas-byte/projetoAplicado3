-- Passo 7 do roteiro: cada tabela e depois o JOIN.
SELECT * FROM provas;
SELECT * FROM questoes;

SELECT q.id, p.ano, q.assunto, q.dificuldade
FROM questoes AS q
JOIN provas AS p ON p.id = q.prova_id
ORDER BY p.ano DESC, q.assunto;
