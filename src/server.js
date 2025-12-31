import { ApolloServer }  from '@apollo/server';
import { startStandaloneServer } from '@apollo/server/standalone';
import {typeDefs} from './typeDefs.js'
import {resolvers} from './resolvers.js'
import {createUserLoader,createTransactionLoader } from './controller.js';
import { internal_server_error } from './errorhandler.js';

const server = new ApolloServer({
  typeDefs,
  resolvers
});

// console.log('server -->', server)
// Start server
startStandaloneServer(server, {
  context: async () => ({
    dataSources: {
      userLoader: createUserLoader(),
      transactionLoader: createTransactionLoader(),
    },
  }),
  listen: { port: process.env.PORT || '4001' },
}).then(({ url }) => {
  console.log(`Server ready at ${url}`);
}).catch(err => {
  // console.log('Server error: ', err)
  throw internal_server_error(`Unable to start the server`)
})