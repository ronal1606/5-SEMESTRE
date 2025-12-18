const { Pool } = require('pg');
const mongoose = require('mongoose');

// PostgreSQL
const pgPool = new Pool({
  user: 'postgres',
  host: 'localhost',
  database: 'bd_ferreteria',
  password: 'ronal123',
  port: 5432,
});

// MongoDB
const MONGODB_URI = 'mongodb+srv://ronals_db:ronal123@ronal.bfeg0rt.mongodb.net/db_ferreteria?retryWrites=true&w=majority';

async function testConexiones() {
  try {
    // Probar MongoDB
    await mongoose.connect(MONGODB_URI);
    console.log('✅ MongoDB conectado');

    // Probar PostgreSQL
    const pgClient = await pgPool.connect();
    console.log('✅ PostgreSQL conectado');

    // Probar que models.js se puede importar
    const models = require('./models');
    console.log('✅ Models.js importado correctamente');
    console.log('Modelos disponibles:', Object.keys(models));

    pgClient.release();
    await mongoose.connection.close();
    await pgPool.end();
    
    console.log('✅ Todo funciona correctamente!');
  } catch (error) {
    console.error('❌ Error:', error.message);
    console.error('Stack completo:', error);
  }
}

testConexiones();