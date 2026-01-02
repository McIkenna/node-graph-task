import {
    fetchUsers,
    fetchTransactions,
    calculateSummary,
    createUserLoader,
    createTransactionLoader
} from "./controller.js";

const args = process.argv.slice(2);

const getArg = (name, defaultVal = null) => {
    const idx = args.indexOf(name);
    return idx !== -1 ? args[idx + 1] : defaultVal;
};

(async () => {
    try {
        if (args.includes("--fetch-users")) {
            const limit = Number(getArg("--limit"));
            const offset = Number(getArg("--offset"));

            const users = await fetchUsers(limit, offset);
            process.stdout.write(JSON.stringify(users, null, 2));
        }

        if (args.includes("--fetch-transactions")) {
            const userId = getArg("--userId");
            const limit = Number(getArg("--limit"));
            const offset = Number(getArg("--offset"));

            const txns = await fetchTransactions(userId, limit, offset);
            process.stdout.write(JSON.stringify(txns, null, 2));
        }

        if (args.includes("--summary")) {
            const userId = getArg("--userId");

            const txns = await fetchTransactions(userId);
            const summary = calculateSummary(txns.items || txns);

            process.stdout.write(JSON.stringify(summary, null, 2));
        }

        if (args.includes("--test-loaders")) {
            const rawUsers = getArg("--user_ids");
            const rawTxns = getArg("--txn_ids");

            if (!rawUsers || !rawTxns) {
                throw new Error("user-ids and txn-ids are required");
            }

            let userIds, txnIds;

            try {
                userIds = JSON.parse(rawUsers);
                txnIds = JSON.parse(rawTxns);
            } catch {
                throw new Error("Invalid JSON for user-ids or txn-ids");
            }

            if (!Array.isArray(userIds) || !Array.isArray(txnIds)) {
                throw new Error("IDs must be arrays");
            }

            const userLoader = createUserLoader();
            const transactionLoader = createTransactionLoader();

            const users = await userLoader.loadMany(userIds);
            const transactions = await transactionLoader.loadMany(txnIds);

            process.stdout.write(
                JSON.stringify(
                    { users, transactions },
                    null,
                    2
                )
            );
        }
    } catch (err) {
        console.error(err.message || err);
        process.exit(1);
    }
})();
