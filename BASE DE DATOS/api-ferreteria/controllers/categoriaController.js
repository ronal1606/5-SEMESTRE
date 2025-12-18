const { Categoria } = require('../models');

async function getAll(req, res) {
  try {
    const categorias = await Categoria.find();
    res.json(categorias);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

async function create(req, res) {
  try {
    const categoria = new Categoria(req.body);
    const nuevaCategoria = await categoria.save();
    res.status(201).json(nuevaCategoria);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
}

module.exports = { getAll, create };


