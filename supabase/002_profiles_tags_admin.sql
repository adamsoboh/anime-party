-- Anime Party accounts, part 2: display names, profile pictures, username changes every 30 days,
-- admin-made tags (badges), profile viewing, and account deletion. Runs after schema.sql.

-- ---------------------------------------------------------------- profile fields
alter table public.profiles
  add column if not exists display_name text,
  add column if not exists avatar_kind text not null default 'google',
  add column if not exists avatar_value text,
  add column if not exists avatar_bg text,
  add column if not exists username_changed_at timestamptz,
  add column if not exists is_admin boolean not null default false;

alter table public.profiles drop constraint if exists profiles_display_name_ok;
alter table public.profiles add constraint profiles_display_name_ok
  check (display_name is null or (char_length(display_name) between 1 and 24 and display_name !~ '[[:cntrl:]<>]'));
alter table public.profiles drop constraint if exists profiles_avatar_ok;
alter table public.profiles add constraint profiles_avatar_ok
  check (avatar_kind in ('google', 'preset', 'emoji', 'upload') and (avatar_value is null or char_length(avatar_value) <= 500)
         and (avatar_bg is null or avatar_bg ~ '^#[0-9a-fA-F]{6}$'));

-- nobody edits profiles directly any more; every change goes through the functions below
drop policy if exists "rename self" on public.profiles;
revoke update on public.profiles from anon, authenticated;

-- new players start with their Google picture
create or replace function public.handle_new_user() returns trigger language plpgsql security definer set search_path = '' as $$
begin
  insert into public.profiles (id, friend_code, avatar_kind, avatar_value)
  values (new.id, public.new_friend_code(), 'google', coalesce(new.raw_user_meta_data ->> 'picture', new.raw_user_meta_data ->> 'avatar_url'))
  on conflict (id) do nothing;
  return new;
end $$;

update public.profiles p set avatar_value = coalesce(u.raw_user_meta_data ->> 'picture', u.raw_user_meta_data ->> 'avatar_url')
from auth.users u where u.id = p.id and p.avatar_kind = 'google' and p.avatar_value is null;

create or replace function public.is_admin() returns boolean language sql stable security definer set search_path = '' as
$$ select coalesce((select is_admin from public.profiles where id = auth.uid()), false) $$;

-- ---------------------------------------------------------------- tags (badges the admin gives out)
create table if not exists public.tags (
  id bigint generated always as identity primary key,
  name text not null unique check (char_length(name) between 1 and 30 and name !~ '[[:cntrl:]<>]'),
  emoji text check (emoji is null or (char_length(emoji) <= 16 and emoji !~ '[<>]')),
  color text not null default '#ff5c8a' check (color ~ '^#[0-9a-fA-F]{6}$'),
  created_at timestamptz not null default now()
);
create table if not exists public.user_tags (
  user_id uuid not null references public.profiles (id) on delete cascade,
  tag_id bigint not null references public.tags (id) on delete cascade,
  granted_at timestamptz not null default now(),
  primary key (user_id, tag_id)
);
create index if not exists user_tags_tag on public.user_tags (tag_id);
create unique index if not exists tags_name_ci on public.tags (lower(name));
alter table public.tags enable row level security;
alter table public.user_tags enable row level security;
drop policy if exists "anyone signed in" on public.tags;
create policy "anyone signed in" on public.tags for select to authenticated using (true);
drop policy if exists "own, friends, admin" on public.user_tags;
create policy "own, friends, admin" on public.user_tags for select to authenticated
  using (user_id = (select auth.uid()) or public.is_friend(user_id) or public.is_admin());

create or replace function public.tags_of(uid uuid) returns jsonb language sql stable security definer set search_path = '' as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', t.id, 'name', t.name, 'emoji', t.emoji, 'color', t.color) order by ut.granted_at), '[]'::jsonb)
  from public.user_tags ut join public.tags t on t.id = ut.tag_id where ut.user_id = uid
$$;
revoke execute on function public.tags_of(uuid) from public, anon, authenticated;

-- ---------------------------------------------------------------- player's own changes
create or replace function public.set_username(u text) returns text language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid(); cur public.profiles; nu text := lower(trim(both '@' from trim(u)));
begin
  if me is null then raise exception 'Sign in first'; end if;
  if nu !~ '^[a-z0-9_]{3,20}$' then raise exception 'Use 3 to 20 letters, numbers or _.'; end if;
  if nu in ('admin', 'administrator', 'animeparty', 'anime_party', 'moderator', 'mod', 'support', 'official', 'staff', 'system')
     and not public.is_admin() then raise exception 'That username is taken. Try another!'; end if;
  select * into cur from public.profiles where id = me;
  if cur.username = nu then return nu; end if;
  if cur.username is not null and cur.username_changed_at is not null and cur.username_changed_at > now() - interval '30 days' and not cur.is_admin then
    raise exception 'You can change your username again on %', to_char((cur.username_changed_at + interval '30 days') at time zone 'America/New_York', 'FMMonth FMDD');
  end if;
  begin
    update public.profiles set username = nu,
      username_changed_at = case when cur.username is null then null else now() end   -- the first pick doesn't start the 30 days
    where id = me;
  exception when unique_violation then raise exception 'That username is taken. Try another!';
  end;
  return nu;
end $$;

create or replace function public.clean_name(n text) returns text language sql immutable set search_path = '' as
$$ select nullif(regexp_replace(trim(coalesce(n, '')), '\s+', ' ', 'g'), '') $$;

create or replace function public.set_display_name(n text) returns text language plpgsql security definer set search_path = '' as $$
declare v text := public.clean_name(n);
begin
  if auth.uid() is null then raise exception 'Sign in first'; end if;
  if char_length(v) > 24 then raise exception 'Display names can be up to 24 characters.'; end if;
  if v ~ '[[:cntrl:]<>]' then raise exception 'Display names can''t use < or >.'; end if;
  update public.profiles set display_name = v where id = auth.uid();
  return v;
end $$;

-- kind: google (your Google picture), preset (anime set id), emoji, upload (file in the avatars bucket under your id)
create or replace function public.set_avatar(kind text, val text, bg text) returns void language plpgsql security definer set search_path = '' as $$
declare me uuid := auth.uid(); v text := val;
begin
  if me is null then raise exception 'Sign in first'; end if;
  if bg is not null and bg !~ '^#[0-9a-fA-F]{6}$' then raise exception 'Bad color'; end if;
  if kind = 'google' then
    select coalesce(raw_user_meta_data ->> 'picture', raw_user_meta_data ->> 'avatar_url') into v from auth.users where id = me;
  elsif kind = 'preset' then
    if v !~ '^[a-z0-9_-]{1,24}$' then raise exception 'Unknown avatar'; end if;
  elsif kind = 'emoji' then
    if v is null or char_length(v) not between 1 and 16 or v ~ '[[:alnum:][:space:][:cntrl:]<>"''&]' then raise exception 'Pick one emoji'; end if;
  elsif kind = 'upload' then
    if v !~ ('^' || me::text || '/[A-Za-z0-9_.-]{1,60}$') then raise exception 'Upload a picture first'; end if;
  else raise exception 'Unknown avatar type';
  end if;
  update public.profiles set avatar_kind = kind, avatar_value = v, avatar_bg = bg where id = me;
end $$;

-- ---------------------------------------------------------------- looking at profiles
-- yourself and friends: card, tags, Dailies and Endless bests. The admin also gets email, friend code and friends list.
create or replace function public.view_profile(who text) returns jsonb language plpgsql stable security definer set search_path = '' as $$
declare me uuid := auth.uid(); p public.profiles; adm boolean := public.is_admin(); r jsonb; u auth.users;
begin
  if me is null then raise exception 'Sign in first'; end if;
  select * into p from public.profiles
  where username = lower(trim(both '@' from trim(who))) or (who ~ '^[0-9a-f-]{36}$' and id = who::uuid) limit 1;
  if p.id is null then raise exception 'No player with that username'; end if;
  if p.id <> me and not adm and not public.is_friend(p.id) then raise exception 'Add them as a friend to see their profile'; end if;
  r := jsonb_build_object(
    'id', p.id, 'username', p.username, 'display_name', p.display_name, 'avatar_kind', p.avatar_kind, 'avatar_value', p.avatar_value,
    'avatar_bg', p.avatar_bg, 'joined', p.created_at, 'tags', public.tags_of(p.id), 'me', p.id = me, 'friend', public.is_friend(p.id),
    'dailies', coalesce((select jsonb_agg(jsonb_build_object('game', game, 'day', day, 'score', score) order by day)
                         from public.daily_scores where user_id = p.id), '[]'::jsonb),
    'endless', coalesce((select jsonb_object_agg(game, best) from public.endless_best where user_id = p.id), '{}'::jsonb));
  if adm then
    select * into u from auth.users where id = p.id;
    r := r || jsonb_build_object('admin_view', true, 'email', u.email, 'last_sign_in', u.last_sign_in_at, 'friend_code', p.friend_code,
      'is_admin', p.is_admin, 'username_changed_at', p.username_changed_at,
      'friends', coalesce((select jsonb_agg(jsonb_build_object('id', f.id, 'username', f.username, 'display_name', f.display_name,
                    'avatar_kind', f.avatar_kind, 'avatar_value', f.avatar_value, 'avatar_bg', f.avatar_bg) order by f.username)
                  from public.friendships fs join public.profiles f on f.id = fs.friend_id where fs.user_id = p.id), '[]'::jsonb));
  end if;
  return r;
end $$;

drop function if exists public.search_users(text);
create function public.search_users(q text) returns table (username text, display_name text, avatar_kind text, avatar_value text, avatar_bg text)
language sql stable security definer set search_path = '' as $$
  select p.username, p.display_name, p.avatar_kind, p.avatar_value, p.avatar_bg from public.profiles p
  where auth.uid() is not null and length(trim(q)) >= 2 and p.username like lower(trim(both '@' from trim(q))) || '%' and p.id <> auth.uid()
  order by p.username limit 8
$$;

drop function if exists public.leaderboard(text, date);
create function public.leaderboard(g text, d date) returns table (
  username text, display_name text, avatar_kind text, avatar_value text, avatar_bg text, tags jsonb,
  score int, best int, streak int, endless int, me boolean)
language sql stable security definer set search_path = '' as $$
  with people as (select auth.uid() as id union select friend_id from public.friendships where user_id = auth.uid()),
  runs as (
    select s.user_id, s.day, s.day - (row_number() over (partition by s.user_id order by s.day))::int as grp
    from public.daily_scores s join people on people.id = s.user_id where s.game = g),
  streaks as (
    select user_id, count(*)::int as n from runs r
    where grp = (select grp from runs r2 where r2.user_id = r.user_id order by day desc limit 1)
      and (select max(day) from runs r3 where r3.user_id = r.user_id) >= d - 1
    group by user_id)
  select coalesce(p.username, 'player'), p.display_name, p.avatar_kind, p.avatar_value, p.avatar_bg, public.tags_of(p.id),
         t.score, b.best, coalesce(st.n, 0), e.best, p.id = auth.uid()
  from people join public.profiles p on p.id = people.id
  left join public.daily_scores t on t.user_id = p.id and t.game = g and t.day = d
  left join (select user_id, max(score) as best from public.daily_scores where game = g group by user_id) b on b.user_id = p.id
  left join streaks st on st.user_id = p.id
  left join public.endless_best e on e.user_id = p.id and e.game = g
  where auth.uid() is not null
  order by t.score desc nulls last, b.best desc nulls last
$$;

-- ---------------------------------------------------------------- admin tools (only profiles with is_admin)
create or replace function public.need_admin() returns void language plpgsql stable security definer set search_path = '' as $$
begin if not public.is_admin() then raise exception 'Admins only'; end if; end $$;

create or replace function public.admin_search(q text) returns table (
  id uuid, username text, display_name text, email text, avatar_kind text, avatar_value text, avatar_bg text, joined timestamptz, tags jsonb)
language plpgsql stable security definer set search_path = '' as $$
begin
  perform public.need_admin();
  return query
  select p.id, p.username, p.display_name, u.email::text, p.avatar_kind, p.avatar_value, p.avatar_bg, p.created_at, public.tags_of(p.id)
  from public.profiles p join auth.users u on u.id = p.id
  where coalesce(trim(q), '') = '' or p.username ilike '%' || trim(both '@' from trim(q)) || '%'
     or p.display_name ilike '%' || trim(q) || '%' or u.email ilike '%' || trim(q) || '%' or p.friend_code = upper(trim(q))
  order by p.created_at desc limit 40;
end $$;

create or replace function public.admin_save_tag(tid bigint, nm text, em text, col text) returns bigint language plpgsql security definer set search_path = '' as $$
declare v bigint; n text := public.clean_name(nm);
begin
  perform public.need_admin();
  if n is null then raise exception 'Give the tag a name'; end if;
  begin
    if tid is null then insert into public.tags (name, emoji, color) values (n, nullif(trim(em), ''), coalesce(col, '#ff5c8a')) returning id into v;
    else update public.tags set name = n, emoji = nullif(trim(em), ''), color = coalesce(col, color) where id = tid returning id into v;
    end if;
  exception when unique_violation then raise exception 'You already have a tag called %', n;
  end;
  return v;
end $$;

create or replace function public.admin_delete_tag(tid bigint) returns void language plpgsql security definer set search_path = '' as $$
begin perform public.need_admin(); delete from public.tags where id = tid; end $$;

create or replace function public.admin_give_tag(uid uuid, tid bigint) returns void language plpgsql security definer set search_path = '' as $$
begin perform public.need_admin(); insert into public.user_tags (user_id, tag_id) values (uid, tid) on conflict do nothing; end $$;

create or replace function public.admin_take_tag(uid uuid, tid bigint) returns void language plpgsql security definer set search_path = '' as $$
begin perform public.need_admin(); delete from public.user_tags where user_id = uid and tag_id = tid; end $$;

-- tidy up a player's name or picture if it's not OK
create or replace function public.admin_reset(uid uuid, what text) returns void language plpgsql security definer set search_path = '' as $$
begin
  perform public.need_admin();
  if what = 'display_name' then update public.profiles set display_name = null where id = uid;
  elsif what = 'avatar' then
    update public.profiles p set avatar_kind = 'google', avatar_bg = null,
      avatar_value = (select coalesce(raw_user_meta_data ->> 'picture', raw_user_meta_data ->> 'avatar_url') from auth.users where id = uid)
    where p.id = uid;
  else raise exception 'Unknown reset';
  end if;
end $$;

-- ---------------------------------------------------------------- delete my account (scores, friends and tags go with it)
create or replace function public.delete_account() returns void language plpgsql security definer set search_path = '' as $$
begin
  if auth.uid() is null then raise exception 'Sign in first'; end if;
  delete from auth.users where id = auth.uid();
end $$;

-- ---------------------------------------------------------------- uploaded profile pictures
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('avatars', 'avatars', true, 1048576, array['image/webp', 'image/jpeg', 'image/png'])
on conflict (id) do update set public = true, file_size_limit = 1048576, allowed_mime_types = array['image/webp', 'image/jpeg', 'image/png'];

drop policy if exists "avatars: add own" on storage.objects;
create policy "avatars: add own" on storage.objects for insert to authenticated
  with check (bucket_id = 'avatars' and (storage.foldername(name))[1] = (select auth.uid())::text);
drop policy if exists "avatars: see own" on storage.objects;
create policy "avatars: see own" on storage.objects for select to authenticated
  using (bucket_id = 'avatars' and ((storage.foldername(name))[1] = (select auth.uid())::text or public.is_admin()));
drop policy if exists "avatars: remove own" on storage.objects;
create policy "avatars: remove own" on storage.objects for delete to authenticated
  using (bucket_id = 'avatars' and ((storage.foldername(name))[1] = (select auth.uid())::text or public.is_admin()));

-- ---------------------------------------------------------------- who can call what
do $$
declare f text;
begin
  foreach f in array array['is_admin()', 'set_username(text)', 'set_display_name(text)', 'set_avatar(text, text, text)', 'view_profile(text)',
    'search_users(text)', 'leaderboard(text, date)', 'need_admin()', 'admin_search(text)', 'admin_save_tag(bigint, text, text, text)',
    'admin_delete_tag(bigint)', 'admin_give_tag(uuid, bigint)', 'admin_take_tag(uuid, bigint)', 'admin_reset(uuid, text)', 'delete_account()'] loop
    execute format('revoke execute on function public.%s from public, anon', f);
    execute format('grant execute on function public.%s to authenticated', f);
  end loop;
end $$;
revoke execute on function public.clean_name(text) from anon;

-- the site owner
update public.profiles set is_admin = true where id = (select id from auth.users where email = 'adamsoboh1@gmail.com');
