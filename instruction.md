# Build Apollo GraphQL Server with REST Integration

Your task is to implement a Node.js Apollo GraphQL server that integrates two REST API services (`/api/users` and `/api/transactions`) into a unified GraphQL schema with proper caching, pagination, and error handling.

## Overview
- Consolidates REST endpoints into a single GraphQL interface
- Implements efficient data loading with DataLoader
- Provides comprehensive error handling
- Supports pagination and nested queries
- Runs in Docker container (apollo-graph)
- Add a test case in /app/tests/test_outputs.py
- create a solution in /app/solution/solve.sh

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


### 5. REST API Integration

Connect to these REST endpoints:
- `GET /api/users` - List users (supports limit, offset)
- `GET /api/transactions` - List transactions (supports userId, limit, offset)

Use environment variables:
```javascript
const USERS_API = process.env.USERS_API || 'http://localhost:3001/api/users';
const TRANSACTIONS_API = process.env.TRANSACTIONS_API || 'http://localhost:3001/api/transactions';
```

### 6. Docker Configuration

Create Dockerfiles and docker-compose.yml:

**Requirements:**
- Use Node.js 20 base image
- Set up health checks for both services
- Configure proper networking between containers
- Set resource limits (2 CPU, 2GB RAM)

**Dockerfile structure:**
```dockerfile
FROM node:20-slim
RUN apt-get update && apt-get install -y curl \
    && rm -rf /var/lib/apt/lists/*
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
This benchmark validates outputs generated by `solution/solve.sh` against test cases using the test runner `tests/test.sh`.

## Prerequisites
- GraphQL server running at `http://localhost:4001`
- Python 3.13 with pytest and requests library installed
- Bash shell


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
- **Location**: `solution/solve.sh`
- **Test Functions**: Multiple bash commands 

## Test Cases Covered

# Application Instructions
This application provides a bash-based interface for managing users and transactions data through GraphQL resolvers. It includes comprehensive test coverage using pytest with mocked subprocess calls.

## Prerequisites
- Node.js (v20 or higher)
- Python 3.7+
- pytest
- Bash shell

## Installation

### 1. Install Node.js Dependencies
```bash
npm install
```

### 2. Install Python Dependencies
```bash
pip install pytest
```

## Project Structure
```
.
├── solution/
│   └── solve.sh              # Main bash script with all commands
├── src/
│   ├── controller.runner.js  # Data loader controller
│   └── resolvers.runner.js   # GraphQL resolvers runner
├── tests/
│   └── test_outputs.py       # Pytest test suite
└── instruction.md           # This file
```

## Running the Application

### Basic Command Structure
```bash
./solution/solve.sh <command> [arguments...]
```

### Available Commands

#### 1. Load User Data
Load specific users and transactions by their IDs.

```bash
./solution/solve.sh load_user_data '["1","2","3"]' '["10","11","12"]'
```

**Arguments:**
- First argument: JSON array of user IDs
- Second argument: JSON array of transaction IDs

**Returns:** JSON with filtered users and transactions

---

#### 2. Fetch Single User
Retrieve a single user by ID.

```bash
./solution/solve.sh fetch-user "1"
```

**Arguments:**
- User ID (string)

**Returns:** JSON with user object

---

#### 3. Fetch All Users (No Pagination)
Retrieve all users without pagination.

```bash
./solution/solve.sh fetch-users
```

**Returns:** JSON with all users

---

#### 4. Fetch Users with Pagination
Retrieve users with pagination support.

```bash
./solution/solve.sh fetch-users-pag "10" "0"
```

**Arguments:**
- Limit: Number of users to return
- Offset: Starting position

**Returns:** JSON with paginated users

---

#### 5. Fetch Single Transaction
Retrieve a single transaction by ID.

```bash
./solution/solve.sh fetch-single-transaction "1"
```

**Arguments:**
- Transaction ID (string)

**Returns:** JSON with transaction object

---

#### 6. Load All Transactions (No Pagination)
Retrieve all transactions without pagination.

```bash
./solution/solve.sh load-all-transactions
```

**Returns:** JSON with all transactions

---

#### 7. Load Transactions with Pagination
Retrieve transactions with pagination support.

```bash
./solution/solve.sh load-transactions-pag "5" "0"
```

**Arguments:**
- Limit: Number of transactions to return
- Offset: Starting position

**Returns:** JSON with paginated transactions

---

#### 8. Load User Summary
Get financial summary for a specific user.

```bash
./solution/solve.sh load-user-summary "1"
```

**Arguments:**
- User ID (string)

**Returns:** JSON with totalIncome, totalExpense, and balance

---

#### 9. Handle User with Transactions
Get user data along with their transactions (paginated).

```bash
./solution/solve.sh handle-user-with_transaction "1" "5" "0"
```

**Arguments:**
- User ID (string)
- Limit: Number of transactions to return
- Offset: Starting position

**Returns:** JSON with user object and paginated transactions

---

#### 10. Handle User Summary with Transactions
Get user data with all transactions and financial summary.

```bash
./solution/solve.sh handle-user-summary-transaction "1"
```

**Arguments:**
- User ID (string)

**Returns:** JSON with user, all transactions, and summary (totalIncome, totalExpense, balance)

---

## Running Tests

### 2. Run All Tests
Execute the test runner:
```bash
bash tests/test.sh
```
**What it does:**
- Runs pytest on `tests/test_outputs.py`
- Validates 43 test cases covering:
  - User queries (fetch single user, all users, paginated users)
  - Transaction queries (fetch single transaction, with/without pagination)
  - Summary calculations (correct aggregation, zero balances for non-existent users)
  - Nested queries (user with transactions)
  - Error handling (invalid IDs, non-existent records)
  - Docker checks

### Test Architecture
- **Entry Point**: `tests/test.sh` - Main test orchestration script
- **Test Implementation**: `tests/test_outputs.py` - Pytest test cases
- **Framework**: pytest (called by test.sh)
- **Test Functions**: Multiple test functions (e.g., `test_fetch_single_user_by_id()`, `test_return_all_users_without_limit_and_offset()`, `test_fetch_transactions_with_pagination()`, etc.)


### Run Python Specific Tests
```bash
pytest tests/test_outputs.py -v
```

### Run Specific Test
```bash
pytest tests/test_outputs.py::test_load_user_data_success -v
```

### Run Tests with Coverage
```bash
pytest tests/test_outputs.py --cov=solution --cov-report=html
```

## Test Cases Documentation


### 1. Load User Data Tests

#### `test_load_user_data_success`
- **Purpose:** Verify loading users and transactions with valid IDs
- **Input:** User IDs: ["1","2","3"], Transaction IDs: ["1","5","10"]
- **Expected:** 3 users and 3 transactions returned

#### `test_load_user_data_empty_ids`
- **Purpose:** Test behavior with empty ID arrays
- **Input:** Empty arrays for both users and transactions
- **Expected:** Empty results, no errors

#### `test_load_user_data_partial_match`
- **Purpose:** Test with mix of valid and invalid IDs
- **Input:** User IDs: ["1","999"], Transaction IDs: ["1","888"]
- **Expected:** Only valid IDs returned (1 user, 1 transaction)

---

### 2. Fetch Single User Tests

#### `test_fetch_user_success`
- **Purpose:** Fetch existing user by ID
- **Input:** User ID "1"
- **Expected:** User object with id "1" and name "John Ham"

#### `test_fetch_user_not_found`
- **Purpose:** Test fetching non-existent user
- **Input:** User ID "999"
- **Expected:** User field is null, no error

---

### 3. Fetch All Users Tests

#### `test_fetch_all_users`
- **Purpose:** Retrieve all users without pagination
- **Expected:** All 5 users returned with complete data

---

### 4. Fetch Users with Pagination Tests

#### `test_fetch_users_with_pagination`
- **Purpose:** Test pagination parameters
- **Input:** Limit: 2, Offset: 1
- **Expected:** 2 users returned starting from index 1

#### `test_fetch_users_pagination_first_page`
- **Purpose:** Test first page retrieval
- **Input:** Limit: 3, Offset: 0
- **Expected:** First 3 users with id "1" as first result

#### `test_fetch_users_pagination_beyond_range`
- **Purpose:** Test pagination beyond available data
- **Input:** Limit: 10, Offset: 100
- **Expected:** Empty array, no error

---

### 5. Fetch Single Transaction Tests

#### `test_fetch_single_transaction_success`
- **Purpose:** Fetch existing transaction by ID
- **Input:** Transaction ID "1"
- **Expected:** Transaction object with id "1" and userId "1"

#### `test_fetch_single_transaction_not_found`
- **Purpose:** Test fetching non-existent transaction
- **Input:** Transaction ID "999"
- **Expected:** Transaction field is null, no error

---

### 6. Load All Transactions Tests

#### `test_load_all_transactions`
- **Purpose:** Retrieve all transactions without pagination
- **Expected:** All 8 transactions returned with complete data

---

### 7. Load Transactions with Pagination Tests

#### `test_load_transactions_with_pagination`
- **Purpose:** Test transaction pagination
- **Input:** Limit: 3, Offset: 2
- **Expected:** 3 transactions starting from index 2

#### `test_load_transactions_pagination_first_page`
- **Purpose:** Test first page of transactions
- **Input:** Limit: 5, Offset: 0
- **Expected:** First 5 transactions

---

### 8. Load User Summary Tests

#### `test_load_user_summary_success`
- **Purpose:** Calculate financial summary for user
- **Input:** User ID "1"
- **Expected:** JSON with totalIncome, totalExpense, and balance
- **Validation:** balance = totalIncome - totalExpense

#### `test_load_user_summary_no_transactions`
- **Purpose:** Test summary for user with no transactions
- **Input:** User ID "999"
- **Expected:** All financial values are 0

---

### 9. Handle User with Transactions Tests

#### `test_handle_user_with_transactions_success`
- **Purpose:** Fetch user with their paginated transactions
- **Input:** User ID "1", Limit: 5, Offset: 0
- **Expected:** User object + array of transactions

#### `test_handle_user_with_transactions_pagination`
- **Purpose:** Test pagination for user transactions
- **Input:** User ID "1", Limit: 1, Offset: 1
- **Expected:** Single transaction at offset 1

#### `test_handle_user_with_transactions_no_user`
- **Purpose:** Test with non-existent user
- **Input:** User ID "999"
- **Expected:** User is null, transactions array is empty

---

### 10. Handle User Summary with Transactions Tests

#### `test_handle_user_summary_with_transactions`
- **Purpose:** Get complete user data with summary
- **Input:** User ID "1"
- **Expected:** User object + all transactions + summary object

#### `test_handle_user_summary_transactions_calculation`
- **Purpose:** Verify summary calculations are correct
- **Input:** User ID "1"
- **Expected:** balance = totalIncome - totalExpense

---

### 11. Error Handling Tests

#### `test_unknown_command`
- **Purpose:** Test handling of invalid commands
- **Input:** Command "invalid-command"
- **Expected:** Return code 1, error message in stderr

#### `test_missing_arguments`
- **Purpose:** Test script with no arguments
- **Input:** No command provided
- **Expected:** Non-zero return code or error message

### 12. Docker Health Check
### `test_docker_apollo_graph_container_is_running`
- **Purpose:** Test that the Docker container for apollo-graph exists and is running
- **Input:** container name "apollo-graph" and environment variables
- **Expected:** apollo-graph container status is 'running'

### `test_docker_apollo_graph_container_health_status`
- **Purpose:** Test the Docker container for apollo-graph health status
- **Input:** container name "apollo-graph" and environment variables
- **Expected:** Validates apollo-graph container health status is 'healthy'

### `test_docker_apollo_graph_api_container_is_running`
- **Purpose:** Test that the Docker container for apollo-graph-api exists and is running
- **Input:** container name "apollo-graph-api" and environment variables
- **Expected:** apollo-graph-api container status is 'running'

### `test_docker_container_apollo_graph_api_health_status`
- **Purpose:** Test the Docker container for apollo-graph-api health status
- **Input:** container name "apollo-graph-api" and environment variables
- **Expected:** Validates apollo-graph-api container health status is 'healthy'

## Mock Data Structure

### Users
```json
{
  "id": "1",
  "name": "John Ham",
  "email": "jonham@gmail.com"
}
```

### Transactions
```json
{
  "id": "1",
  "userId": "1",
  "amount": 6000,
  "type": "income",
  "description": "Salary from work",
  "date": "2025-01-15"
}
```


### GRAPHQL_QUERY TEST
Test performed on an already running GraphQl server

### GraphQl Health Check
0. `test_graphQl_health_check` - Test to ensure graphql working fine
### User Graph Query Tests (4 tests)
1. `test_fetch_single_user_by_id` - Validates fetching user by ID
2. `test_fetch_all_users_with_pagination` - Validates paginated user results
3. `test_return_all_users_without_limit_and_offset` - Validates fetching all users without pagination

### Transaction Graph Query Tests (3 tests)
4. `test_fetch_single_transaction_by_id` - Validates fetching transaction by ID
5. `test_fetch_transactions_without_pagination` - Validates all transactions for a user
6. `test_fetch_transactions_with_pagination` - Validates paginated transactions

### Summary Graph Query Tests (3 tests)
7. `test_calculate_summary_correctly` - Validates balance calculation (totalIncome - totalExpense)
8. `test_handle_user_with_no_transactions` - Validates zero values for non-existent user
9. `test_aggregate_multiple_transactions_correctly` - Validates correct aggregation

### Nested Graph Query Tests (1 test)
10. `test_resolve_user_with_nested_transactions` - Validates user with nested transaction data

### Error Handling Graph Query Tests (2 tests)
11. `test_handle_invalid_user_id` - Validates null return for invalid user ID
12. `test_handle_invalid_transaction_id` - Validates null return for invalid transaction ID

### REST_API TEST
Test performed on an already running Rest end point server

### Performed Health Check
1. `test_api_health_check` - Validate that the server is running
2. `test_get_users_with_limit_and_offset` - Validates that paginated users are retrieved
3. `test_get_transactions_with_limit_and_offset` - Validates that paginated transactions are retrieved

## Error Handling

The application handles the following error scenarios:
- Unknown commands → Returns error message and exit code 1
- Missing arguments → Script exits with error
- Invalid JSON in arguments → Handled by Node.js runner
- Non-existent IDs → Returns null or empty arrays (graceful handling)

## Troubleshooting

### Tests Fail with "command not found"
Ensure `solve.sh` has execute permissions:
```bash
chmod +x solution/solve.sh
```

### Mock Not Working
Verify pytest fixture is properly applied:
```bash
pytest tests/test_outputs.py -v -s
```

## Best Practices

1. **Always quote JSON arrays** in bash commands to prevent parsing errors
2. **Use pagination** for large datasets to improve performance
3. **Check return codes** in production scripts
4. **Validate IDs** before making requests
5. **Run tests** before deploying changes

## Contributing

When adding new commands:
1. Add function to `solve.sh`
2. Update the `main()` case statement
3. Create corresponding test cases in `test_outputs.py`
4. Update this documentation


## Success Criteria
- ✓ **PASS**: `tests/test.sh` exits with code 0 (all 43 tests pass)
- ✗ **FAIL**: `tests/test.sh` exits with non-zero code (one or more tests fail)

# Run full validation workflow
bash solution/solve.sh && bash tests/test.sh
```


## Test Components
- **Solution Script**: `solution/solve.sh` - Bash implementation of GraphQL client
- **Test Runner**: `tests/test.sh` - Orchestrates pytest execution
- **Test Suite**: `tests/test_outputs.py` - 43 pytest test cases validating GraphQL responses


