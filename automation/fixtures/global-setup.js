// Runs once before all tests: resets the simulator database so results do not depend on earlier runs.
const { request } = require('@playwright/test');

module.exports = async (config) => {
  const { baseURL } = config.projects[0].use;
  const ctx = await request.newContext({ baseURL });
  const res = await ctx.post('/__reset');
  if (!res.ok()) throw new Error(`Could not reset PaySim (${res.status()}). Is SIM_TEST_MODE=1 set?`);
  await ctx.dispose();
};
