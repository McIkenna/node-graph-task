echo "Harbor script started"
set -euo pipefail # Exit on error

# Step 1: Navigate to working directory

#Step 2: Project setup
echo "Running Node.js solution"
ERROR_REQUEST=400
ERROR_INTERNAL=500

# Log error
log_error() {
    local message="$1"
    echo -e "Error: ${message}" >&2
}


# Error Handlers
internal_server_error() {
    local message="$1"
    log_error "$message"
    echo "{\"error\": \"INTERNAL_SERVER_ERROR\", \"message\": \"$message\"}"
    return $ERROR_INTERNAL
}

json_escape() {
    local str="$1"
    printf '%s' "$str" | sed 's/\\/\\\\/g; s/"/\\"/g; s/$/\\n/' | tr -d '\n'
}

execute_graphql_query() {
    local query="$1"
    local graphql_url="${GRAPHQL_URL:-http://localhost:4001}"
    local escaped_query
    escaped_query=$(json_escape "$query")
    # Create JSON payload properly
    payload="{\"query\":\"$escaped_query\"}"
   
  #  local payload=$(jq -n --arg q "$query" '{query: $q}')
    # Debug: show payload
    if [ "${DEBUG:-false}" = "true" ]; then
        echo "Payload:" >&2
        echo "$payload" >&2
    fi
    
    local response=$(curl -s -X POST "$graphql_url" \
        -H "Content-Type: application/json" \
        -d "$payload" 2>/dev/null)
    
    if [ $? -ne 0 ]; then
        internal_server_error "Failed to execute GraphQL query"
        return $ERROR_INTERNAL
    fi
    
    # Check for GraphQL errors
    local has_errors=$(echo "$response" -r 'has("errors")')
    
    if [ "$has_errors" = "true" ]; then
        local error_message=$(echo "$response" '.errors[0].message')
        log_error "GraphQL Error: $error_message"
    fi
    
    echo "$response"
    return 0
}


# Fetch single user by ID
get_single_user() {
    local user_id="$1"

    if [ -z "$user_id" ]; then
        bad_request "User ID is required"
        return $ERROR_REQUEST
    fi

    local query="
          query {
              user(id: \"$user_id\") {
                  id
                  name
                  email
              }
          }
          "

    execute_graphql_query "$query"
}



# Fetch users without paginations
load_all_users_without_limit_and_offset() {
  local query="
  query {
            users {
                id
                name
                email
            }
        }"

  execute_graphql_query "$query"
    # api_request "/api/users"
}

# Fetch users with pagination
fetch_all_users_with_pagination() {
    local limit="${1:-10}"
    local offset="${2:-0}"

    local query="
    query {
            users(limit: $limit, offset: $offset) {
                id
                name
                email
            }
        }"
    execute_graphql_query "$query"
}


# Fetch single transaction by ID
fetch_single_transaction() {
    local txn_id="$1"
    
    if [ -z "$txn_id" ]; then
        internal_server_error "Transaction ID is required"
        return $ERROR_INTERNAL
    fi

    local query="
    query GetTransaction {
            transaction(id: $txn_id) {
                id
                userId
                amount
                date
                type
                description
            }
        }
    "
    
   execute_graphql_query "$query"
}

# Load all transactions
fetch_transactions_without_pagination(){

  local user_id="$1"
  local query="
    query GetTransactions {
            transactions(userId: \"$user_id\") {
                items {
                    id
                    amount
                    type
                    description
                    date
                }
                total
                hasMore
            }
        }
    "
    
   execute_graphql_query "$query"
}

# Fetch transactions with pagination
fetch_transactions_with_pagination() {
    local user_id="$1"
    local limit="${2:-10}"
    local offset="${3:-0}"


    local query="
    query GetTransactions {
            transactions(userId: \"$user_id\", limit: $limit, offset: $offset) {
                items {
                    id
                    amount
                    type
                    description
                    date
                }
                total
                hasMore
            }
        }
    "
    
   execute_graphql_query "$query"
}

get_user_summary() {
    local user_id="$1"
    
    if [ -z "$user_id" ]; then
        bad_request "User ID is required"
        return $ERROR_REQUEST
    fi
    
    local query="
        query GetUserWithSummary{
            user(id: \"$user_id\") {
                id
                name
                email
                summary {
                    userId
                    totalIncome
                    totalExpense
                    balance
                    transactionCount
                }
            }
        }
    "
    
    execute_graphql_query "$query"
}

# Get user with transactions
get_user_with_no_transactions() {
    local user_id="$1"

    local query="
    query GetSummary {
            summary(userId: \"$user_id\") {
                userId
                totalIncome
                totalExpense
                balance
                transactionCount
            }
        }
    "

    execute_graphql_query "$query"
    
}

# Custom GraphQL query (allows user to pass any query)
execute_custom_graphql() {
    local query="$1"
    
    if [ -z "$query" ]; then
        bad_request "Query is required"
        return $ERROR_REQUEST
    fi
    
    execute_graphql_query "$query"
}




show_usage() {
    cat << EOF
GraphQL Data Loader - Bash Implementation

Usage: $0 <command> [options]

Commands:
    load-user <id>                      Load a single user by ID
    load-users                          Load all users
    load-users-pag[limit] [offset]      Fetch users with pagination
    
    load-single-transaction <id>        Load transaction by ID
    load-all-transactions <id1>         Load multiple transactions by a user
    load-transactions-pag [userId] [limit] [offset]  Fetch transactions
    
    load-user-summary <userId>         Get user summary with transactions
    handle-user-with_no_transaction <userId> [limit]     Get user with no transactions
    
    
Options:
    -h, --help                          Show this help message
    -p, --pretty                        Pretty print JSON output
    -v, --verbose                       Verbose output


Examples:
    $0 get_single_user 1
    $0 fetch-users 10 0
    $0 fetch-transactions 1 5 0
    $0 get-user-summary 1
    $0 get-user-full 1 5

EOF
}

# Main Script

main() {
  get_single_user 2
  load_all_users_without_limit_and_offset
  fetch_all_users_with_pagination 3 0
  fetch_single_transaction 2
  fetch_transactions_without_pagination 1
  fetch_transactions_with_pagination 1 3 0
  get_user_summary 1
  get_user_with_no_transactions 9999
  
    # Parse command
    # local command="$1"
    # shift || true
    
    # case "$command" in
    #     load-user)
    #         get_single_user "$1"
    #         ;;
    #     load-users)
    #         load_all_users_without_limit_and_offset
    #     ;;
    #     load-users-pag)
    #         fetch_all_users_with_pagination "$1" "$2"
    #         ;;
    #     load-single-transaction)
    #         fetch_single_transaction "$1"
    #         ;;
    #     load-all-transactions)
    #         fetch_transactions_without_pagination "$1"
    #         ;;
    #     load-transactions-pag)
    #         fetch_transactions_with_pagination "$1" "$2" "$3"
    #         ;;
    #     load-user-summary)
    #         get_user_summary "$1"
    #         ;;
    #     handle-user-with_no_transaction)
    #         get_user_with_no_transactions "$1"
    #         ;;
    #     -h|--help|help)
    #         show_usage
    #         ;;
    #     *)
    #         echo -e "Error: Unknown command '$command'"
    #         echo ""
    #         show_usage
    #         exit 1
    #         ;;
    # esac
}

# Run main if script is executed directly
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
    main "$@"
fi

echo "Task completed"
