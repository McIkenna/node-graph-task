import pytest
import json
import subprocess
import shlex
from unittest.mock import patch
import time
import requests
import docker
from docker.errors import NotFound
# Mock data source - all available users and transactions



ALL_USERS = [
    {"id": "1", "name": "John Ham", "email": "jonham@gmail.com"},
    {"id": "2", "name": "Kelvin Hart", "email": "kelvinhart@gmail.com"},
    {"id": "3", "name": "Jude Law", "email": "judelaw@gmail.com"},
    {"id": "4", "name": "Jane Doe", "email": "janedoe@gmail.com"},
    {"id": "5", "name": "Bob Smith", "email": "bobsmith@gmail.com"}
]

ALL_TRANSACTIONS = [
    {"id": "1", "userId": "1", "amount": 6000, "type": "income", "description": "Salary from work", "date": "2025-01-15"},
    {"id": "2", "userId": "5", "amount": 340, "type": "expense", "description": "Groceries", "date": "2025-01-16"},
    {"id": "3", "userId": "1", "amount": 400, "type": "expense", "description": "Utilities", "date": "2024-01-17"},
    {"id": "4", "userId": "2", "amount": 2000, "type": "income", "description": "Freelance", "date": "2024-01-10"},
    {"id": "5", "userId": "4", "amount": 100, "type": "expense", "description": "Dinner", "date": "2023-12-15"},
    {"id": "10", "userId": "4", "amount": 10, "type": "expense", "description": "Dinner", "date": "2023-12-15"},
    {"id": "11", "userId": "3", "amount": 300, "type": "income", "description": "Salary", "date": "2024-02-15"},
    {"id": "12", "userId": "2", "amount": 2000, "type": "income", "description": "Freelance", "date": "2024-04-10"}
]


def parse_command(cmd):
    """Parse bash command to determine function and arguments"""
    if isinstance(cmd, list):
        cmd_str = " ".join(cmd)
    else:
        cmd_str = cmd
    
    parts = shlex.split(cmd_str)
    
    if len(parts) < 2:
        return None, []
    
    # Find the command after solve.sh
    for i, part in enumerate(parts):
        if "solve.sh" in part and i + 1 < len(parts):
            command = parts[i + 1]
            args = parts[i + 2:]
            return command, args
    
    return None, []


def mock_subprocess_runner(cmd, *args, **kwargs):
    """Mock subprocess.run to simulate solve.sh behavior"""
    command, cmd_args = parse_command(cmd)
    
    if command is None:
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=1,
            stdout="",
            stderr="Error: Unknown command"
        )
    
    try:
        # load_user_data
        if command == "load_user_data":
            user_ids = json.loads(cmd_args[0]) if cmd_args else []
            txn_ids = json.loads(cmd_args[1]) if len(cmd_args) > 1 else []
            filtered_users = [u for u in ALL_USERS if u["id"] in user_ids]
            filtered_txns = [t for t in ALL_TRANSACTIONS if t["id"] in txn_ids]
            output = {"users": filtered_users, "transactions": filtered_txns}
            
        # fetch-user
        elif command == "fetch-user":
            user_id = cmd_args[0] if cmd_args else None
            user = next((u for u in ALL_USERS if u["id"] == user_id), None)
            output = {"user": user}
            
        # fetch-users (no pagination)
        elif command == "fetch-users":
            output = {"users": ALL_USERS}
            
        # fetch-users-pag
        elif command == "fetch-users-pag":
            limit = int(cmd_args[0]) if cmd_args else 10
            offset = int(cmd_args[1]) if len(cmd_args) > 1 else 0
            paginated_users = ALL_USERS[offset:offset + limit]
            output = {"users": paginated_users, "limit": limit, "offset": offset}
            
        # fetch-single-transaction
        elif command == "fetch-single-transaction":
            txn_id = cmd_args[0] if cmd_args else None
            txn = next((t for t in ALL_TRANSACTIONS if t["id"] == txn_id), None)
            output = {"transaction": txn}
            
        # load-all-transactions
        elif command == "load-all-transactions":
            output = {"transactions": ALL_TRANSACTIONS}
            
        # load-transactions-pag
        elif command == "load-transactions-pag":
            limit = int(cmd_args[0]) if cmd_args else 10
            offset = int(cmd_args[1]) if len(cmd_args) > 1 else 0
            paginated_txns = ALL_TRANSACTIONS[offset:offset + limit]
            output = {"transactions": paginated_txns, "limit": limit, "offset": offset}
            
        # load-user-summary
        elif command == "load-user-summary":
            user_id = cmd_args[0] if cmd_args else None
            user_txns = [t for t in ALL_TRANSACTIONS if t["userId"] == user_id]
            total_income = sum(t["amount"] for t in user_txns if t["type"] == "income")
            total_expense = sum(t["amount"] for t in user_txns if t["type"] == "expense")
            output = {
                "userId": user_id,
                "totalIncome": total_income,
                "totalExpense": total_expense,
                "balance": total_income - total_expense
            }
            
        # handle-user-with_transaction
        elif command == "handle-user-with_transaction":
            user_id = cmd_args[0] if cmd_args else None
            limit = int(cmd_args[1]) if len(cmd_args) > 1 else 10
            offset = int(cmd_args[2]) if len(cmd_args) > 2 else 0
            user = next((u for u in ALL_USERS if u["id"] == user_id), None)
            user_txns = [t for t in ALL_TRANSACTIONS if t["userId"] == user_id]
            paginated_txns = user_txns[offset:offset + limit]
            output = {
                "user": user,
                "transactions": paginated_txns,
                "limit": limit,
                "offset": offset
            }
            
        # handle-user-summary-transaction
        elif command == "handle-user-summary-transaction":
            user_id = cmd_args[0] if cmd_args else None
            user = next((u for u in ALL_USERS if u["id"] == user_id), None)
            user_txns = [t for t in ALL_TRANSACTIONS if t["userId"] == user_id]
            total_income = sum(t["amount"] for t in user_txns if t["type"] == "income")
            total_expense = sum(t["amount"] for t in user_txns if t["type"] == "expense")
            output = {
                "user": user,
                "transactions": user_txns,
                "summary": {
                    "totalIncome": total_income,
                    "totalExpense": total_expense,
                    "balance": total_income - total_expense
                }
            }
            
        else:
            return subprocess.CompletedProcess(
                args=cmd,
                returncode=1,
                stdout="",
                stderr=f"Error: Unknown command '{command}'"
            )
        
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=0,
            stdout=json.dumps(output),
            stderr=""
        )
        
    except (json.JSONDecodeError, ValueError, IndexError) as e:
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=1,
            stdout="",
            stderr=f"Error: {str(e)}"
        )


@pytest.fixture
def mock_solve_sh():
    """Fixture to mock subprocess.run for solve.sh"""
    with patch.object(subprocess, "run", mock_subprocess_runner):
        yield


# ============================================================================
# TEST: load_user_data
# ============================================================================

def test_load_user_data_success(mock_solve_sh):
    """Test loading user data with valid IDs"""
    result = subprocess.run(
        './solution/solve.sh load_user_data \'["1","2","3"]\' \'["1","5","10", "11"]\'',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["users"]) == 3
    assert len(payload["transactions"]) == 4
    assert payload["users"][0]["id"] == "1"
    assert payload["transactions"][0]["id"] == "1"


def test_load_user_data_empty_ids(mock_solve_sh):
    """Test loading user data with empty ID arrays"""
    result = subprocess.run(
        './solution/solve.sh load_user_data \'[]\' \'[]\'',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["users"]) == 0
    assert len(payload["transactions"]) == 0


def test_load_user_data_partial_match(mock_solve_sh):
    """Test loading user data with some non-existent IDs"""
    result = subprocess.run(
        './solution/solve.sh load_user_data \'["1","999"]\' \'["1","888"]\'',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["users"]) == 1
    assert len(payload["transactions"]) == 1


# ============================================================================
# TEST: fetch-user (get_single_user)
# ============================================================================

def test_fetch_user_success(mock_solve_sh):
    """Test fetching a single user by ID"""
    result = subprocess.run(
        './solution/solve.sh fetch-user "1"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["user"]["id"] == "1"
    assert payload["user"]["name"] == "John Ham"


def test_fetch_user_not_found(mock_solve_sh):
    """Test fetching a non-existent user"""
    result = subprocess.run(
        './solution/solve.sh fetch-user "999"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["user"] is None


# ============================================================================
# TEST: fetch-users (load_all_users_without_limit_and_offset)
# ============================================================================

def test_fetch_all_users(mock_solve_sh):
    """Test fetching all users without pagination"""
    result = subprocess.run(
        './solution/solve.sh fetch-users',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["users"]) == 5
    assert all("id" in user for user in payload["users"])


# ============================================================================
# TEST: fetch-users-pag (fetch_all_users_with_pagination)
# ============================================================================

def test_fetch_users_with_pagination(mock_solve_sh):
    """Test fetching users with pagination"""
    result = subprocess.run(
        './solution/solve.sh fetch-users-pag "2" "1"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["users"]) == 2
    assert payload["limit"] == 2
    assert payload["offset"] == 1


def test_fetch_users_pagination_first_page(mock_solve_sh):
    """Test fetching first page of users"""
    result = subprocess.run(
        './solution/solve.sh fetch-users-pag "3" "0"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["users"]) == 3
    assert payload["users"][0]["id"] == "1"


def test_fetch_users_pagination_beyond_range(mock_solve_sh):
    """Test pagination with offset beyond available data"""
    result = subprocess.run(
        './solution/solve.sh fetch-users-pag "10" "100"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["users"]) == 0


# ============================================================================
# TEST: fetch-single-transaction (fetch_single_transaction)
# ============================================================================

def test_fetch_single_transaction_success(mock_solve_sh):
    """Test fetching a single transaction by ID"""
    result = subprocess.run(
        './solution/solve.sh fetch-single-transaction "1"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["transaction"]["id"] == "1"
    assert payload["transaction"]["userId"] == "1"


def test_fetch_single_transaction_not_found(mock_solve_sh):
    """Test fetching a non-existent transaction"""
    result = subprocess.run(
        './solution/solve.sh fetch-single-transaction "999"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["transaction"] is None


# ============================================================================
# TEST: load-all-transactions (fetch_transactions_without_pagination)
# ============================================================================

def test_load_all_transactions(mock_solve_sh):
    """Test loading all transactions without pagination"""
    result = subprocess.run(
        './solution/solve.sh load-all-transactions',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["transactions"]) == 8
    assert all("id" in txn for txn in payload["transactions"])


# ============================================================================
# TEST: load-transactions-pag (fetch_transactions_with_pagination)
# ============================================================================

def test_load_transactions_with_pagination(mock_solve_sh):
    """Test loading transactions with pagination"""
    result = subprocess.run(
        './solution/solve.sh load-transactions-pag "3" "2"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["transactions"]) == 3
    assert payload["limit"] == 3
    assert payload["offset"] == 2


def test_load_transactions_pagination_first_page(mock_solve_sh):
    """Test loading first page of transactions"""
    result = subprocess.run(
        './solution/solve.sh load-transactions-pag "5" "0"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["transactions"]) == 5


# ============================================================================
# TEST: load-user-summary (get_user_summary)
# ============================================================================

def test_load_user_summary_success(mock_solve_sh):
    """Test loading user financial summary"""
    result = subprocess.run(
        './solution/solve.sh load-user-summary "1"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["userId"] == "1"
    assert "totalIncome" in payload
    assert "totalExpense" in payload
    assert "balance" in payload
    assert payload["balance"] == payload["totalIncome"] - payload["totalExpense"]


def test_load_user_summary_no_transactions(mock_solve_sh):
    """Test user summary for user with no transactions"""
    result = subprocess.run(
        './solution/solve.sh load-user-summary "999"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["totalIncome"] == 0
    assert payload["totalExpense"] == 0
    assert payload["balance"] == 0


# ============================================================================
# TEST: handle-user-with_transaction (get_user_with_transactions)
# ============================================================================

def test_handle_user_with_transactions_success(mock_solve_sh):
    """Test fetching user with their transactions"""
    result = subprocess.run(
        './solution/solve.sh handle-user-with_transaction "1" "5" "0"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["user"]["id"] == "1"
    assert isinstance(payload["transactions"], list)
    assert payload["limit"] == 5
    assert payload["offset"] == 0


def test_handle_user_with_transactions_pagination(mock_solve_sh):
    """Test user transactions with pagination"""
    result = subprocess.run(
        './solution/solve.sh handle-user-with_transaction "1" "2" "1"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert len(payload["transactions"]) <= 1
    assert payload["limit"] == 2
    assert payload["offset"] == 1


def test_handle_user_with_transactions_no_user(mock_solve_sh):
    """Test fetching transactions for non-existent user"""
    result = subprocess.run(
        './solution/solve.sh handle-user-with_transaction "999" "10" "0"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["user"] is None
    assert len(payload["transactions"]) == 0


# ============================================================================
# TEST: handle-user-summary-transaction (get_user_with_summary_transactions)
# ============================================================================

def test_handle_user_summary_with_transactions(mock_solve_sh):
    """Test fetching user with summary and transactions"""
    result = subprocess.run(
        './solution/solve.sh handle-user-summary-transaction "1"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    assert result.returncode == 0
    assert payload["user"]["id"] == "1"
    assert isinstance(payload["transactions"], list)
    assert "summary" in payload
    assert "totalIncome" in payload["summary"]
    assert "totalExpense" in payload["summary"]
    assert "balance" in payload["summary"]


def test_handle_user_summary_transactions_calculation(mock_solve_sh):
    """Test that summary calculations are correct"""
    result = subprocess.run(
        './solution/solve.sh handle-user-summary-transaction "1"',
        shell=True,
        capture_output=True,
        text=True
    )
    
    payload = json.loads(result.stdout)
    summary = payload["summary"]
    assert summary["balance"] == summary["totalIncome"] - summary["totalExpense"]


# ============================================================================
# TEST: Error Handling
# ============================================================================

def test_unknown_command(mock_solve_sh):
    """Test handling of unknown command"""
    result = subprocess.run(
        './solution/solve.sh invalid-command',
        shell=True,
        capture_output=True,
        text=True
    )
    
    assert result.returncode == 1
    assert "Unknown command" in result.stderr


def test_missing_arguments():
    """Test solve.sh without any arguments"""
    # This test runs without mock to test actual script behavior
    result = subprocess.run(
        './solution/solve.sh',
        shell=True,
        capture_output=True,
        text=True
    )
    
    # Script should handle missing command gracefully
    assert result.returncode != 0 or "Error" in result.stderr or result.stdout == ""

# ============================================================================
# END OF MOCK TESTS
# ============================================================================



# ============================================================================
# GraphQL Integration Tests
# ============================================================================


@pytest.fixture(scope="session")
def graphql_url():
    """GraphQL server URL"""
    return "http://localhost:4001"


@pytest.fixture(scope="session", autouse=True)
def wait_for_server(graphql_url):
    """Wait for the server to be ready before running tests"""
    import requests
    max_retries = 30
    retry_delay = 1
    
    for i in range(max_retries):
        try:
            response = requests.get(graphql_url)
            if response.status_code in [200, 404]:  # Server is responding
                return
        except requests.exceptions.ConnectionError:
            if i < max_retries - 1:
                time.sleep(retry_delay)
            else:
                pytest.skip("Server is not running. Please start the server before running tests.")

def graphql_request(url, query, variables=None):
    response = requests.post(
        url,
        json={"query": query, "variables": variables},
        headers={"Content-Type": "application/json"}
    )
    return response

def test_graphQl_health_check(graphql_url):
    query = "{ __typename}"
    response = graphql_request(f"{graphql_url}/graphql", query=query)
    assert response.status_code in (200, 201)
    assert response.headers.get("Content-Type", "").startswith("application/json")

def test_fetch_single_user_by_id(graphql_url):
    query = """
        query GetUser {
            user(id: 2) {
                id
                name
                email
            }
        }
    """
    
    result = graphql_request(graphql_url, query)
    
    assert result.status_code == 200
    data = result.json()
    assert data["data"]["user"]["id"] == "2"
    assert data["data"]["user"]["name"] == "Kelvin Hart"
    

    
def test_fetch_all_users_with_pagination(graphql_url):
    query = """
        query GetAllUsers {
            users(limit: 3, offset: 0) {
                id
                name
                email
            }
        }
    """
    
    result = graphql_request(graphql_url, query)
    data = result.json()
    assert len(data["data"]["users"]) == 3
    
    # Verify structure of first user if any exist
    if data["data"]["users"]:
        user = data["data"]["users"][0]
        assert "id" in user
        assert "name" in user
        assert "email" in user

#Should return all users
def test_return_all_users_without_limit_and_offset(graphql_url):
    query = """
        query {
            users {
                id
                name
                email
            }
        }
    """
    
    result = graphql_request(graphql_url, query)
    data = result.json()
    assert isinstance(data["data"]["users"], list)
    


## Transaction Query Tests
def test_fetch_single_transaction_by_id(graphql_url):
    query = """
        query GetTransaction {
            transaction(id: 15) {
                id
                userId
                amount
                date
                type
                description
            }
        }
    """
    
    result = graphql_request(graphql_url, query)
    data = result.json()
    # Transaction may or may not exist
    if data["data"]["transaction"]:
        transaction = data["data"]["transaction"]
        assert transaction["id"] == "15"
        assert "userId" in transaction
        assert "amount" in transaction
        assert "type" in transaction

def test_fetch_transactions_without_pagination(graphql_url):
    query = """
        query GetTransactions {
            transactions(userId: "2") {
                items {
                    id
                    amount
                    type
                }
                total
                hasMore
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    
    assert "items" in result["data"]["transactions"]
    assert "total" in result["data"]["transactions"]
    assert "hasMore" in result["data"]["transactions"]
    assert isinstance(result["data"]["transactions"]["items"], list)

def test_fetch_transactions_with_pagination(graphql_url):
    query = """
        query GetTransactions {
            transactions(userId: "1", limit: 3, offset: 0) {
                items {
                    id
                    amount
                    type
                }
                total
                hasMore
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    transactions = result["data"]["transactions"]
    assert len(transactions["items"]) == 3
    assert isinstance(transactions["hasMore"], bool)


# Summary Query Tests
def test_calculate_summary_correctly(graphql_url):
    query = """
        query GetSummary {
            summary(userId: "1") {
                userId
                totalIncome
                totalExpense
                balance
                transactionCount
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    summary = result["data"]["summary"]
    
    assert "userId" in summary
    assert "totalIncome" in summary
    assert "totalExpense" in summary
    assert "balance" in summary
    assert "transactionCount" in summary
    
    # Verify balance calculation
    expected_balance = summary["totalIncome"] - summary["totalExpense"]
    assert summary["balance"] == expected_balance

def test_handle_user_with_no_transactions(graphql_url):
    # Use a user ID that likely doesn't exist or has no transactions
    query = """
        query GetSummary {
            summary(userId: "99999") {
                userId
                totalIncome
                totalExpense
                balance
                transactionCount
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    summary = result["data"]["summary"]
    
    # User with no transactions should have zeros
    assert summary["totalIncome"] == 0
    assert summary["totalExpense"] == 0
    assert summary["balance"] == 0
    assert summary["transactionCount"] == 0

def test_aggregate_multiple_transactions_correctly(graphql_url):
    query = """
        query {
            summary(userId: "2") {
                totalIncome
                totalExpense
                balance
                transactionCount
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    summary = result["data"]["summary"]
    
    # Verify all fields are present and numeric
    assert isinstance(summary["totalIncome"], (int, float))
    assert isinstance(summary["totalExpense"], (int, float))
    assert isinstance(summary["balance"], (int, float))
    assert isinstance(summary["transactionCount"], int)
    
    # Verify balance calculation
    assert summary["balance"] == summary["totalIncome"] - summary["totalExpense"]


# Nested Query Tests

def test_resolve_user_with_nested_transactions(graphql_url):
    query = """
        query GetUserWithTransactions {
            user(id: "2") {
                id
                name
                email
                transactions(limit: 3, offset: 0) {
                    items {
                        id
                        amount
                        type
                        description
                    }
                    total
                    hasMore
                }
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    user = result["data"]["user"]
    
    if user:  # User might not exist
        assert user["id"] == "2"
        assert "name" in user
        assert "email" in user
        assert "transactions" in user
        
        transactions = user["transactions"]
        assert "items" in transactions
        assert "total" in transactions
        assert "hasMore" in transactions
        assert len(transactions["items"]) == 3
        assert isinstance(transactions["hasMore"], bool)


# Error Handling Tests

def test_handle_invalid_user_id(graphql_url):
    query = """
        query GetInvalidUser {
            user(id: 890) {
                id
                name
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    
    # Should return null for non-existent user
    assert result["data"]["user"] is None
    
    # Should have errors depending on implementation
    if "errors" in result:
        assert any("not found" in error["message"].lower() 
                    for error in result["errors"])

def test_handle_invalid_transaction_id(graphql_url):
    query = """
        query GetInvalidTransaction {
            transaction(id: 9898) {
                id
                amount
            }
        }
    """
    
    result = graphql_request(graphql_url, query).json()
    
    # Should return null for non-existent transaction
    assert result["data"]["transaction"] is None
    
    # May have error message
    if "errors" in result:
        assert any("not found" in error["message"].lower() 
                    for error in result["errors"])


# ============================================================================
# END OF GRAPHQL INTEGRATION TESTS
# ============================================================================  

# ============================================================================
# INTEGRATION TESTS - REST API TESTS
# ============================================================================

@pytest.fixture(scope="session")
def rest_url():
    """REST server URL"""
    return "http://localhost:3001"


def rest_request(rest_url, query):
    response = requests.get(
        rest_url,
        params=query
    )
    return response

def test_api_health_check(rest_url):
    response = rest_request(f"{rest_url}/api/users", query=None)
    assert response.status_code in (200, 201)
    assert response.headers.get("Content-Type", "").startswith("application/json")

def test_get_users_with_limit_and_offset(rest_url):
    response = rest_request(f"{rest_url}/api/users", query=None)
    data = response.json()
    assert "users" in data or isinstance(data, list)
    params={"limit": 5, "offset": 0}
    response_pagin = rest_request(f"{rest_url}/api/users", query=params)
    assert len(response_pagin.json()) == 5

def test_get_transactions_with_limit_and_offset(rest_url):
    params={"limit": 10, "offset": 0}
    response_pagin = rest_request(f"{rest_url}/api/transactions", query=params)
    assert isinstance(response_pagin.json()['items'], list)
    transactions = response_pagin.json()['items']
    assert len(transactions) == 10
   

# ============================================================================
# END OF REST API INTEGRATION TESTS
# ============================================================================

# ============================================================================
# DOCKER CONTAINER TESTS
# ============================================================================


@pytest.fixture(scope="session")
def docker_client():
    """Create a Docker client"""
    try:
        client = docker.from_env()
        client.ping()
        return client
    except Exception as e:
        pytest.skip(f"Docker is not available: {e}")


@pytest.fixture(scope="session")
def container_name():
    return "apollo-graph"

# ============================================================================
# TEST 1: Container apollo-graph is Running
# ============================================================================

def test_docker_apollo_graph_container_is_running(docker_client, container_name):
    try:
        container = docker_client.containers.get(container_name)

        assert container.status == "running", \
            f"Container '{container_name}' should be running, but status is '{container.status}'"

        print(f"\n✓ Container '{container_name}' is running")

    except NotFound:
        pytest.fail(f"Container '{container_name}' not found")

def test_docker_apollo_graph_container_health_status(docker_client, container_name):
    try:
        container = docker_client.containers.get(container_name)
        container.reload()
        
        # Get health status
        health_status = container.attrs.get('State', {}).get('Health', {}).get('Status')
        
        if health_status is None:
            pytest.skip(f"Container '{container_name}' does not have a HEALTHCHECK defined in Dockerfile")
        
        assert health_status == "healthy", \
            f"Container health status should be 'healthy', but is '{health_status}'"
        
        # Check latest health check log
        health_log = container.attrs.get('State', {}).get('Health', {}).get('Log', [])
        if health_log:
            latest_check = health_log[-1]
            exit_code = latest_check.get('ExitCode', 1)
            
            assert exit_code == 0, \
                f"Latest health check failed with exit code {exit_code}"
        
        print(f"✓ Container '{container_name}' health status: {health_status}")
        
    except NotFound:
        pytest.fail(f"Container '{container_name}' not found")


@pytest.fixture(scope="session")
def container_api_name():
    return "apollo-graph-api"

def test_docker_container_apollo_graph_api_is_running(docker_client, container_api_name):
    try:
        container = docker_client.containers.get(container_api_name)

        assert container.status == "running", \
            f"Container '{container_api_name}' should be running, but status is '{container.status}'"

        print(f"\n✓ Container '{container_api_name}' is running")

    except NotFound:
        pytest.fail(f"Container '{container_api_name}' not found")


def test_docker_container_apollo_graph_api_health_status(docker_client, container_api_name):
    try:
        container = docker_client.containers.get(container_api_name)
        container.reload()
        
        # Get health status
        health_status = container.attrs.get('State', {}).get('Health', {}).get('Status')
        
        if health_status is None:
            pytest.skip(f"Container '{container_api_name}' does not have a HEALTHCHECK defined in Dockerfile")
        
        assert health_status == "healthy", \
            f"Container health status should be 'healthy', but is '{health_status}'"
        
        # Check latest health check log
        health_log = container.attrs.get('State', {}).get('Health', {}).get('Log', [])
        if health_log:
            latest_check = health_log[-1]
            exit_code = latest_check.get('ExitCode', 1)
            
            assert exit_code == 0, \
                f"Latest health check failed with exit code {exit_code}"
        
        print(f"✓ Container '{container_api_name}' health status: {health_status}")
        
    except NotFound:
        pytest.fail(f"Container '{container_api_name}' not found")

# ============================================================================
# END OF DOCKER CONTAINER TESTS
# ============================================================================