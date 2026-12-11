--
-- PostgreSQL database dump
--

\restrict 6gBqB4HgrxWDSmz2r9LTM279sXI7uTcnz3FQ8bOIQoQafAbbvG5CRmzizBfijNE

-- Dumped from database version 18.6 (Homebrew)
-- Dumped by pg_dump version 18.6 (Homebrew)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: vector; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS vector WITH SCHEMA public;


--
-- Name: EXTENSION vector; Type: COMMENT; Schema: -; Owner: -
--

COMMENT ON EXTENSION vector IS 'vector data type and ivfflat and hnsw access methods';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: ai_content_vectors; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_content_vectors (
    id bigint NOT NULL,
    document_id bigint NOT NULL,
    chunk_index integer NOT NULL,
    chunk_text text NOT NULL,
    token_count integer,
    model_name character varying(100) NOT NULL,
    embedding public.vector(1024) NOT NULL,
    search_vector tsvector,
    content_hash character varying(64),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    embedding_dim integer DEFAULT 1024 NOT NULL
);


--
-- Name: ai_content_vectors_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.ai_content_vectors_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: ai_content_vectors_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.ai_content_vectors_id_seq OWNED BY public.ai_content_vectors.id;


--
-- Name: ai_documents; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ai_documents (
    id bigint NOT NULL,
    class_level integer NOT NULL,
    subject character varying(150) NOT NULL,
    chapter_id character varying(100) NOT NULL,
    lesson_id character varying(100),
    document_type character varying(30) NOT NULL,
    book_title text,
    chapter_title text,
    lesson_title text,
    source_path text NOT NULL,
    source_pdf_pages text,
    content_hash character varying(64) NOT NULL,
    language character varying(20),
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    source_text text,
    is_edited boolean DEFAULT false NOT NULL
);


--
-- Name: ai_documents_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.ai_documents_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: ai_documents_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.ai_documents_id_seq OWNED BY public.ai_documents.id;


--
-- Name: chat_messages; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.chat_messages (
    id bigint NOT NULL,
    session_id bigint NOT NULL,
    role character varying(20) NOT NULL,
    message text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT chat_messages_role_check CHECK (((role)::text = ANY ((ARRAY['user'::character varying, 'assistant'::character varying])::text[])))
);


--
-- Name: chat_messages_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.chat_messages_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: chat_messages_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.chat_messages_id_seq OWNED BY public.chat_messages.id;


--
-- Name: chat_sessions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.chat_sessions (
    id bigint NOT NULL,
    student_id bigint NOT NULL,
    session_title text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: chat_sessions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.chat_sessions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: chat_sessions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.chat_sessions_id_seq OWNED BY public.chat_sessions.id;


--
-- Name: student_profiles; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.student_profiles (
    id bigint NOT NULL,
    student_id character varying(100) NOT NULL,
    student_name character varying(255),
    class_level integer NOT NULL,
    preferred_language character varying(20) DEFAULT 'bangla'::character varying NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT student_profiles_class_level_check CHECK ((class_level = ANY (ARRAY[6, 7, 8])))
);


--
-- Name: student_profiles_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.student_profiles_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: student_profiles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.student_profiles_id_seq OWNED BY public.student_profiles.id;


--
-- Name: ai_content_vectors id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_content_vectors ALTER COLUMN id SET DEFAULT nextval('public.ai_content_vectors_id_seq'::regclass);


--
-- Name: ai_documents id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_documents ALTER COLUMN id SET DEFAULT nextval('public.ai_documents_id_seq'::regclass);


--
-- Name: chat_messages id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_messages ALTER COLUMN id SET DEFAULT nextval('public.chat_messages_id_seq'::regclass);


--
-- Name: chat_sessions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_sessions ALTER COLUMN id SET DEFAULT nextval('public.chat_sessions_id_seq'::regclass);


--
-- Name: student_profiles id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.student_profiles ALTER COLUMN id SET DEFAULT nextval('public.student_profiles_id_seq'::regclass);


--
-- Name: ai_content_vectors ai_content_vectors_document_id_chunk_index_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_content_vectors
    ADD CONSTRAINT ai_content_vectors_document_id_chunk_index_key UNIQUE (document_id, chunk_index);


--
-- Name: ai_content_vectors ai_content_vectors_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_content_vectors
    ADD CONSTRAINT ai_content_vectors_pkey PRIMARY KEY (id);


--
-- Name: ai_documents ai_documents_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_documents
    ADD CONSTRAINT ai_documents_pkey PRIMARY KEY (id);


--
-- Name: ai_documents ai_documents_source_path_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_documents
    ADD CONSTRAINT ai_documents_source_path_key UNIQUE (source_path);


--
-- Name: chat_messages chat_messages_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_messages
    ADD CONSTRAINT chat_messages_pkey PRIMARY KEY (id);


--
-- Name: chat_sessions chat_sessions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_sessions
    ADD CONSTRAINT chat_sessions_pkey PRIMARY KEY (id);


--
-- Name: student_profiles student_profiles_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.student_profiles
    ADD CONSTRAINT student_profiles_pkey PRIMARY KEY (id);


--
-- Name: student_profiles student_profiles_student_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.student_profiles
    ADD CONSTRAINT student_profiles_student_id_key UNIQUE (student_id);


--
-- Name: ai_content_vectors_document_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_content_vectors_document_idx ON public.ai_content_vectors USING btree (document_id);


--
-- Name: ai_content_vectors_hnsw_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_content_vectors_hnsw_idx ON public.ai_content_vectors USING hnsw (embedding public.vector_cosine_ops);


--
-- Name: ai_content_vectors_search_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_content_vectors_search_idx ON public.ai_content_vectors USING gin (search_vector);


--
-- Name: ai_documents_class_subject_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ai_documents_class_subject_idx ON public.ai_documents USING btree (class_level, subject);


--
-- Name: chat_messages_session_created_idx; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX chat_messages_session_created_idx ON public.chat_messages USING btree (session_id, created_at);


--
-- Name: ai_content_vectors ai_content_vectors_document_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ai_content_vectors
    ADD CONSTRAINT ai_content_vectors_document_id_fkey FOREIGN KEY (document_id) REFERENCES public.ai_documents(id) ON DELETE CASCADE;


--
-- Name: chat_messages chat_messages_session_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_messages
    ADD CONSTRAINT chat_messages_session_id_fkey FOREIGN KEY (session_id) REFERENCES public.chat_sessions(id) ON DELETE CASCADE;


--
-- Name: chat_sessions chat_sessions_student_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chat_sessions
    ADD CONSTRAINT chat_sessions_student_id_fkey FOREIGN KEY (student_id) REFERENCES public.student_profiles(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict 6gBqB4HgrxWDSmz2r9LTM279sXI7uTcnz3FQ8bOIQoQafAbbvG5CRmzizBfijNE
