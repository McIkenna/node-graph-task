# Build Apollo GraphQL Server with REST Integration

Your task is to implement a Node.js Apollo GraphQL server that integrates two REST API services (`/api/users` and `/api/transactions`) into a unified GraphQL schema with proper caching, pagination, and error handling.

## Overview
- Consolidates REST endpoints into a single GraphQL interface
- Implements efficient data loading with DataLoader
- Provides comprehensive error handling
- Supports pagination and nested queries
- Runs in Docker containers
- Add a test case in /app/tests/test_outputs.py

## Requirements

### 1. GraphQL Schema

Implement these types:

**User Type:**
```graphql
type User {
  id: ID!
  name: String!
  email: String!
  transactions(limit: Int, offset: Int): TransactionConnection!
  summary: Summary!
}
```

**Transaction Type:**
```graphql
type Transaction {
  id: ID!
  userId: ID!
  amount: Float!
  type: String!
  description: String
  date: String!
  user: User
}
```

**TransactionConnection Type:**
```graphql
type TransactionConnection {
  items: [Transaction!]!
  total: Int!
  hasMore: Boolean!
}
```

**Summary Type:**
```graphql
type Summary {
  userId: ID!
  totalIncome: Float!
  totalExpense: Float!
  balance: Float!
  transactionCount: Int!
}
```

**Query Type:**
```graphql
type Query {
  user(id: ID!): User
  users(limit: Int, offset: Int): [User!]!
  transaction(id: ID!): Transaction
  transactions(userId: ID, limit: Int, offset: Int): TransactionConnection!
  summary(userId: ID!): Summary
}
```

### 2. Data Loading & Caching

Implement DataLoader for efficient batching:
- Create `userLoader` that batches user requests
- Create `transactionLoader` that batches transaction requests
- Prevent N+1 query problems
- Cache results within the request lifecycle
- Return Error objects (not null) for 404s to prevent infinite loops

**Critical:** 
DataLoader must handle missing resources correctly:
```javascript
// Return Error objects for not found items
if (response.status === 404) {
  return new Error(`User with id ${id} not found`);
}

// Check for Error objects in resolvers
if (user instanceof Error) {
  throw not_found(user.message);
}
```

### 3. Error Handling

Implement custom error types with proper codes:

**NOT_FOUND (404):**
```javascript
const not_found = (message) => new GraphQLError(message, {
  extensions: { code: 'NOT_FOUND' }
});
```

**BAD_REQUEST (400):**
```javascript
const bad_request = (message) => new GraphQLError(message, {
  extensions: { code: 'BAD_REQUEST' }
});
```

**INTERNAL_SERVER_ERROR (500):**
```javascript
const internal_server_error = (message) => new GraphQLError(message, {
  extensions: { code: 'INTERNAL_SERVER_ERROR' }
});
```

Requirements:
- All resolvers must have try-catch blocks
- Validate input parameters (check for empty strings, null values)
- Log errors with descriptive messages
- Return appropriate error codes
- Nested resolvers should return null instead of throwing

### 4. Pagination

Implement paginations:
- Accept `limit` and `offset` parameters
- Return `hasMore` boolean indicator
- Calculate `hasMore` by fetching `limit + 1` items
- Return only `limit` items in response

Example:
```javascript
 const params = { limit, offset };
const apiClient = axios.create({
  baseURL: process.env.API_URL || "http://localhost:3001"
});
const response = await apiClient.get('/api/transactions/', { params });
```

### 5. REST API Integration

Connect to these REST endpoints:
- `GET /api/users` - List users (supports limit, offset)
- `GET /api/users/:id` - Get user by ID
- `GET /api/transactions` - List transactions (supports userId, limit, offset)
- `GET /api/transactions/:id` - Get transaction by ID

Use environment variables:
```javascript
const USERS_API = process.env.USERS_API || 'http://localhost:3001/api/users';
const TRANSACTIONS_API = process.env.TRANSACTIONS_API || 'http://localhost:3001/api/transactions';
```

### 6. Docker Configuration

Create Dockerfiles and docker-compose.yml:

**Requirements:**
- Use Node.js 20 base image
- Install `tmux` and `asciinema` packages
- Set up health checks for both services
- Configure proper networking between containers
- Set resource limits (2 CPU, 2GB RAM)
- Expose ports: 4001 (GraphQL), 3001 (Mock API)

**Dockerfile structure:**
```dockerfile
FROM node:20-slim
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY src/ /app/src/
```

## Environment Variables
Set these in docker-compose.yml:
```yaml
environment:
  - NODE_ENV=dev
  - USERS_API=http://graph-mock-api:3001/api/users
  - TRANSACTIONS_API=http://graph-mock-api:3001/api/transactions
  - NODE_ENV=dev
  - GRAPH_PORT=4001
  - API_PORT=3001
  - API_URL=http://graph-mock-api:3001
  - MAIN_IMAGE_NAME=nodegraph
  - MAIN_IMAGE_NAME_API=nodegraph_api
  - OPENAI_API_KEY=k4skBd8LkI1JaGvEl4sM4iQrV+K1
  - OPENAI_BASE_URL=https://api.portkey.ai/v1
```

### GraphQL Server
- The GraphQL server is already running and accessible at this endpoint (`http://localhost:4001`)
- Server is pre-configured with test data

### Dataset Specification
The GraphQL server contains the following test data:

#### Users
- **User ID 1**: (name and email vary, e.g `{name: 'Kelvin', email: 'kelvinG@gmail.com}`)
- **User ID 99999**: Non-existent user (used for testing edge cases)

#### Transactions
- **Transaction ID 15**: Valid transaction associated with a user
- **Transaction ID 9898**: Non-existent transaction (used for testing error handling)
- Multiple transactions exist for User ID 1 and User ID 2

### Default Pagination Values
When pagination parameters are not explicitly provided:
- **Default limit**: 10 items per page
- **Default offset**: 0 (start from beginning)
These defaults are enforced by the GraphQL server implementation.

## Prerequisites
- GraphQL server running at `http://localhost:4001` (already configured)
- Python 3.x with pytest and requests library installed
- Bash shell
- curl command-line tool

## Testing Requirements
## Overview
This benchmark validates outputs generated by `solutions/solve.sh` against test cases using the test runner `tests/test.sh`.

## Prerequisites
- GraphQL server running at `http://localhost:4001`
- Python 3.13 with pytest and requests library installed
- Bash shell

### 1. Execute Solution
Run the solution script to generate outputs:
```bash
bash solutions/solve.sh
```

**What it does:**
This script generates output files/results that will be validated by the test suite.
- Executes 8 different GraphQL query functions
- Tests user queries (single user, all users, paginated users)
- Tests transaction queries (single transaction, all transactions, paginated transactions)
- Tests summary queries (user summary, user with no transactions)
- Outputs GraphQL responses to stdout

**Expected behavior:**
- Script completes successfully (exit code 0)
- No curl errors or connection failures
- GraphQL responses are returned (may contain data or errors)

### Solution File Structure
- **Location**: `solutions/solve.sh`
- **Test Functions**: Multiple bash commands  (e.g., `solution/solve.sh load-user 1`, `solution/solve.sh load-users-pag 3 0`, `solution/solve.sh load-transactions-pag 2 3 0` etc.)

### 2. Run Tests
Execute the test runner:
```bash
bash tests/test.sh
```
**What it does:**
- Runs pytest on `tests/test_outputs.py`
- Validates 13 test cases covering:
  - User queries (fetch single user, all users, paginated users)
  - Transaction queries (fetch single transaction, with/without pagination)
  - Summary calculations (correct aggregation, zero balances for non-existent users)
  - Nested queries (user with transactions)
  - Error handling (invalid IDs, non-existent records)

### Test Architecture
- **Entry Point**: `tests/test.sh` - Main test orchestration script
- **Test Implementation**: `tests/test_outputs.py` - Pytest test cases
- **Framework**: pytest (called by test.sh)
- **Test Functions**: Multiple test functions (e.g., `test_fetch_single_user_by_id()`, `test_return_all_users_without_limit_and_offset()`, `test_fetch_transactions_with_pagination()`, etc.)

## Test Cases Covered

### User Query Tests (4 tests)
1. `test_fetch_single_user_by_id` - Validates fetching user by ID
2. `test_fetch_all_users_with_pagination` - Validates paginated user results
3. `test_return_all_users_without_limit_and_offset` - Validates fetching all users without pagination

### Transaction Query Tests (3 tests)
4. `test_fetch_single_transaction_by_id` - Validates fetching transaction by ID
5. `test_fetch_transactions_without_pagination` - Validates all transactions for a user
6. `test_fetch_transactions_with_pagination` - Validates paginated transactions

### Summary Query Tests (3 tests)
7. `test_calculate_summary_correctly` - Validates balance calculation (totalIncome - totalExpense)
8. `test_handle_user_with_no_transactions` - Validates zero values for non-existent user
9. `test_aggregate_multiple_transactions_correctly` - Validates correct aggregation

### Nested Query Tests (1 test)
10. `test_resolve_user_with_nested_transactions` - Validates user with nested transaction data

### Error Handling Tests (2 tests)
11. `test_handle_invalid_user_id` - Validates null return for invalid user ID
12. `test_handle_invalid_transaction_id` - Validates null return for invalid transaction ID

## Success Criteria
- ✓ **PASS**: `tests/test.sh` exits with code 0 (all 13 tests pass)
- ✗ **FAIL**: `tests/test.sh` exits with non-zero code (one or more tests fail)

## Environment Variables
- `GRAPHQL_URL` - GraphQL endpoint (default: `http://localhost:4001`)
- `DEBUG` - Set to `true` to see detailed payloads in solution script

## Example Execution
```bash
# Set GraphQL endpoint (optional)
export GRAPHQL_URL="http://localhost:4001"

# Run full validation workflow
bash solutions/solve.sh && bash tests/test.sh
```


## Test Components
- **Solution Script**: `solutions/solve.sh` - Bash implementation of GraphQL client
- **Test Runner**: `tests/test.sh` - Orchestrates pytest execution
- **Test Suite**: `tests/test_outputs.py` - 13 pytest test cases validating GraphQL responses


