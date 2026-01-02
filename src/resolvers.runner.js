import { resolvers } from "./resolvers.js";
import {
  createUserLoader,
  createTransactionLoader
} from "./controller.js";

const dataSources = {
  userLoader: createUserLoader(),
  transactionLoader: createTransactionLoader()
};

const context = { dataSources };

const args = process.argv.slice(2);

const getArg = (name, def = null) => {
  const idx = args.indexOf(name);
  return idx !== -1 ? args[idx + 1] : def;
};

(async () => {
  try {

    if (args.includes("--user")) {
      const id = getArg("--id");
      const result = await resolvers.Query.user(
        null,
        { id },
        context
      );
      process.stdout.write(JSON.stringify(result, null, 2));
    }

    if (args.includes("--users")) {
      const limit = Number(getArg("--limit", 10));
      const offset = Number(getArg("--offset", 0));
      const result = await resolvers.Query.users(
        null,
        { limit, offset }
      );
      process.stdout.write(JSON.stringify(result, null, 2));
    }

    if (args.includes("--transaction")) {
      const id = getArg("--id");
      const result = await resolvers.Query.transaction(
        null,
        { id },
        context
      );
      process.stdout.write(JSON.stringify(result, null, 2));
    }

    if (args.includes("--transactions")) {
      const limit = Number(getArg("--limit"));
      const offset = Number(getArg("--offset"));

      const result = await resolvers.Query.transactions(
        null,
        {limit, offset }
      );
      process.stdout.write(JSON.stringify(result, null, 2));
    }

    if (args.includes("--summary")) {
      const userId = getArg("--userId");
      const result = await resolvers.Query.summary(
        null,
        { userId }
      );
      process.stdout.write(JSON.stringify(result, null, 2));
    }

    /* ------------------ Nested resolvers ------------------ */

    if (args.includes("--user-transactions")) {
      const userId = getArg("--userId");
      const limit = Number(getArg("--limit"));
      const offset = Number(getArg("--offset"));

      const user = await dataSources.userLoader.load(userId);
      const parent = { id: userId };
      const result = await resolvers.User.transactions(
        parent,
        { limit, offset }
      );
      const user_transactions = {
        ...user,
        ...result
      }
      process.stdout.write(JSON.stringify(user_transactions, null, 2));
    }

    if (args.includes("--user-summary")) {
      const userId = getArg("--userId");
      const parent = { id: userId };
      const user = await dataSources.userLoader.load(userId);

      const result = await resolvers.User.summary(parent);
      const user_summary = {
        ...user,
        summary:result
      }
      process.stdout.write(JSON.stringify(user_summary, null, 2));
    }

    if (args.includes("--user-transactions-summary")) {
      const userId = getArg("--userId");
      const limit = Number(getArg("--limit"));
      const offset = Number(getArg("--offset"));

      const user = await dataSources.userLoader.load(userId);
      const parent = { id: userId };
      const result = await resolvers.User.transactions(
        parent,
        { limit, offset }
      );

      const summary = await resolvers.User.summary(parent);
      const user_transactions = {
        ...user,
        ...result,
        summary: summary
      }
      process.stdout.write(JSON.stringify(user_transactions, null, 2));
    }
    

  } catch (err) {
    console.error(err.message || err);
    process.exit(1);
  }
})();
