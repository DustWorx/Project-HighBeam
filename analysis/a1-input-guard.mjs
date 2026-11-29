import fs from 'node:fs';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url), 'utf8'));
const { input, boost, conditions: c } = read('../hardware/power-a1.json');
const ctrl = read('../hardware/control-a1.json');
const first = input.parts.R70;
const second = input.parts.R71;
const parts = Object.fromEntries(ctrl.parts.map(part => [part.ref, part.value]));
const ref = read('./inputs.json').vref_v;

function bounds(nominal, tolerance) {
  return [nominal * (1 - tolerance), nominal * (1 + tolerance)];
}

function extrema(values) {
  return { min: Math.min(...values), max: Math.max(...values) };
}

function trip(v, top, bottom, bias) {
  return v * (1 + top / bottom) + bias * top;
}

function thresholds(internal) {
  const corners = [internal[0], internal[2]].flatMap(v =>
    bounds(first.ohm, first.tolerance).flatMap(top =>
      bounds(second.ohm, second.tolerance).flatMap(bottom =>
        [-c.input_ov_bias_a_max, c.input_ov_bias_a_max].map(bias => trip(v, top, bottom, bias)))));
  return { ...extrema(corners), nominal: trip(internal[1], first.ohm, second.ohm, 0) };
}

const rise = thresholds(c.input_ov_rise_v);
const fall = thresholds(c.input_ov_fall_v);
const [minimumCap, maximumCap] = bounds(input.parts.C73.f, c.inrush_cap_tolerance);
const [lowCap, highCap] = c.inrush_charged_cap_f;
const [lowGateCurrent, nominalGateCurrent, highGateCurrent] = c.inrush_gate_current_a;
const inputCurrentUpper = 4.0;
const uvUpperBudget = ref.max * parts.R35 / (parts.R34 + parts.R35)
  * (1 + parts.R31 / parts.R32 + parts.R31 / parts.R33);
const outputEnergy = 0.5 * 65e-6 * 34.081 ** 2;
const maxAtInput = c.engineered_vin_connector_dc_v[1];
const protectedVinLower = c.engineered_vin_connector_dc_v[0] - inputCurrentUpper * c.path_resistance_hot_budget_ohm;

console.log(JSON.stringify({
  turnOffV: rise,
  resumeV: fall,
  turnOffHeadroomAt16V: rise.min - maxAtInput,
  restartHeadroomAt16VInDcModel: fall.min - maxAtInput,
  currentChargeOnlyA: {
    min: lowGateCurrent * lowCap / maximumCap,
    nominal: nominalGateCurrent * 1e-4 / input.parts.C73.f,
    max: highGateCurrent * highCap / minimumCap
  },
  estimatedProtectedVinAt9V4A: protectedVinLower,
  approximateLocalUvThresholdUpperV: uvUpperBudget,
  inputFetsConductionBudgetW: inputCurrentUpper ** 2 * c.path_resistance_hot_budget_ohm,
  downstreamCapEnergyAt16VMillijoules: 1e3 * 0.5 * highCap * maxAtInput ** 2,
  boostCapEnergyAtOvpMillijoules: 1e3 * outputEnergy,
  shortPathResistorOhm: boost.parts.R51.ohm,
  tvsTestPoint: { voltageV: c.tvs_clamp_test_v, currentA: c.tvs_clamp_test_a }
}, null, 2));
