'use strict';

// Small fixture set of documents with clearly distinct topics/vocabulary,
// used to test end-to-end retrieval with the deterministic MockHashEmbedder.
module.exports = [
  {
    id: 'volcanoes',
    text: '# Volcanoes\nVolcanoes erupt molten lava and ash from magma deep underground. Eruptions can be explosive or effusive depending on the viscosity of the magma.',
  },
  {
    id: 'pasta',
    text: '# Pasta Recipes\nTo cook pasta, boil salted water, add the noodles, and simmer until al dente. Toss with olive oil, garlic, and parmesan cheese for a simple sauce.',
  },
  {
    id: 'tax-law',
    text: '# Tax Law\nIncome tax filings require reporting wages, deductions, and credits to the tax authority. Late filings may incur penalties and interest charges.',
  },
  {
    id: 'space',
    text: '# Space Exploration\nRockets use thrust from burning fuel to escape Earth orbit and travel to the moon or other planets. Astronauts train for years before spaceflight missions.',
  },
  {
    id: 'gardening',
    text: '# Gardening\nPlanting vegetables in spring requires healthy soil, adequate sunlight, and regular watering. Compost improves soil nutrients for growing tomatoes and peppers.',
  },
];
