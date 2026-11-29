-- Desafio F: tabela assuntos, ligada a questoes por chave estrangeira.
-- A coluna de texto questoes.assunto é mantida para não quebrar as consultas
-- do roteiro; numa migração real ela seria removida depois que tudo usasse assunto_id.
BEGIN;

CREATE TABLE assuntos (
  id SERIAL PRIMARY KEY,
  nome TEXT NOT NULL UNIQUE,
  area TEXT NOT NULL
);

INSERT INTO assuntos (nome, area) VALUES
  ('Ecologia', 'Ciências da Natureza'),
  ('Matemática', 'Matemática');

ALTER TABLE questoes ADD COLUMN assunto_id INTEGER REFERENCES assuntos(id);

UPDATE questoes AS q
SET assunto_id = a.id
FROM assuntos AS a
WHERE a.nome = q.assunto;

ALTER TABLE questoes ALTER COLUMN assunto_id SET NOT NULL;

COMMIT;

\d questoes

-- Questões por assunto e área, agora por chave e não por texto
SELECT a.area, a.nome AS assunto, count(q.id) AS questoes
FROM assuntos AS a
LEFT JOIN questoes AS q ON q.assunto_id = a.id
GROUP BY a.area, a.nome
ORDER BY a.area, a.nome;

-- O mesmo assunto não pode ser cadastrado duas vezes (UNIQUE)
INSERT INTO assuntos (nome, area) VALUES ('Ecologia', 'Ciências da Natureza');
