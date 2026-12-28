-- Ler e pensar: progresso guardado online na conta do pai ou da mãe, que entra com o email e um código de 6 algarismos
-- (Supabase Auth, sem palavra-passe). Pedido do Emanuel a 2026-12-28. Pode correr-se mais do que uma vez.
--
-- A tabela fica fechada (RLS ligado e nenhuma política). Só as três funções abaixo lhe tocam, e só com uma sessão iniciada:
-- cada conta lê, grava e apaga apenas a sua linha (auth.uid()).

create table if not exists public.lep_conta (
  utilizador uuid primary key references auth.users (id) on delete cascade,
  dados jsonb not null,                     -- a cópia do progresso: nome, estrelas e resultados
  atualizado timestamptz not null default now()
);

alter table public.lep_conta enable row level security;
revoke all on table public.lep_conta from public, anon, authenticated;

create or replace function public.lep_conta_ler()
returns jsonb
language sql
stable
security definer
set search_path = public, pg_temp
as $$
  select dados from public.lep_conta where utilizador = auth.uid();
$$;

create or replace function public.lep_conta_guardar(dados jsonb)
returns timestamptz
language plpgsql
security definer
set search_path = public, pg_temp
as $$
declare
  agora timestamptz := now();
  eu uuid := auth.uid();
begin
  if eu is null then
    raise exception 'sem sessao';
  end if;
  if dados is null or jsonb_typeof(dados) <> 'object' or dados->>'app' is distinct from 'lerepensar'
     or pg_column_size(dados) > 1000000 then
    raise exception 'dados invalidos';
  end if;
  insert into public.lep_conta (utilizador, dados, atualizado)
  values (eu, dados, agora)
  on conflict (utilizador) do update set dados = excluded.dados, atualizado = agora;
  return agora;
end;
$$;

-- apaga a conta (o email) e, por arrasto, o progresso online
create or replace function public.lep_conta_apagar()
returns boolean
language plpgsql
security definer
set search_path = public, auth, pg_temp
as $$
declare
  eu uuid := auth.uid();
begin
  if eu is null then
    raise exception 'sem sessao';
  end if;
  delete from public.lep_conta where utilizador = eu;
  delete from auth.users where id = eu;
  return true;
end;
$$;

revoke all on function public.lep_conta_ler() from public, anon, authenticated;
revoke all on function public.lep_conta_guardar(jsonb) from public, anon, authenticated;
revoke all on function public.lep_conta_apagar() from public, anon, authenticated;
grant execute on function public.lep_conta_ler() to authenticated;
grant execute on function public.lep_conta_guardar(jsonb) to authenticated;
grant execute on function public.lep_conta_apagar() to authenticated;
