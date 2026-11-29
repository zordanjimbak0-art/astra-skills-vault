---
name: typescript-advanced
description: Advanced TypeScript generics, mapped types, conditional types, decorators, utility types
tags: [typescript, generics, type-system, decorators, utility-types, advanced]
tier: on-demand
version: 1.0.0
---

# Advanced TypeScript — Type System Mastery

## Generics with Constraints
```typescript
function getProperty<T, K extends keyof T>(obj: T, key: K): T[K] {
  return obj[key];
}

class Repository<T extends { id: string }> {
  private items = new Map<string, T>();
  add(item: T) { this.items.set(item.id, item); }
  get(id: string) { return this.items.get(id); }
  getAll(): T[] { return [...this.items.values()]; }
}
```

## Mapped Types
```typescript
type Partial<T> = { [K in keyof T]?: T[K] };
type Readonly<T> = { readonly [K in keyof T]: T[K] };
type Pick<T, K extends keyof T> = { [P in K]: T[P] };
type Omit<T, K extends keyof T> = Pick<T, Exclude<keyof T, K>>;

// Custom: make certain keys required
type RequireFields<T, K extends keyof T> = T & Required<Pick<T, K>>;
type UserWithId = RequireFields<{ id?: string; name?: string }, 'id'>;
```

## Conditional Types
```typescript
type Unwrap<T> = T extends (infer U)[] ? U : T;
type DeepPartial<T> = { [K in keyof T]?: T[K] extends object ? DeepPartial<T[K]> : T[K] };
type Awaited<T> = T extends Promise<infer U> ? U : T;
```

## Template Literal Types
```typescript
type EventName = 'click' | 'focus' | 'blur';
type Handler = `on${Capitalize<EventName>}`;
// 'onClick' | 'onFocus' | 'onBlur'

type ApiRoute<T extends string> = `/api/v1/${T}`;
type UserRoutes = ApiRoute<'users' | 'posts'>;
```

## Discriminated Unions
```typescript
type AsyncState<T> =
  | { status: 'loading' }
  | { status: 'success'; data: T }
  | { status: 'error'; error: Error };

function handle<T>(state: AsyncState<T>): string {
  switch (state.status) {
    case 'loading': return 'Loading...';
    case 'success': return JSON.stringify(state.data);
    case 'error':   return state.error.message;
  }
}
```

## Utility Types Cheatsheet
```
Partial<T>        All keys optional
Required<T>       All keys required
Readonly<T>       All keys readonly
Record<K, V>      Object map
Pick<T, K>        Keep only K
Omit<T, K>        Remove K
Exclude<T, U>     Remove U from union
Extract<T, U>     Keep U in union
NonNullable<T>    Remove null/undefined
ReturnType<F>     Return type of F
Parameters<F>     Param types of F
Awaited<T>        Unwrap Promise
```

## Type Guard
```typescript
function isUser(val: unknown): val is User {
  return typeof val === 'object' && val !== null && 'id' in val && 'email' in val;
}
```