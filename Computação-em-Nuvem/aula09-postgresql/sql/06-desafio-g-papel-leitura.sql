-- Desafio G (complemento): um papel só de leitura para uma aplicação que consulta o banco.
-- A senha aqui é de laboratório; em produção viria de um gerenciador de segredos.
CREATE ROLE radar_leitura LOGIN PASSWORD 'leitura_lab_456';
GRANT CONNECT ON DATABASE radar TO radar_leitura;
GRANT USAGE ON SCHEMA public TO radar_leitura;
GRANT SELECT ON provas, questoes, assuntos TO radar_leitura;

SET ROLE radar_leitura;
SELECT current_user, count(*) AS questoes FROM questoes;
DELETE FROM questoes WHERE id = 1;
DROP TABLE questoes;
RESET ROLE;

SELECT current_user, count(*) AS questoes FROM questoes;
