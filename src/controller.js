import DataLoader from 'dataloader';
import axios from 'axios';
import { internal_server_error, not_found } from './errorhandler.js';
import dotenv from "dotenv";
dotenv.config();


const apiClient = axios.create({
  baseURL: process.env.API_URL || "http://localhost:3001"
});

// DataLoader factory functions
export const createUserLoader = () => {
  return new DataLoader(async (userIds) => {
    try {
      const responses = await Promise.all(
        userIds.map(id => 
          apiClient.get(`/api/users/${id}`)
            .catch(err => ({ error: err, id }))
        )
      );
      
      return responses.map((res, idx) => {
        if (res.error) {
          throw internal_server_error(`Error loading user ${userIds[idx]}:`);
        }
        return res.data;
      });
    } catch (error) {
      throw internal_server_error(`'Error creating user`);
    }
  });
};

export const createTransactionLoader = () => {
  return new DataLoader(async (transactionIds) => {
    try {
      const responses = await Promise.all(
        transactionIds.map(id =>
          apiClient.get(`/api/transactions/${id}`)
            .catch(err => ({ error: err, id }))
        )
      );
      
      return responses.map((res, idx) => {
        if (res.error) {
          throw internal_server_error(`Error loading transaction ${transactionIds[idx]}:`);
        }
        return res.data;
      });
    } catch (error) {
      throw internal_server_error('Error creating transaction');
    }
  });
};

// Function to fetch users
export const fetchUsers = async (limit=10, offset=0) => {
  try {
    const params = { limit, offset };
    const response = await apiClient.get('/api/users/', {
      params
    });
    return response.data;
  } catch (error) {
    throw not_found('Unable to fetch users')
    
  }
};

export const fetchTransactions = async (userId = null, limit=10, offset=0) => {
  try {
    const params = { limit, offset };
    if (userId) params.userId = userId;
    
    const response = await apiClient.get('/api/transactions/', { params });
    return response.data;
  } catch (error) {
    throw not_found('Unable to fetch transactions')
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
