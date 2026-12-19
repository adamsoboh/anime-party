-- Anime Party accounts: run this once in the Supabase SQL editor (Dashboard > SQL Editor > New query > paste > Run).
-- Safe to re-run: everything is created "if not exists" or replaced.
-- Scores are sent by the player's browser. The rules below stop people writing other players' rows,
-- rewriting a finished Daily, or posting impossible scores, but a determined cheater could still post a fake score for themselves.

create extension if not exists pgcrypto;

-- ---------------------------------------------------------------- tables
create table if not exists public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  username text unique check (username ~ '^[a-z0-9_]{3,20}$'),
  friend_code text unique not null,
  created_at timestamptz not null default now()
);

create table if not exists public.daily_scores (
  user_id uuid not null references public.profiles (id) on delete cascade,
  game text not null check (game in ('anime', 'naruto', 'onepiece', 'lol', 'pokemon')),
  day date not null,
  score int not null check (score between 0 and 800),   -- 7 prompts x 100, one of them doubled
  save jsonb,                                           -- the finished game, so another device can show it
  created_at timestamptz not null default now(),
  primary key (user_id, game, day)
);
create index if not exists daily_scores_game_day on public.daily_scores (game, day);

create table if not exists public.endless_best (
  user_id uuid not null references public.profiles (id) on delete cascade,
  game text not null check (game in ('anime', 'naruto', 'onepiece', 'lol', 'pokemon')),
  best int not null check (best between 0 and 100000),
  updated_at timestamptz not null default now(),
  primary key (user_id, game)
);

create table if not exists public.friendships (
  user_id uuid not null references public.profiles (id) on delete cascade,
  friend_id uuid not null references public.profiles (id) on delete cascade,
  created_at timestamptz not null default now(),
  primary key (user_id, friend_id),
  check (user_id <> friend_id)
);

-- ---------------------------------------------------------------- helpers
create or replace function public.eastern_today() returns date language sql stable as
$$ select (now() at time zone 'America/New_York')::date $$;

create or replace function public.new_friend_code() returns text language plpgsql volatile as $$
declare c text; abc text := 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
begin
  loop
    c := '';
    for i in 1..8 loop c := c || substr(abc, 1 + floor(random() * length(abc))::int, 1); end loop;
    exit when not exists (select 1 from public.profiles where friend_code = c);
  end loop;
  return c;
end $$;

-- every new Google sign-in gets a profile (username is chosen later in the app)
create or replace function public.handle_new_user() returns trigger language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, friend_code) values (new.id, public.new_friend_code()) on conflict (id) do nothing;
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users for each row execute function public.handle_new_user();

-- Endless best only ever goes up
create or replace function public.keep_best() returns trigger language plpgsql as $$
begin new.best := greatest(new.best, old.best); new.updated_at := now(); return new; end $$;
drop trigger if exists endless_keep_best on public.endless_best;
create trigger endless_keep_best before update on public.endless_best for each row execute function public.keep_best();

create or replace function public.is_friend(other uuid) returns boolean language sql stable security definer set search_path = public as
$$ select exists (select 1 from public.friendships where user_id = auth.uid() and friend_id = other) $$;

-- ---------------------------------------------------------------- row level security
alter table public.profiles enable row level security;
alter table public.daily_scores enable row level security;
alter table public.endless_best enable row level security;
alter table public.friendships enable row level security;

drop policy if exists "own profile" on public.profiles;
create policy "own profile" on public.profiles for select using (id = auth.uid() or public.is_friend(id));
drop policy if exists "rename self" on public.profiles;
create policy "rename self" on public.profiles for update using (id = auth.uid()) with check (id = auth.uid());
revoke update on public.profiles from anon, authenticated;
grant update (username) on public.profiles to authenticated;

drop policy if exists "read own and friends" on public.daily_scores;
create policy "read own and friends" on public.daily_scores for select using (user_id = auth.uid() or public.is_friend(user_id));
drop policy if exists "add own finished day" on public.daily_scores;
create policy "add own finished day" on public.daily_scores for insert
  with check (user_id = auth.uid() and day between date '2026-01-01' and public.eastern_today() + 1);
-- no update or delete policy: a finished Daily can't be rewritten

drop policy if exists "read own and friends" on public.endless_best;
create policy "read own and friends" on public.endless_best for select using (user_id = auth.uid() or public.is_friend(user_id));
drop policy if exists "add own" on public.endless_best;
create policy "add own" on public.endless_best for insert with check (user_id = auth.uid());
drop policy if exists "raise own" on public.endless_best;
create policy "raise own" on public.endless_best for update using (user_id = auth.uid()) with check (user_id = auth.uid());

drop policy if exists "own list" on public.friendships;
create policy "own list" on public.friendships for select using (user_id = auth.uid());
-- friends are added and removed only through the functions below

-- ---------------------------------------------------------------- functions the app calls
-- add a friend by friend code or username (both people see each other)
create or replace function public.add_friend(who text) returns text language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); other public.profiles;
begin
  if me is null then raise exception 'Sign in first'; end if;
  select * into other from public.profiles where friend_code = upper(trim(who)) or username = lower(trim(both '@' from trim(who))) limit 1;
  if other.id is null then raise exception 'No player with that code or username'; end if;
  if other.id = me then raise exception 'That''s you!'; end if;
  insert into public.friendships values (me, other.id, now()), (other.id, me, now()) on conflict do nothing;
  return coalesce(other.username, other.friend_code);
end $$;

create or replace function public.remove_friend(who text) returns void language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); other uuid;
begin
  select id into other from public.profiles where username = lower(who) or friend_code = upper(who);
  delete from public.friendships where (user_id = me and friend_id = other) or (user_id = other and friend_id = me);
end $$;

-- username search (shows usernames only, never codes)
create or replace function public.search_users(q text) returns table (username text) language sql stable security definer set search_path = public as $$
  select p.username from public.profiles p
  where auth.uid() is not null and length(trim(q)) >= 2 and p.username like lower(trim(both '@' from trim(q))) || '%' and p.id <> auth.uid()
  order by p.username limit 8
$$;

-- me and my friends for one game: score on a given day, best Daily, current streak, Endless best
create or replace function public.leaderboard(g text, d date) returns table (username text, score int, best int, streak int, endless int, me boolean)
language sql stable security definer set search_path = public as $$
  with people as (select auth.uid() as id union select friend_id from public.friendships where user_id = auth.uid()),
  runs as (  -- consecutive-day runs ending today or yesterday
    select s.user_id, s.day, s.day - (row_number() over (partition by s.user_id order by s.day))::int as grp
    from public.daily_scores s join people on people.id = s.user_id where s.game = g),
  streaks as (
    select user_id, count(*)::int as n from runs r
    where grp = (select grp from runs r2 where r2.user_id = r.user_id order by day desc limit 1)
      and (select max(day) from runs r3 where r3.user_id = r.user_id) >= d - 1
    group by user_id)
  select coalesce(p.username, 'player'), t.score, b.best, coalesce(st.n, 0), e.best, p.id = auth.uid()
  from people join public.profiles p on p.id = people.id
  left join public.daily_scores t on t.user_id = p.id and t.game = g and t.day = d
  left join (select user_id, max(score) as best from public.daily_scores where game = g group by user_id) b on b.user_id = p.id
  left join streaks st on st.user_id = p.id
  left join public.endless_best e on e.user_id = p.id and e.game = g
  where auth.uid() is not null
  order by t.score desc nulls last, b.best desc nulls last
$$;

grant execute on function public.add_friend(text), public.remove_friend(text), public.search_users(text), public.leaderboard(text, date) to authenticated;
revoke execute on function public.add_friend(text), public.remove_friend(text), public.search_users(text), public.leaderboard(text, date) from anon;
