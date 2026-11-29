---
name: nextjs-fullstack
description: Next.js 14+ App Router with Server Components, Prisma, NextAuth v5, Tailwind
tags: [nextjs, react, typescript, fullstack, prisma, nextauth, app-router]
tier: on-demand
version: 1.0.0
---

# Next.js 14 Fullstack — App Router Guide

## Stack
- Next.js 14+ App Router, TypeScript strict mode
- Prisma ORM + PostgreSQL
- NextAuth.js v5 (Auth.js)
- Tailwind CSS

## Server Component with Data Fetch
```tsx
// app/dashboard/page.tsx
import { db } from '@/lib/db';
import { auth } from '@/lib/auth';
import { redirect } from 'next/navigation';

export default async function DashboardPage() {
  const session = await auth();
  if (!session) redirect('/login');
  const users = await db.user.findMany({
    where: { active: true }, orderBy: { createdAt: 'desc' }, take: 20
  });
  return <div>{users.map(u => <UserCard key={u.id} user={u} />)}</div>;
}
```

## Server Action
```tsx
'use server';
import { db } from '@/lib/db';
import { revalidatePath } from 'next/cache';
import { z } from 'zod';

const Schema = z.object({ name: z.string().min(2), email: z.string().email() });

export async function createUser(formData: FormData) {
  const parsed = Schema.safeParse({ name: formData.get('name'), email: formData.get('email') });
  if (!parsed.success) return { error: parsed.error.flatten() };
  const user = await db.user.create({ data: parsed.data });
  revalidatePath('/dashboard');
  return { user };
}
```

## NextAuth v5
```ts
import NextAuth from 'next-auth';
import GitHub from 'next-auth/providers/github';
import { PrismaAdapter } from '@auth/prisma-adapter';
import { db } from './db';

export const { auth, handlers, signIn, signOut } = NextAuth({
  adapter: PrismaAdapter(db),
  providers: [GitHub],
  callbacks: {
    session({ session, user }) { session.user.id = user.id; return session; }
  },
});
```

## Prisma Singleton
```ts
import { PrismaClient } from '@prisma/client';
const g = globalThis as unknown as { prisma: PrismaClient };
export const db = g.prisma ?? new PrismaClient({ log: ['query'] });
if (process.env.NODE_ENV !== 'production') g.prisma = db;
```

## Commands
```bash
npx prisma migrate dev --name init
npx prisma generate
npx next dev --turbo
```

## Tips
- Streaming: wrap slow server components in Suspense
- Parallel routes: @modal slots for route-aware modals
- Use unstable_cache for fine-grained ISR control