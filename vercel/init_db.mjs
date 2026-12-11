import { openDatabase, setupDatabase } from './database.mjs';

const database = openDatabase(process.env);
try {
  await setupDatabase(database);
  console.log('Learner account database is ready.');
} finally {
  database.close();
}
