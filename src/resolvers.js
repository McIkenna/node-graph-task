import {calculateSummary,fetchUsers, fetchTransactions } from './controller.js';
import { not_found, internal_server_error, bad_request } from './errorhandler.js';
export const resolvers = {
  Query: {
    user: async (_, { id }, { dataSources }) => {
      try {
        const user = await dataSources.userLoader.load(id);
        if (user) {
          return user;
        }
        else{
          throw not_found('User not found');
        }
      } catch (error) {
       throw not_found('User not found');
      }
    },
    
    users: async (_, { limit=10, offset=0}) => {
      try {
        return await fetchUsers(limit, offset);
      } catch (error) {
          throw not_found(`Users not found`);
      }
    },
    
    transaction: async (_, { id }, { dataSources }) => {
      try {
        const transaction= await dataSources.transactionLoader.load(id);
        if (!transaction || transaction instanceof Error || transaction === null) {
          throw not_found(`Transaction with id ${id} not found`);
        }
        return transaction;
      } catch (error) {
        throw not_found(`Transaction not found`);
      }
    },
    
    transactions: async (_, { userId, limit=10, offset=0 }) => {
      try {
        if (!userId || !userId.trim()) {
          throw bad_request('userId cannot be empty');
        }
     
        const allTransactions = await fetchTransactions(userId, limit + 1, offset);
        const hasMore = allTransactions.length > limit;
        const items = hasMore ? allTransactions.slice(0, limit) : allTransactions;
        
        return {
          items,
          total: items.length,
          hasMore
        };
      } catch (error) {
        throw internal_server_error('Failed to fetch transactions');
      }
    },
    
    summary: async (_, { userId }) => {
      try {
        if (!userId || !userId.trim()) {
          throw bad_request('userId is required');
        }
        const transactions = await fetchTransactions(userId);
        const summary = calculateSummary(transactions);
        
        return {
          userId,
          totalIncome: summary.totalIncome,
          totalExpense: summary.totalExpense,
          balance: summary.totalIncome - summary.totalExpense,
          transactionCount: summary.transactionCount
        };
      } catch (error) {
        throw internal_server_error(`Failed to calculate summary for user ${userId}`);
      }
    }
  },
  
  User: {
    transactions: async (parent, { limit=10, offset=0}) => {
      try {
        if (!parent.id || !parent.id.trim()) {
          throw bad_request('parent.id cannot be empty');
        }
        
        const allTransactions = await fetchTransactions(parent.id, limit+1, offset);
        const hasMore = allTransactions && allTransactions.length > limit ? true : false;
        const items = hasMore ? allTransactions.slice(0, limit) : allTransactions;
        const counts = items.length;
        
        return {
          items,
          total: counts,
          hasMore
        };
      } catch (error) {
         throw internal_server_error(`Error fetching from users transactions for user ${error}`);
      }
    },
    
    summary: async (parent) => {
      try {
        if (!parent.id || !parent.id.trim()) {
          throw bad_request('parent.id cannot be empty');
        }
        const transactions = await fetchTransactions(parent.id);
        const summary = calculateSummary(transactions);
        
        return {
          userId: parent.id,
          totalIncome: summary.totalIncome,
          totalExpense: summary.totalExpense,
          balance: summary.totalIncome - summary.totalExpense,
          transactionCount: summary.transactionCount
        };
      } catch (error) {
        throw internal_server_error(`Error calculating from user summary for user ${parent.id}:`);
        // return {
        //   userId: parent.id,
        //   totalIncome: 0,
        //   totalExpense: 0,
        //   balance: 0,
        //   transactionCount: 0
        // };
      }
    }
  },
  
  Transaction: {
    user: async (parent, _, { dataSources }) => {
      try {
        return await dataSources.userLoader.load(parent.userId);
      } catch (error) {
        throw not_found(`Error fetching user for transaction ${parent.id}:`)
      }
    }
  }
}

