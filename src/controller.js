import DataLoader from 'dataloader';
import { internal_server_error, not_found } from './errorhandler.js';
import {users, transactions} from './mock_app.js'


// DataLoader factory functions
export const createUserLoader = () => {
  return new DataLoader(async (userIds) => {
    try {
      return userIds.map(id => {
        const user = users.find(u => u.id === id);
        if (!user) throw not_found(`User ${id} not found`);
        return user;
      });

    } catch {
      throw not_found(`User not found`);
    }
  });
};

export const createTransactionLoader = () => {
  return new DataLoader(async (transactionIds) => {
    try {
      return transactionIds.map((id) => {
        const transaction = transactions.find(t => t.id === id);
        if (!transaction) throw not_found(`Transaction ${id} not found`);
        return transaction;
      });
    } catch (error) {
      throw internal_server_error('Error creating transaction');
    }
  });
};

// Function to fetch users
export const fetchUsers = async (limit, offset) => {
  try {
    let sliced 
    if(limit || offset) sliced = users.slice(offset, offset + limit);
    else{
      sliced = users;
    }
    return sliced;
  } catch (error) {
    throw not_found('Unable to fetch users')

  }
};

export const fetchTransactions = async (userId = null, limit, offset) => {
  try {
    let result;
    if (userId) {
          result = transactions.filter(t => t.userId === userId);
          if(limit || offset) result = result.slice(offset, offset + limit);
    }
    else{
       result = transactions;
       if(limit || offset) result = result.slice(offset, offset + limit);
        
    }
    
    return result;
  } catch (error) {
    throw not_found('No transactions found')
  }
};

export const calculateSummary = (transactions) => {

  return transactions.reduce((acc, txn) => {
    if (txn.type === 'income') {
      acc.totalIncome += txn.amount;
    } else if (txn.type === 'expense') {
      acc.totalExpense += txn.amount;
    }
    acc.transactionCount++;
    return acc;
  }, { totalIncome: 0, totalExpense: 0, transactionCount: 0 });
};
