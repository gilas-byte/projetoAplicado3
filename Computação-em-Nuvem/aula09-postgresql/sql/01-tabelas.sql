-- Passo 5 do roteiro: duas tabelas relacionadas (dados fictícios).
CREATE TABLE provas (
  id SERIAL PRIMARY KEY,
  ano INTEGER NOT NULL,
  nome TEXT NOT NULL
);

CREATE TABLE questoes (
  id SERIAL PRIMARY KEY,
  prova_id INTEGER NOT NULL REFERENCES provas(id),
  assunto TEXT NOT NULL,
  enunciado TEXT NOT NULL,
  dificuldade TEXT CHECK (
    dificuldade IN ('baixa', 'média', 'alta')
  )
);

\d provas
\d questoes
