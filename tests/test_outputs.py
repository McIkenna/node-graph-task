import pytest
import requests


@pytest.fixture(scope="session")
def graphql_url():
    return "http://localhost:4001"


def graphql_request(url, query, variables=None):
    response = requests.post(
        url,
        json={"query": query, "variables": variables},
        headers={"Content-Type": "application/json"}
    )
    return response


# User Query Tests

# def test_return_null_for_nonexistent_user(graphql_url):
#     query = """
#         query GetUser {
#             user(id:70) {
#                 id
#                 name
#             }
#         }
#     """
    
#     result = graphql_request(graphql_url, query)
#     # assert result.status_code == 200
#     data = result.json()
#     print('data response', data)
#     assert "errors" not in data
    # assert data["data"]["user"] is None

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
    
    result = graphql_request(graphql_url, query).json();
    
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
