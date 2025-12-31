import express from 'express';

import { not_found } from './errorhandler.js';

const app = express();
// Mock user

const users = [
  { id: '1', name: 'John Ham', email: 'jonham@gmail.com' },
  { id: '2', name: 'Kelvin Hart', email: 'kelvinhart@gmail.com' },
  { id: '3', name: 'Colin Ferrel', email: 'cf@gmail.com' },
  { id: '4', name: 'Felix Dummel', email: 'felixgray@gmail.com' },
  { id: '5', name: 'Nick cage', email: 'cagekn@gmail.com' }
];

// Mock transactions
const transactions = [
  { id: '1', userId: '1', amount: 6000, type: 'income', description: 'Salary from work', date: '2025-01-15' },
  { id: '2', userId: '5', amount: 340, type: 'expense', description: 'Groceries', date: '2025-01-16' },
  { id: '3', userId: '1', amount: 400, type: 'expense', description: 'Utilities', date: '2024-01-17' },
  { id: '4', userId: '2', amount: 2000, type: 'income', description: 'Freelance', date: '2024-01-10' },
  { id: '5', userId: '4', amount: 100, type: 'expense', description: 'Dinner', date: '2023-12-15' },
  { id: '6', userId: '3', amount: 1500, type: 'income', description: 'Salary', date: '2024-10-15' },
  { id: '7', userId: '5', amount: 200, type: 'expense', description: 'Groceries', date: '2025-01-16' },
  { id: '8', userId: '1', amount: 400, type: 'expense', description: 'Utilities', date: '2022-01-17' },
  { id: '9', userId: '2', amount: 500, type: 'income', description: 'Freelance', date: '2024-01-10' },
  { id: '10', userId: '4', amount: 10, type: 'expense', description: 'Dinner', date: '2023-12-15' },
  { id: '11', userId: '3', amount: 300, type: 'income', description: 'Salary', date: '2024-02-15' },
  { id: '12', userId: '2', amount: 2000, type: 'income', description: 'Freelance', date: '2024-04-10' },
  { id: '13', userId: '4', amount: 211, type: 'expense', description: 'Dinner', date: '2023-12-15' },
  { id: '14', userId: '3', amount: 1500, type: 'income', description: 'Salary', date: '2023-10-15' },
  { id: '15', userId: '5', amount: 120, type: 'expense', description: 'Groceries', date: '2025-11-16' },
  { id: '16', userId: '1', amount: 199, type: 'expense', description: 'Utilities', date: '2024-01-17' },
  { id: '17', userId: '2', amount: 500, type: 'income', description: 'Freelance', date: '2024-09-10' }
];

// Middleware
app.use(express.json());

// Users endpoints
app.get('/api/users', (req, res) => {
  const { limit = 10, offset = 0 } = req.query;
  const result = users.slice(Number(offset), Number(offset) + Number(limit));
  res.json(result);
});

app.get('/api/users/:id', (req, res) => {
  const user = users.find(u => u.id === req.params.id);
  res.json(user);
});

// Transactions endpoints
app.get('/api/transactions', (req, res) => {
  const { userId, limit = 10, offset = 0 } = req.query;
  let result = userId 
    ? transactions.filter(t => t.userId === userId)
    : transactions;
  
  result = result.slice(Number(offset), Number(offset) + Number(limit));
  res.json(result);
});

app.get('/api/transactions/:id', (req, res) => {
  const transaction = transactions.find(t => t.id === req.params.id);
  res.json(transaction);
});

app.listen(3001, () => {
  console.log('Mock REST API running on http://localhost:3001');
});