import express from 'express';

const app = express();
import { resolvers } from "./resolvers.js";


app.use(express.json());
 
// Users endpoints
app.get('/api/users', async(req, res) => {
    const { limit, offset } = req.query;
    const result = await resolvers.Query.users(
        null,
        { limit, offset }
      );
    res.json(result);
});
// Transactions endpoints
app.get('/api/transactions', async (req, res) => {
  const { limit, offset } = req.query;
  const result = await resolvers.Query.transactions(
        null,
        {limit, offset }
      );
  res.json(result);
});


app.get("/health", (req, res) => {
  res.status(200).json({ status: "ok" });
});

app.listen(3001, () => {
  console.log('Mock REST API running on http://localhost:3001');
});