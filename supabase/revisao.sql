-- Ler e pensar: respostas que o corretor deu como erradas e os pais disseram que estavam certas.
-- Servem para melhorar o corretor: python3 tests/revisao.py lista as novas e marca-as depois de revistas.
-- Não têm nome nem código da família: só a história, o número da pergunta, o texto da pergunta e a resposta.
-- Colar no SQL Editor do Supabase (ou supabase db query -f) e correr. Pode correr-se mais do que uma vez.

create table if not exists public.lep_revisao (
  id bigint generated always as identity primary key,
  criada timestamptz not null default now(),
  historia text not null,
  pergunta int not null,                    -- índice da pergunta na história, a contar de 0
  texto_pergunta text not null,
  resposta text not null,
  estado text not null default 'nova'       -- nova, aceite (o corretor passou a aceitá-la) ou recusada
);

alter table public.lep_revisao enable row level security;
revoke all on table public.lep_revisao from public, anon, authenticated;

-- grava uma resposta para rever; a mesma resposta à mesma pergunta só entra uma vez (devolve false)
create or replace function public.lep_contestar(historia text, pergunta int, texto_pergunta text, resposta text)
returns boolean
language plpgsql
security definer
set search_path = public, pg_temp
as $$
#variable_conflict use_variable
begin
  if historia is null or historia !~ '^[a-z0-9-]{1,40}$' or pergunta is null or pergunta not between 0 and 50
     or resposta is null or length(resposta) not between 1 and 500 or length(coalesce(texto_pergunta, '')) > 300 then
    raise exception 'dados invalidos';
  end if;
  if (select count(*) from public.lep_revisao r where r.estado = 'nova') >= 2000 then
    raise exception 'demasiadas por rever';
  end if;
  if exists (select 1 from public.lep_revisao r
             where r.historia = historia and r.pergunta = pergunta and r.resposta = resposta) then
    return false;
  end if;
  insert into public.lep_revisao (historia, pergunta, texto_pergunta, resposta)
  values (historia, pergunta, coalesce(texto_pergunta, ''), resposta);
  return true;
end;
$$;

revoke all on function public.lep_contestar(text, int, text, text) from public, anon, authenticated;
grant execute on function public.lep_contestar(text, int, text, text) to anon;
