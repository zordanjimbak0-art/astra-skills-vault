---
name: supabase-backend
description: Supabase backend with RLS policies, Auth, Realtime subscriptions, Storage, TypeScript SDK
tags: [supabase, postgresql, rls, auth, realtime, storage, typescript]
tier: on-demand
version: 1.0.0
---

# Supabase Backend — Full Guide

## Install
```bash
npm install @supabase/supabase-js
# Python: pip install supabase
```

## Client Setup
```typescript
import { createClient } from '@supabase/supabase-js';
import type { Database } from './database.types';

export const supabase = createClient<Database>(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
);

// Admin client (bypasses RLS)
export const supabaseAdmin = createClient<Database>(
  process.env.SUPABASE_URL!,
  process.env.SUPABASE_SERVICE_ROLE_KEY!,
  { auth: { autoRefreshToken: false, persistSession: false } }
);
```

## Auth
```typescript
await supabase.auth.signUp({ email, password });
await supabase.auth.signInWithPassword({ email, password });
const { data: { user } } = await supabase.auth.getUser();
await supabase.auth.signInWithOAuth({ provider: 'github' });
await supabase.auth.signOut();
```

## CRUD
```typescript
// Insert
const { data } = await supabase.from('posts').insert({ title, user_id }).select().single();

// Select with join
const { data } = await supabase
  .from('posts')
  .select('id, title, user:users(name, avatar_url)')
  .eq('published', true).order('created_at', { ascending: false }).limit(20);

// Update
await supabase.from('posts').update({ title }).eq('id', postId);

// Delete
await supabase.from('posts').delete().eq('id', postId);
```

## RLS Policies (SQL)
```sql
ALTER TABLE posts ENABLE ROW LEVEL SECURITY;

CREATE POLICY read_posts ON posts FOR SELECT
  USING (published = true OR auth.uid() = user_id);

CREATE POLICY insert_own ON posts FOR INSERT
  WITH CHECK (auth.uid() = user_id);
```

## Realtime
```typescript
const channel = supabase
  .channel('posts-changes')
  .on('postgres_changes', { event: '*', schema: 'public', table: 'posts' },
    (payload) => console.log('Change:', payload))
  .subscribe();
await supabase.removeChannel(channel);
```

## Storage
```typescript
await supabase.storage.from('avatars').upload(`${user.id}/avatar.jpg`, file, { upsert: true });
const { data: { publicUrl } } = supabase.storage.from('avatars').getPublicUrl(`${user.id}/avatar.jpg`);
```

## Generate TypeScript Types
```bash
npx supabase gen types typescript --project-id YOUR_PROJECT_ID > database.types.ts
```

## Tips
- Never expose service_role key on client-side
- Edge Functions (Deno) for server-side logic
- Local dev: supabase start (requires Docker)