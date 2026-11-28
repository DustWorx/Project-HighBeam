import fs from 'node:fs';
import { powerStudy } from './a1-power.mjs';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url), 'utf8'));
const { parts } = read('../hardware/retry-a1.json');
const { vref_v: vref, vin_v: inputVolts } = read('./inputs.json');
const round = value => Number(value.toFixed(4));
const bounds = (cases, key) => ({
  min: round(Math.min(...cases.map(point => point[key]))),
  max: round(Math.max(...cases.map(point => point[key])))
});
const grid = dimensions => Object.entries(dimensions).reduce(
  (cases, [key, values]) => cases.flatMap(point => values.map(value => ({ ...point, [key]: value }))), [{}]
);
const corners = name => {
  const { ohm, tolerance } = parts[name];
  return [ohm * (1 - tolerance), ohm * (1 + tolerance)];
};

function thresholds({ rTop, rBottom, rRef, rFeedback, rGround, rPullup, refV, lowV, offsetV,
  biasPlusA, biasMinusA, highLeakA }) {
  const gReference = 1 / rRef;
  const gFeedback = 1 / rFeedback;
  const gGround = 1 / rGround;
  const gPullup = 1 / rPullup;
  const busFromPullup = (gPullup * refV - highLeakA) / (gPullup + gFeedback);
  const busGain = gFeedback / (gPullup + gFeedback);
  const totalG = gReference + gFeedback + gGround;
  const refAtHigh = (gReference * refV + gFeedback * busFromPullup - biasPlusA)
    / (totalG - gFeedback * busGain);
  const refAtLow = (gReference * refV + gFeedback * lowV - biasPlusA) / totalG;
  const toOutputVoltage = ref => (ref + offsetV + biasMinusA / (1 / rTop + 1 / rBottom))
    * (1 + rTop / rBottom);
  return {
    releaseV: toOutputVoltage(refAtLow), secondaryTripV: toOutputVoltage(refAtHigh),
    healthyBusV: busFromPullup + busGain * refAtHigh,
    lowBusSinkMa: ((refV - lowV) / rPullup + (refAtLow - lowV) / rFeedback) * 1e3
  };
}

const modelCorners = grid({
  rTop: corners('R60'), rBottom: corners('R61'), rRef: corners('R62'), rFeedback: corners('R63'),
  rGround: corners('R64'), rPullup: corners('R65'), refV: [vref.min, vref.max],
  lowV: [0, 0.9], offsetV: [-0.0063, 0.0063], biasPlusA: [-20e-9, 20e-9],
  biasMinusA: [-20e-9, 20e-9], highLeakA: [0, 10e-6]
}).map(thresholds);
const nominal = thresholds({
  rTop: parts.R60.ohm, rBottom: parts.R61.ohm, rRef: parts.R62.ohm, rFeedback: parts.R63.ohm,
  rGround: parts.R64.ohm, rPullup: parts.R65.ohm, refV: vref.typ,
  lowV: 0.2, offsetV: 0, biasPlusA: 0, biasMinusA: 0, highLeakA: 0
});
const release = bounds(modelCorners, 'releaseV');
const secondary = bounds(modelCorners, 'secondaryTripV');
const bus = bounds(modelCorners, 'healthyBusV');
const native = powerStudy.ovp_candidate;
const stressOutputV = powerStudy.design_envelope.driver_output_max_v;
const dischargeCases = grid({
  capacitanceUf: [30, 65], bleedOhms: corners('R66'),
  rTop: corners('R60'), rBottom: corners('R61'),
  fault: Object.values(native.thresholds), releaseV: [release.min, release.max]
}).map(({ capacitanceUf, bleedOhms, rTop, rBottom, fault, releaseV }) => {
  const ovpDividerOhms = native.topOhms + native.bottomOhms;
  const rEquivalent = 1 / (1 / ovpDividerOhms + 1 / (rTop + rBottom) + 1 / bleedOhms);
  const assumedHysA = (fault.trip_v - fault.release_v) / native.topOhms;
  const equilibriumV = rEquivalent * assumedHysA * native.bottomOhms / ovpDividerOhms;
  const toInternalRelease = Math.log((fault.trip_v - equilibriumV) / (fault.release_v - equilibriumV));
  const toExternalRelease = Math.log(fault.release_v / releaseV);
  return { waitMs: rEquivalent * capacitanceUf * 1e-3 * (toInternalRelease + toExternalRelease) };
});

const study = {
  status: 'DC and passive-discharge feasibility study, not transient or prototype validation',
  comparatorCases: modelCorners.length,
  nominal: Object.fromEntries(Object.entries(nominal).map(([k, v]) => [k, round(v)])),
  thresholds: {
    releaseV: release, secondaryTripV: secondary, healthyBusV: bus,
    maximumLowBusSinkMa: bounds(modelCorners, 'lowBusSinkMa').max,
    releaseHeadroomAboveStudyInputV: round(release.min - Math.max(...inputVolts)),
    secondaryTripHeadroomAboveA0BoostV: round(secondary.min - stressOutputV)
  },
  dischargeToReleaseMs: bounds(dischargeCases, 'waitMs'),
  bleedPowerAtNativeUpperTripW: round(native.thresholds.max.trip_v ** 2 / Math.min(...corners('R66'))),
  softStart: {
    nominalMsByTiEquation: round(parts.C63.f / 12.5e-6 * 1e3),
    assertedSsMillivoltsAt12_8uAAndEstimatedHot25OhmSwitch: round(12.8e-6 * (Math.max(...corners('R67')) + 25) * 1e3),
    offLeakBudgetMicroA: { switchAtSpecifiedDatasheetTest: 5, capacitorAndBoardStudyAllocation: 0.5 },
    remainingChargeCurrentAtStudyCornerMicroA: 7 - 5 - 0.5
  },
  limitations: [
    'The 0 to 0.9 V low-state and 10 uA combined high-node leakage are study bounds. The two open-drain output levels and timing need confirmation at actual supply, temperature and overdrive.',
    'External holdoff is set by a native FLT assertion with charged output, or the secondary comparator trip. Any FLT pulse while boost output is above the external release threshold can initiate holdoff.',
    'Discharge assumes switching has stopped, the series LED MOSFET is off and the protected input stays below the external release voltage. Overshoot, fault timing, residual load and hot reconnection are outside the model.',
    'SS leakage and the charged-output restart sequence need verification before PCB release. The lowest LED forward voltage at reconnection is not proven by the preliminary A0 envelope.'
  ]
};
console.log(JSON.stringify(study, null, 2));
