import gql from 'graphql-tag';
export const typeDefs = gql`
  type User {
    id: ID!
    name: String!
    email: String!
    transactions(limit: Int, offset: Int): TransactionConnection!
    summary: Summary!
  }

  type Transaction {
    id: ID!
    userId: ID!
    amount: Float!
    type: String!
    description: String
    date: String!
    user: User
  }

  type TransactionConnection {
    items: [Transaction!]!
    total: Int!
    hasMore: Boolean!
  }

  type Summary {
    userId: ID!
    totalIncome: Float!
    totalExpense: Float!
    balance: Float!
    transactionCount: Int!
  }

  type Query {
    user(id: ID!): User
    users(limit: Int, offset: Int): [User!]!
    transaction(id: ID!): Transaction
    transactions(userId: ID, limit: Int, offset: Int): TransactionConnection!
    summary(userId: ID!): Summary
  }
`;
