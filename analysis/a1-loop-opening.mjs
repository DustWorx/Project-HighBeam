import fs from 'node:fs';
import { powerStudy } from './a1-power.mjs';

const a0 = JSON.parse(fs.readFileSync(new URL('./inputs.json', import.meta.url), 'utf8'));
const a0Results = JSON.parse(fs.readFileSync(new URL('./results.json', import.meta.url), 'utf8'));
const currentSetting = a0Results.candidate_led_current_settings.find(
  candidate => candidate.rcs_ohm === a0.prototype_rcs_ohm
);
const twoPi = 2 * Math.PI;
const degrees = 180 / Math.PI;
const round = value => Number(value.toFixed(3));
const grid = dimensions => Object.entries(dimensions).reduce(
  (cases, [key, values]) => cases.flatMap(item => values.map(value => ({ ...item, [key]: value }))),
  [{}]
);

const study = {
  inputVolts: a0.vin_v,
  loadedOutputVolts: [21.7, 24.1, powerStudy.design_envelope.driver_output_max_v],
  ledCurrentA: [currentSetting.current_min_a, powerStudy.typical.led_current_a, powerStudy.design_envelope.led_current_max_a],
  foldbackCurrentA: [0.17, 0.4, 0.7],
  loadDynamicOhms: [2, 3.66, 7],
  inductanceUh: [14.08, 26.4],
  outputCapUf: [30, 65],
  switchingHz: [341000, 439000],
  transconductanceMicroS: [96.8, 145.2],
  modelDelaySwitchCycles: 1,
  phaseMarginTargetDeg: 60,
  gainMarginTargetDb: 10,
  maximumCrossoverToRhpZero: 0.2
};

const normalCases = grid({
  inV: study.inputVolts, outV: study.loadedOutputVolts, ledA: study.ledCurrentA,
  loadOhms: study.loadDynamicOhms, inductanceUh: study.inductanceUh, capUf: study.outputCapUf,
  fs: study.switchingHz, gmMicroS: study.transconductanceMicroS,
  rcScale: [0.99, 1.01], riScale: [0.99, 1.01]
});

function plant(point) {
  const { inV, outV, ledA, loadOhms, inductanceUh, capUf, fs, gmMicroS, rcScale, riScale } = point;
  const offFraction = inV / (outV + a0.rectifier_forward_voltage_assumed_v);
  const loadFactor = outV + loadOhms * ledA;
  const loopGain = (offFraction * outV / (a0.switch_sense_ohm * riScale * loadFactor))
    * (14 * gmMicroS * 1e-6 * a0.prototype_rcs_ohm * rcScale);
  const wp = loadFactor / (outV * loadOhms * capUf * 1e-6);
  const wz = outV * offFraction ** 2 / (inductanceUh * 1e-6 * ledA);
  return { loopGain, wp, wz, fs };
}

function isCcm({ inV, outV, ledA, inductanceUh, fs }) {
  const offFraction = inV / (outV + a0.rectifier_forward_voltage_assumed_v);
  const peakRipple = inV * (1 - offFraction) / (2 * inductanceUh * 1e-6 * fs);
  return ledA / offFraction > peakRipple;
}

function response({ loopGain, wp, wz, fs }, { ccNf, rcOhms = 0, highFrequencyNf = 0 }) {
  const cc = ccNf * 1e-9;
  const ch = highFrequencyNf * 1e-9;
  const seriesTime = rcOhms * cc;
  const hfTime = seriesTime * ch / (cc + ch);
  return w => ({
    logMagnitude: Math.log(loopGain / (w * (cc + ch)))
      + Math.log(Math.hypot(1, w / wz)) + Math.log(Math.hypot(1, w * seriesTime))
      - Math.log(Math.hypot(1, w / wp)) - Math.log(Math.hypot(1, w * hfTime)),
    phaseDeg: -90 + degrees * (Math.atan(w * seriesTime) - Math.atan(w * hfTime)
      - Math.atan(w / wz) - Math.atan(w / wp) - study.modelDelaySwitchCycles * w / fs)
  });
}

function crossing(sample, lo, hi) {
  const initialPositive = sample(lo) > 0;
  for (let i = 0; i < 30; i++) {
    const mid = Math.sqrt(lo * hi);
    if ((sample(mid) > 0) === initialPositive) lo = mid;
    else hi = mid;
  }
  return Math.sqrt(lo * hi);
}

function evaluateLoop(point, network) {
  const converter = plant(point);
  const at = response(converter, network);
  const limit = twoPi * point.fs / 10;
  const unity = [];
  const phase = [];
  let lastW = twoPi;
  let last = at(lastW);
  const step = (limit / lastW) ** (1 / 80);
  for (let i = 0; i < 80; i++) {
    const w = lastW * step;
    const actual = at(w);
    if ((last.logMagnitude > 0) !== (actual.logMagnitude > 0)) {
      unity.push(crossing(a => at(a).logMagnitude, lastW, w));
    }
    if ((last.phaseDeg > -180) !== (actual.phaseDeg > -180)) {
      phase.push(crossing(a => at(a).phaseDeg + 180, lastW, w));
    }
    last = actual;
    lastW = w;
  }
  if (unity.length !== 1) return null;
  const unityW = unity[0];
  return {
    crossoverHz: unityW / twoPi,
    phaseMargin: 180 + at(unityW).phaseDeg,
    gainMargin: phase.length ? Math.min(...phase.map(w => -20 / Math.LN10 * at(w).logMagnitude)) : null,
    gainAtModelLimitDb: 20 / Math.LN10 * at(limit).logMagnitude,
    crossoverToRhpZero: unityW / converter.wz
  };
}

const networks = [
  { name: 'integral-47n', ccNf: 47, rcOhms: 0, highFrequencyNf: 0 },
  { name: 'pi-220n-1k', ccNf: 220, rcOhms: 1000, highFrequencyNf: 2.2 },
  { name: 'pi-330n-680', ccNf: 330, rcOhms: 680, highFrequencyNf: 3.3 },
  { name: 'pi-470n-680', ccNf: 470, rcOhms: 680, highFrequencyNf: 4.7 }
];
const scales = grid({ cc: [0.9, 1.1], rc: [0.99, 1.01], ch: [0.9, 1.1] });
const compResults = networks.map(network => {
  const results = [];
  let missingOrMultipleCrossings = 0;
  const candidateScales = network.rcOhms ? scales : scales.filter(scale => scale.rc === 0.99 && scale.ch === 0.9);
  for (const point of normalCases.filter(isCcm)) {
    for (const scale of candidateScales) {
      const result = evaluateLoop(point, {
        ccNf: network.ccNf * scale.cc, rcOhms: network.rcOhms * scale.rc,
        highFrequencyNf: network.highFrequencyNf * scale.ch
      });
      if (result) results.push(result);
      else missingOrMultipleCrossings++;
    }
  }
  const measuredGainMargins = results.flatMap(result => result.gainMargin === null ? [] : [result.gainMargin]);
  return {
    ...network, evaluatedCases: results.length, missingOrMultipleCrossings,
    crossoverRangeHz: [Math.min(...results.map(x => x.crossoverHz)), Math.max(...results.map(x => x.crossoverHz))].map(round),
    minimumPhaseMarginDeg: round(Math.min(...results.map(x => x.phaseMargin))),
    minimumGainMarginDbWithInBandPhaseCrossing: measuredGainMargins.length ? round(Math.min(...measuredGainMargins)) : null,
    casesWithoutPhaseCrossingInModelBand: results.length - measuredGainMargins.length,
    gainUpperLimitAtModelBoundaryDb: round(Math.max(...results.map(x => x.gainAtModelLimitDb))),
    maximumCrossoverToRhpZero: round(Math.max(...results.map(x => x.crossoverToRhpZero)))
  };
});

const cooldown = grid({
  inV: study.inputVolts, outV: [19.5, 24.1, 29.26], ledA: study.foldbackCurrentA,
  inductanceUh: study.inductanceUh, fs: study.switchingHz
});

const opening = grid({
  capUf: study.outputCapUf, topScale: [0.99, 1.01], bottomScale: [0.99, 1.01],
  thresholdV: [1.195, 1.262], hysteresisMicroA: [12, 27.5]
});
const ovp = powerStudy.ovp_candidate;
const exampleRestartVolts = 19;
const discharge = [null, 47000, 22000].map(bleederOhms => {
  const times = opening.map(({ capUf, topScale, bottomScale, thresholdV, hysteresisMicroA }) => {
    const top = ovp.topOhms * topScale;
    const bottom = ovp.bottomOhms * bottomScale;
    const hysteresisA = hysteresisMicroA * 1e-6;
    const tripV = thresholdV * (1 + top / bottom);
    const releaseV = tripV - hysteresisA * top;
    const parallelOhms = 1 / (1 / (top + bottom) + (bleederOhms ? 1 / bleederOhms : 0));
    const asymptoteV = parallelOhms * hysteresisA * bottom / (top + bottom);
    const tauMs = parallelOhms * capUf * 1e-3;
    // The hysteresis source stops once the driver's native OVP is released.
    const nativeReleaseMs = tauMs * Math.log((tripV - asymptoteV) / (releaseV - asymptoteV));
    const extraHoldoffMs = tauMs * Math.log(releaseV / exampleRestartVolts);
    return { nativeReleaseMs, externalHoldoffMs: nativeReleaseMs + extraHoldoffMs };
  });
  const range = field => [
    Math.min(...times.map(time => time[field])), Math.max(...times.map(time => time[field]))
  ].map(round);
  return {
    bleederOhms,
    dischargeFromTripToNativeReleaseMs: range('nativeReleaseMs'),
    dischargeToExampleRestartWithExternalHoldoffMs: range('externalHoldoffMs'),
    bleederPowerAtMaxTripW: bleederOhms ? round(ovp.thresholds.max.trip_v ** 2 / bleederOhms) : 0
  };
});

console.log(JSON.stringify({
  assumptions: study,
  normalOperatingPoints: normalCases.length,
  nonCcmOperatingPointsAtNormalCurrent: normalCases.filter(point => !isCcm(point)).length,
  compResults,
  foldbackCheck: { cases: cooldown.length, outsideCcm: cooldown.filter(point => !isCcm(point)).length },
  openString: {
    discharge, nativeReleaseV: [ovp.thresholds.min.release_v, ovp.thresholds.max.release_v],
    exampleRestartVolts,
    energyAtMaxTripAnd65UfMillijoules: round(0.5 * 65e-3 * ovp.thresholds.max.trip_v ** 2)
  },
  nominalSlopeResistorOhms: round(274.4e6 * a0.inductance_h / a0.switch_sense_ohm),
  limitations: [
    'First-order TI CCM plant model, including an assumed one-switch-period delay. Output ESR, parasitics, sampling effects and hardware are excluded.',
    'Load dynamic resistance, effective output capacitance and transconductance ranges are study allowances. Margin checks cover the modeled band through fs/10.',
    'Foldback points outside CCM are counted but not assessed for loop stability. No loop response is claimed under PWM, startup or an open string.',
    'Discharge ignores OVP overshoot, startup, load leakage, bleeder tolerance and controller timing. A 19 V threshold is an example requiring an external holdoff, not an approved restart level.'
  ]
}, null, 2));
