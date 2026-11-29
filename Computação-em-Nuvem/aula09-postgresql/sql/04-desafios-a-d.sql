-- Desafios A a D do roteiro. C e D devem falhar: o erro é o resultado esperado.

-- A: filtro
SELECT * FROM questoes
WHERE assunto = 'Ecologia';

-- B: atualização (conferir o id antes e depois)
SELECT * FROM questoes WHERE id = 1;
UPDATE questoes
SET dificuldade = 'baixa'
WHERE id = 1;
SELECT * FROM questoes WHERE id = 1;

-- C: integridade referencial (prova 999 não existe)
INSERT INTO questoes
  (prova_id, assunto, enunciado, dificuldade)
VALUES
  (999, 'Teste', 'Registro inválido', 'baixa');

-- D: restrição NOT NULL
INSERT INTO questoes (prova_id, assunto, enunciado)
VALUES (1, NULL, 'Teste de campo obrigatório');

-- Extra: a restrição CHECK de dificuldade
INSERT INTO questoes (prova_id, assunto, enunciado, dificuldade)
VALUES (1, 'Teste', 'Dificuldade fora da lista', 'difícil');

-- Extra: uma prova com questões não pode ser apagada
DELETE FROM provas WHERE id = 1;

-- Nenhuma das tentativas inválidas gravou registro
SELECT count(*) AS total_questoes FROM questoes;
