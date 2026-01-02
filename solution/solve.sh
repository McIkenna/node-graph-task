#!/usr/bin/env bash
set -e

load_userdata(){
  local user_ids="$1"
  local txn_ids="$2"

  Loaded_data=$(node ./src/controller.runner.js \
  --test-loaders \
  --user_ids "$user_ids" \
  --txn_ids "$txn_ids" )
  echo "$Loaded_data"

}
#User Queries
get_single_user(){
   local user_id="$1"
  Fetch_single_user=$(node ./src/resolvers.runner.js \
  --user \
  --id "$user_id" )
  echo "$Fetch_single_user"
}
fetch_all_users_with_pagination(){
  local limit="$1"
  local offset="$2"

Fetch_users_pagination=$(node ./src/resolvers.runner.js \
  --users \
  --limit "$limit" \
  --offset "$offset")
   echo "$Fetch_users_pagination"
}


load_all_users_without_limit_and_offset() {
Fetch_users_without_pagination=$(node ./src/resolvers.runner.js \
  --users)

  echo "$Fetch_users_without_pagination"
}

#Transaction Queries
fetch_single_transaction(){
  local id="$1"
  Fetch_single_transaction_by_id=$(node ./src/resolvers.runner.js \
  --transaction \
  --id "$id" )

  echo "$Fetch_single_transaction_by_id"

}

fetch_transactions_with_pagination() {
  local limit="$1"
  local offset="$2"
  Fetch_transactions_with_pagination=$(node ./src/resolvers.runner.js \
    --transactions \
    --limit "$limit" \
    --offset "$offset")

    echo "$Fetch_transactions_with_pagination"

}

fetch_transactions_without_pagination(){
  Fetch_transactions_without_pagination=$(node ./src/resolvers.runner.js \
    --transactions )

    echo "$Fetch_transactions_without_pagination"
}

#Nested_transactions
get_user_with_transactions() {
  local id="$1"
  local limit="$2"
  local offset="$3"
Fetch_user_transactions=$(node ./src/resolvers.runner.js \
  --user-transactions \
  --userId "$id" \
   --limit "$limit" \
    --offset "$offset")
  echo "$Fetch_user_transactions"
}
#Summary
get_user_summary() {
  local user_id="$1"
Fetch_user_summary=$(node ./src/resolvers.runner.js \
 --user-summary \
  --userId "$user_id")
  echo "$Fetch_user_summary"
}

get_user_with_summary_transactions() {
  local user_id="$1"
Fetch_user_transaction_summary=$(node ./src/resolvers.runner.js \
 --user-transactions-summary \
 --userId "$user_id")

 echo "$Fetch_user_transaction_summary"
}

main() {
  
    # Parse command
    local command="$1"
    shift || true
    
    case "$command" in
        load_user_data)
          load_userdata "$1" "$2"
          ;;
        fetch-user)
            get_single_user "$1"
            ;;
        fetch-users)
            load_all_users_without_limit_and_offset
        ;;
        fetch-users-pag)
            fetch_all_users_with_pagination "$1" "$2"
            ;;
        fetch-single-transaction)
            fetch_single_transaction "$1"
            ;;
        load-all-transactions)
            fetch_transactions_without_pagination
            ;;
        load-transactions-pag)
            fetch_transactions_with_pagination "$1" "$2"
            ;;
        load-user-summary)
            get_user_summary "$1"
            ;;
        handle-user-with_transaction)
            get_user_with_transactions "$1" "$2" "$3"
            ;;
        handle-user-summary-transaction)
            get_user_with_summary_transactions "$1"
            ;;
        *)
            echo -e "Error: Unknown command '$command'"
            echo ""
            exit 1
            ;;
    esac
}

# Run main if script is executed directly
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
    main "$@"
fi
