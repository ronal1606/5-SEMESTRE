const express = require('express');
const bodyParser = require('body-parser');
const cors = require('cors');
const mongoose = require('mongoose');
const { Cargo, Empleado, Cliente, Categoria, Marca, Producto, Venta, DetalleVenta } = require('./models');

// node index.js
// ======= Configuración de Express =======
const app = express();
const port = 3000;

app.use(cors());
app.use(bodyParser.json());

// ======= Configuración de MongoDB =======
const MONGODB_URI = 'mongodb+srv://ronals_db:ronal123@ronal.bfeg0rt.mongodb.net/db_ferreteria?retryWrites=true&w=majority';
// ☝️ REEMPLAZA con tu connection string de MongoDB Atlas

mongoose.connect(MONGODB_URI, {
  serverSelectionTimeoutMS: 5000,
  socketTimeoutMS: 45000,
})
  .then(() => console.log('✅ Conexión exitosa a MongoDB Atlas'))
  .catch(err => {
    console.error('❌ Error de conexión a MongoDB:', err.message);
    console.error('Verifica tu usuario y contraseña en MongoDB Atlas');
  });

// ================== RUTAS ==================

const empleadosRouter = require('./routes/empleados');
const clientesRouter = require('./routes/clientes');
const productosRouter = require('./routes/productos');
const cargosRouter = require('./routes/cargos');
const marcasRouter = require('./routes/marcas');
const categoriasRouter = require('./routes/categorias');
const ventasRouter = require('./routes/ventas');
const detalleVentasRouter = require('./routes/detalleVentas');

app.use('/empleados', empleadosRouter);
app.use('/clientes', clientesRouter);
app.use('/productos', productosRouter);
app.use('/cargos', cargosRouter);
app.use('/marcas', marcasRouter);
app.use('/categorias', categoriasRouter);
app.use('/ventas', ventasRouter);
app.use('/detalle-ventas', detalleVentasRouter);

// =================================================
app.listen(port, () => {
  console.log(`🚀 API corriendo en http://localhost:${port}`);
});