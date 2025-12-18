const { DetalleVenta } = require('../models');

async function getAll(req, res) {
  try {
    const detalles = await DetalleVenta.find()
      .populate('idproducto', 'nombre costo');
    res.json(detalles);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

async function create(req, res) {
  try {
    const detalle = new DetalleVenta(req.body);
    const nuevoDetalle = await detalle.save();
    res.status(201).json(nuevoDetalle);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

module.exports = { getAll, create };


