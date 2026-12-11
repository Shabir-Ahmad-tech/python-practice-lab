import { openDatabase, setupDatabase } from '../backend/database.mjs';

const database = openDatabase(process.env);
try {
  await setupDatabase(database);
  console.log('Learner account database is ready.');
} finally {
  database.close();
}
