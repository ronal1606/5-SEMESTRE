const { Marca } = require('../models');

async function getAll(req, res) {
  try {
    const marcas = await Marca.find();
    res.json(marcas);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

async function create(req, res) {
  try {
    const marca = new Marca(req.body);
    const nuevaMarca = await marca.save();
    res.status(201).json(nuevaMarca);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

module.exports = { getAll, create };


