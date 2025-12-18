const { Cargo } = require('../models');

async function getAll(req, res) {
  try {
    const cargos = await Cargo.find();
    res.json(cargos);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

async function create(req, res) {
  try {
    const cargo = new Cargo(req.body);
    const nuevoCargo = await cargo.save();
    res.status(201).json(nuevoCargo);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

module.exports = { getAll, create };


