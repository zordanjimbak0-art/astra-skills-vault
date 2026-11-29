---
name: graphql-api-server
description: GraphQL API with Strawberry Python, Apollo Server JS, DataLoader batching
tags: [graphql, strawberry, apollo, python, javascript, dataloader, subscriptions]
tier: on-demand
version: 1.0.0
---

# GraphQL API Server — Strawberry (Python) + Apollo (JS)

## Strawberry — Install
```bash
pip install strawberry-graphql[fastapi] sqlalchemy asyncpg
```

## Schema
```python
import strawberry
from typing import List, Optional

@strawberry.type
class Post:
    id: str
    title: str
    user_id: str

@strawberry.type
class User:
    id: str
    name: str
    email: str

@strawberry.input
class CreatePostInput:
    title: str
    body: str

@strawberry.type
class Query:
    @strawberry.field
    async def user(self, id: str, info: strawberry.types.Info) -> Optional[User]:
        return await info.context['db'].get_user(id)

@strawberry.type
class Mutation:
    @strawberry.mutation
    async def create_post(self, input: CreatePostInput, info: strawberry.types.Info) -> Post:
        user = info.context.get('user')
        if not user: raise Exception('Unauthorized')
        return await info.context['db'].create_post(user_id=user.id, **vars(input))

schema = strawberry.Schema(query=Query, mutation=Mutation)
```

## FastAPI Integration
```python
from fastapi import FastAPI
from strawberry.fastapi import GraphQLRouter

app = FastAPI()
async def get_context(db=Depends(get_db), user=Depends(get_current_user)):
    return {'db': db, 'user': user}

app.include_router(GraphQLRouter(schema, context_getter=get_context), prefix='/graphql')
```

## DataLoader (N+1 Prevention)
```python
from strawberry.dataloader import DataLoader

async def load_users(user_ids: List[str]) -> List[User]:
    users = await db.get_users_by_ids(user_ids)
    user_map = {u.id: u for u in users}
    return [user_map.get(uid) for uid in user_ids]

user_loader = DataLoader(load_fn=load_users)

# In Post resolver:
@strawberry.field
async def user(self, info: strawberry.types.Info) -> User:
    return await info.context['user_loader'].load(self.user_id)
```

## Apollo Server (JS)
```typescript
import { ApolloServer } from '@apollo/server';
import { startStandaloneServer } from '@apollo/server/standalone';

const typeDefs = `
  type User { id: ID! name: String! }
  type Query { user(id: ID!): User }
`;
const resolvers = {
  Query: { user: (_, { id }, { db }) => db.getUser(id) },
};
const server = new ApolloServer({ typeDefs, resolvers });
const { url } = await startStandaloneServer(server, { listen: { port: 4000 } });
```

## Tips
- Always use DataLoader to prevent N+1 DB queries
- Disable introspection in production: introspection: false
- Apollo Studio for schema monitoring and query analytics