-- Ler e pensar: progresso guardado online, por código da família.
-- Colar no SQL Editor do Supabase e carregar em Run. Pode correr-se mais do que uma vez.
--
-- A tabela fica fechada: RLS ligado e nenhuma política, por isso a chave publicável do site não lhe toca.
-- Só as três funções abaixo leem, gravam e apagam, e pedem o código da família (16 letras e algarismos, cerca de 80 bits).
-- O código não fica guardado: a linha é identificada pelo sha-256 do código.

create table if not exists public.lep_progresso (
  id text primary key,                      -- sha-256 do código da família, em hexadecimal
  dados jsonb not null,                     -- a cópia do progresso: nome, estrelas e resultados
  atualizado timestamptz not null default now()
);

alter table public.lep_progresso enable row level security;
revoke all on table public.lep_progresso from public, anon, authenticated;

create or replace function public.lep_ler(codigo text)
returns jsonb
language sql
stable
security definer
set search_path = public, pg_temp
as $$
  select dados
  from public.lep_progresso
  where length(codigo) between 16 and 64
    and id = encode(sha256(convert_to(codigo, 'UTF8')), 'hex');
$$;

create or replace function public.lep_guardar(codigo text, dados jsonb)
returns timestamptz
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  agora timestamptz := now();
begin
  if codigo is null or length(codigo) not between 16 and 64 then
    raise exception 'codigo invalido';
  end if;
  if dados is null or jsonb_typeof(dados) <> 'object' or dados->>'app' is distinct from 'lerepensar'
     or pg_column_size(dados) > 1000000 then
    raise exception 'dados invalidos';
  end if;
  insert into public.lep_progresso (id, dados, atualizado)
  values (encode(sha256(convert_to(codigo, 'UTF8')), 'hex'), dados, agora)
  on conflict (id) do update set dados = excluded.dados, atualizado = agora;
  return agora;
end;
$$;

create or replace function public.lep_apagar(codigo text)
returns boolean
language sql
security definer
set search_path = public, pg_temp
as $$
  with apagada as (
    delete from public.lep_progresso
    where length(codigo) between 16 and 64
      and id = encode(sha256(convert_to(codigo, 'UTF8')), 'hex')
    returning 1
  )
  select exists (select 1 from apagada);
$$;

revoke all on function public.lep_ler(text) from public, anon, authenticated;
revoke all on function public.lep_guardar(text, jsonb) from public, anon, authenticated;
revoke all on function public.lep_apagar(text) from public, anon, authenticated;
grant execute on function public.lep_ler(text) to anon;
grant execute on function public.lep_guardar(text, jsonb) to anon;
grant execute on function public.lep_apagar(text) to anon;
