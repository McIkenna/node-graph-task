import { describe, it, expect, beforeEach, jest } from '@jest/globals';
import { ApolloServer } from '@apollo/server';
import { calculateSummary as realCalculateSummary } from '../src/controller.js';
// Mock the entire controller module
jest.unstable_mockModule('../src/controller.js', () => ({
  createUserLoader: jest.fn(),
  createTransactionLoader: jest.fn(),
  fetchUsers: jest.fn(),
  fetchTransactions: jest.fn(),
  calculateSummary: jest.fn()
}));

// Importing controller  to get the mocks
const controller = await import('../src/controller.js');
const { typeDefs } = await import('../src/typeDefs.js');
const { resolvers } = await import('../src/resolvers.js');

const createTestServer = () =>
  new ApolloServer({
    typeDefs,
    resolvers
  });

const createContext = () => {
  const mockUserLoader = {
    load: jest.fn(),
    loadMany: jest.fn()
  };

  const mockTransactionLoader = {
    load: jest.fn(),
    loadMany: jest.fn()
  };

  controller.createUserLoader.mockReturnValue(mockUserLoader);
  controller.createTransactionLoader.mockReturnValue(mockTransactionLoader);

  return {
    dataSources: {
      userLoader: mockUserLoader,
      transactionLoader: mockTransactionLoader,
    },
  };
};

let server;

beforeEach(async () => {
  jest.clearAllMocks();
  server = createTestServer();
});



describe('Apollo GraphQL User Queries', () => {
  test('should fetch a single User by ID', async () => {

    const mockUser = { id: '2', name: 'Kelvin Hart', email: 'kelvinhart@gmail.com' }

    const context = createContext();
    // Mock fetchUsers to return the user data
    context.dataSources.userLoader.load.mockResolvedValueOnce(mockUser);



    const res = await server.executeOperation(
      {
        query: `
        query GetUser{
          user(id: 2) {
            id
            name
            email
          }
        }
      `
      },
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.errors).toBeUndefined();
    expect(res.body.singleResult.data.user).toEqual(mockUser);
  });

  test('should return null for non-existent user', async () => {
    const context = createContext();
    context.dataSources.userLoader.load.mockResolvedValueOnce(new Error('User not found'));

    const res = await server.executeOperation(
      {
        query: `
        query GetUser {
          user(id: 70) {
            id
            name
          }
        }
      ` },
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.data.user).toBeNull();
  });

  test('should fetch all users with pagination', async () => {

    const mockUsers = [
      { id: '1', name: 'John Ham', email: 'jonham@gmail.com' },
      { id: '2', name: 'Kelvin Hart', email: 'kelvinhart@gmail.com' },
      { id: '3', name: 'Colin Ferrel', email: 'cf@gmail.com' }
    ];

    // Mock fetchUsers to return the user data
    controller.fetchUsers.mockResolvedValueOnce(mockUsers);

    const context = createContext();

    const res = await server.executeOperation(
      {
        query: `
          query GetAllUsers {
            users(limit: 3, offset: 0) {
              id
              name
              email
            },
            
          }
        `
      },
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.errors).toBeUndefined();
    expect(res.body.singleResult.data.users).toHaveLength(3);
    expect(controller.fetchUsers).toHaveBeenCalledWith(3, 0);
  });

  test('should fetch all users when limit and offset are not provided', async () => {
    const mockUsers = [
      { id: '1', name: 'John Ham', email: 'jonham@gmail.com' },
      { id: '2', name: 'Kelvin Hart', email: 'kelvinhart@gmail.com' },
      { id: '3', name: 'Colin Ferrel', email: 'cf@gmail.com' },
      { id: '4', name: 'Felix Dummel', email: 'felixgray@gmail.com' },
      { id: '5', name: 'Nick Cage', email: 'cagekn@gmail.com' }
    ];

    controller.fetchUsers.mockResolvedValueOnce(mockUsers);
    const context = createContext();

    const res = await server.executeOperation(
      {
        query: `
            query {
            users {
                id
              name
              email
                    }
                    }
                `
      },
      { contextValue: context }
    );
    expect(res.body.singleResult.errors).toBeUndefined();
    expect(res.body.singleResult.data.users).toHaveLength(5);
    expect(controller.fetchUsers).toHaveBeenCalledWith(10, 0);
  });
});

describe('Transaction Queries', () => {

  test('should fetch a single transaction by ID', async () => {
    const mockTransaction = { id: '10', userId: '4', amount: 10, type: 'expense', description: 'Dinner', date: '2023-12-15' }

    const context = createContext();
    context.dataSources.transactionLoader.load.mockResolvedValueOnce(mockTransaction);

    const res = await server.executeOperation(
      {
        query: `
        query GetTransaction{
          transaction(id: 10) {
            id
            userId
            amount
            date
            type
            description
          }
        }
      `},
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.errors).toBeUndefined();
    expect(res.body.singleResult.data.transaction).toEqual(mockTransaction);
  });

  test('should fetch transactions without pagination', async () => {
    const mockTransactions = [
      { id: '1', userId: '2', amount: 100, type: 'income', description: 'Salary', date: '2024-01-15' },
      { id: '2', userId: '2', amount: 50, type: 'expense', description: 'Groceries', date: '2024-01-16' }
    ];

    //   axios.get.mockResolvedValueOnce({ data: mockTransactions });
    controller.fetchTransactions.mockResolvedValueOnce(mockTransactions);
    const context = createContext();


    const res = await server.executeOperation(
      {
        query: `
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
      `},
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.errors).toBeUndefined();
    expect(res.body.singleResult.data.transactions.items).toHaveLength(2);
    expect(res.body.singleResult.data.transactions.hasMore).toBe(false);
  });

  test('should fetch transactions with pagination', async () => {
    const mockTransactions = [
      { id: '1', userId: '1', amount: 100, type: 'income', description: 'Salary', date: '2024-01-15' },
      { id: '2', userId: '1', amount: 50, type: 'expense', description: 'Groceries', date: '2024-01-16' }
    ];

    //   axios.get.mockResolvedValueOnce({ data: mockTransactions });
    controller.fetchTransactions.mockResolvedValueOnce(mockTransactions);
    const context = createContext();


    const res = await server.executeOperation(
      {
        query: `
        query GetTransactions {
          transactions(userId: "1", limit: 2, offset: 0) {
            items {
              id
              amount
              type
            }
            total
            hasMore
          }
        }
      `},
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.errors).toBeUndefined();
    expect(res.body.singleResult.data.transactions.items).toHaveLength(2);
    expect(res.body.singleResult.data.transactions.hasMore).toBe(false);
  });
});

describe('Summary Queries', () => {
  test('should calculate summary correctly', async () => {
    const mockTransactions = [
      { id: '1', userId: '1', amount: 1000, type: 'income', description: 'Salary', date: '2024-01-15' }
    ];
    const context = createContext();
    controller.fetchTransactions.mockResolvedValueOnce(mockTransactions)
    controller.calculateSummary.mockReturnValueOnce({
      totalIncome: 1000,
      totalExpense: 300,
      transactionCount: 3
    });
    const res = await server.executeOperation(
      {
        query: `
        query GetSummary{
          summary(userId: "1") {
            userId
            totalIncome
            totalExpense
            balance
            transactionCount
          }
        }
      `},
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.errors).toBeUndefined();

    const summary = res.body.singleResult.data.summary;
    expect(summary.totalIncome).toBe(1000);
    expect(summary.totalExpense).toBe(300);
    expect(summary.balance).toBe(700);
    expect(summary.transactionCount).toBe(3);
  });

  test('should handle user with no transactions', async () => {
    const context = createContext();
    controller.fetchUsers.mockResolvedValueOnce({ data: [] });
    controller.calculateSummary.mockReturnValueOnce({
      totalIncome: 0,
      totalExpense: 0,
      transactionCount: 0
    });

    const res = await server.executeOperation(
      {
        query: `
        query GetSummary{
          summary(userId: "1") {
            userId
            totalIncome
            totalExpense
            balance
            transactionCount
          }
        }
      `},
      { contextValue: context }
    );

    expect(res.body.kind).toBe('single');
    expect(res.body.singleResult.errors).toBeUndefined();

    const summary = res.body.singleResult.data.summary;
    expect(summary.totalIncome).toBe(0);
    expect(summary.totalExpense).toBe(0);
    expect(summary.balance).toBe(0);
    expect(summary.transactionCount).toBe(0);
  });


  test('should aggregates multiple transactions correctly', async () => {
    const mockTransactions = [
      { id: '1', userId: '2', amount: 400, type: 'income', description: 'Salary', date: '2024-01-15' },
      { id: '2', userId: '2', amount: 50, type: 'expense', description: 'Groceries', date: '2024-01-16' },
      { id: '3', userId: '2', amount: 200, type: 'expense', description: 'utilities', date: '2024-01-16' },
      { id: '4', userId: '2', amount: 50, type: 'income', description: 'phone', date: '2024-01-16' }
    ];

    controller.fetchTransactions.mockResolvedValueOnce(mockTransactions);
    controller.calculateSummary.mockImplementation(realCalculateSummary);

    const res = await server.executeOperation({
      query: `
      query {
        summary(userId: "2") {
          totalIncome
          totalExpense
          balance
          transactionCount
        }
      }
    `
    });

    expect(res.body.singleResult.errors).toBeUndefined();

    expect(res.body.singleResult.data.summary).toEqual({
      totalIncome: 450,
      totalExpense: 250,
      balance: 200,
      transactionCount: 4
    });
  });


});

describe('Query with nested child', () => {
  test('should resolve user with nested transactions', async () => {
    const context = createContext();

    context.dataSources.userLoader.load.mockResolvedValueOnce({
      id: '2',
      name: 'John Ham',
      email: 'jonham@gmail.com'
    });

    // Then fetched transactions for user "2" only
    controller.fetchTransactions.mockResolvedValueOnce([
      { id: '1', amount: 2000, type: 'income', description: 'Freelance', date: '2024-01-10' },
      { id: '2', amount: 500, type: 'expense', description: 'Rent', date: '2024-01-12' },
      { id: '3', amount: 150, type: 'expense', description: 'Internet', date: '2024-01-14' },
      { id: '4', amount: 300, type: 'income', description: 'Bonus', date: '2024-01-18' }
    ]);


    const res = await server.executeOperation(
      {
        query: `
          query GetUserWithTransactions {
            user(id: "2") {
              id
              name
              email
              transactions(limit:3, offset: 0){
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
        `
      },
      { contextValue: context }
    );

    expect(res.body.singleResult.errors).toBeUndefined();

    const user = res.body.singleResult.data.user;

    expect(user).toBeDefined();
    expect(user.id).toBe('2');
    expect(user.name).toBe('John Ham');
    expect(user.email).toBe('jonham@gmail.com');

    expect(user.transactions).toBeDefined();
    expect(user.transactions.items).toHaveLength(3); // Paginated also
    expect(user.transactions.total).toBe(3); // because of pagination
    expect(user.transactions.hasMore).toBe(true);
    expect(Array.isArray(user.transactions.items)).toBe(true);
  });
});


describe('Error Handling Testing', () => {
  test('should handle invalid user ID efficiently', async () => {

    const context = createContext();
    context.dataSources.userLoader.load.mockResolvedValueOnce(new Error('User not found'));

    const res = await server.executeOperation({
      query: `
        query GetInvalidUser{
          user(id: 890) {
            id
            name
          }
        }
      `

    }, {
      contextValue: context
    })


    // Should return null for non-existent user, not throw error
    //   console.log('data.user-->', res.body.singleResult.data) 

    // console.log('res -->', JSON.stringify(res.body, null, 2));
    expect(res.body.singleResult.data.user).toBeNull();
    expect(res.body.singleResult.errors[0].message).toEqual('User not found');
  });

  test('should handle invalid transaction ID efficiently', async () => {

    const context = createContext();

    const res = await server.executeOperation(
      {

        query: `query GetInvalidTransaction {
          transaction(id: 9898) {
            id
            amount
          }
       
    }`
      }, {
      contextValue: context


    })
    expect(res.body.singleResult.data.transaction).toBeNull();
    expect(res.body.singleResult.errors[0].message).toEqual('Transaction not found');
  });
});