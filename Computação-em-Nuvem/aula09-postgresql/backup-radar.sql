--
-- PostgreSQL database dump
--

\restrict aeHhX8cet1qZ7e2bLGBjZstiXwmz3T2r09f4xPOihi78ublztsx91twjH5zaZbe

-- Dumped from database version 16.15 (Debian 16.15-1.pgdg13+2)
-- Dumped by pg_dump version 16.15 (Debian 16.15-1.pgdg13+2)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: provas; Type: TABLE; Schema: public; Owner: radar
--

CREATE TABLE public.provas (
    id integer NOT NULL,
    ano integer NOT NULL,
    nome text NOT NULL
);


ALTER TABLE public.provas OWNER TO radar;

--
-- Name: provas_id_seq; Type: SEQUENCE; Schema: public; Owner: radar
--

CREATE SEQUENCE public.provas_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.provas_id_seq OWNER TO radar;

--
-- Name: provas_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: radar
--

ALTER SEQUENCE public.provas_id_seq OWNED BY public.provas.id;


--
-- Name: questoes; Type: TABLE; Schema: public; Owner: radar
--

CREATE TABLE public.questoes (
    id integer NOT NULL,
    prova_id integer NOT NULL,
    assunto text NOT NULL,
    enunciado text NOT NULL,
    dificuldade text,
    CONSTRAINT questoes_dificuldade_check CHECK ((dificuldade = ANY (ARRAY['baixa'::text, 'média'::text, 'alta'::text])))
);


ALTER TABLE public.questoes OWNER TO radar;

--
-- Name: questoes_id_seq; Type: SEQUENCE; Schema: public; Owner: radar
--

CREATE SEQUENCE public.questoes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.questoes_id_seq OWNER TO radar;

--
-- Name: questoes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: radar
--

ALTER SEQUENCE public.questoes_id_seq OWNED BY public.questoes.id;


--
-- Name: provas id; Type: DEFAULT; Schema: public; Owner: radar
--

ALTER TABLE ONLY public.provas ALTER COLUMN id SET DEFAULT nextval('public.provas_id_seq'::regclass);


--
-- Name: questoes id; Type: DEFAULT; Schema: public; Owner: radar
--

ALTER TABLE ONLY public.questoes ALTER COLUMN id SET DEFAULT nextval('public.questoes_id_seq'::regclass);


--
-- Data for Name: provas; Type: TABLE DATA; Schema: public; Owner: radar
--

COPY public.provas (id, ano, nome) FROM stdin;
1	2025	ENEM regular
2	2024	ENEM regular
\.


--
-- Data for Name: questoes; Type: TABLE DATA; Schema: public; Owner: radar
--

COPY public.questoes (id, prova_id, assunto, enunciado, dificuldade) FROM stdin;
2	1	Matemática	Questão demonstrativa sobre funções	alta
3	2	Ecologia	Questão demonstrativa sobre cadeias alimentares	baixa
1	1	Ecologia	Questão demonstrativa sobre ecossistemas	baixa
\.


--
-- Name: provas_id_seq; Type: SEQUENCE SET; Schema: public; Owner: radar
--

SELECT pg_catalog.setval('public.provas_id_seq', 33, true);


--
-- Name: questoes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: radar
--

SELECT pg_catalog.setval('public.questoes_id_seq', 36, true);


--
-- Name: provas provas_pkey; Type: CONSTRAINT; Schema: public; Owner: radar
--

ALTER TABLE ONLY public.provas
    ADD CONSTRAINT provas_pkey PRIMARY KEY (id);


--
-- Name: questoes questoes_pkey; Type: CONSTRAINT; Schema: public; Owner: radar
--

ALTER TABLE ONLY public.questoes
    ADD CONSTRAINT questoes_pkey PRIMARY KEY (id);


--
-- Name: questoes questoes_prova_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: radar
--

ALTER TABLE ONLY public.questoes
    ADD CONSTRAINT questoes_prova_id_fkey FOREIGN KEY (prova_id) REFERENCES public.provas(id);


--
-- PostgreSQL database dump complete
--

\unrestrict aeHhX8cet1qZ7e2bLGBjZstiXwmz3T2r09f4xPOihi78ublztsx91twjH5zaZbe

