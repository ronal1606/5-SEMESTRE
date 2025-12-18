const { Venta } = require('../models');

async function getAll(req, res) {
  try {
    const ventas = await Venta.find()
      .populate('idempleado', 'nombre')
      .populate('idcliente', 'nombre');
    res.json(ventas);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

async function create(req, res) {
  try {
    const venta = new Venta(req.body);
    const nuevaVenta = await venta.save();
    res.status(201).json(nuevaVenta);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

module.exports = { getAll, create };


