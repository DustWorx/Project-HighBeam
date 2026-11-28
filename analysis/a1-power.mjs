import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const read = name => JSON.parse(fs.readFileSync(new URL(name, import.meta.url), 'utf8'));
const a0Inputs = read('./inputs.json');
const a0Results = read('./results.json');
const currentSetting = a0Results.candidate_led_current_settings.find(
  setting => setting.rcs_ohm === a0Inputs.prototype_rcs_ohm
);
const round = value => Number(value.toFixed(4));

const led = {
  mpn: 'XPGEWT-01-0000-00000HME3',
  seriesCount: a0Inputs.led_count,
  typicalVfAt700mA: 2.8,
  typicalVfAt1000mA: 2.92,
  referenceJunctionC: 85,
  typicalVfTempCoefficient: -0.0013,
  typicalJunctionToSolderKPerW: 1.3
};

const current = currentSetting.current_typ_a;
const vfSlope = (led.typicalVfAt1000mA - led.typicalVfAt700mA) / 0.3;
const typicalCases = [-20, 25, 85, 105].map(junctionC => {
  const ledVf = led.typicalVfAt700mA + (current - 0.7) * vfSlope
    + (junctionC - led.referenceJunctionC) * led.typicalVfTempCoefficient;
  const ledStringV = led.seriesCount * ledVf;
  const ledPowerW = current * ledStringV;
  return {
    junction_c: junctionC,
    typical_led_vf_v: round(ledVf),
    typical_series_v: round(ledStringV),
    estimated_driver_output_v: round(ledStringV
      + current * (a0Inputs.prototype_rcs_ohm + a0Inputs.series_pmos_resistance_assumed_hot_ohm)),
    led_electrical_power_w: round(ledPowerW),
    input_power_at_assumed_90pct_w: round(ledPowerW / 0.9 + a0Inputs.auxiliary_power_allowance_w)
  };
});

// Keep the broad A0 envelope separate from the interpolation of typical data.
const highStress = a0Results.worst_output_capacitor_rms;
const outputCap = { mpn: 'EEH-ZT1J470P', volts: 63, nominalUf: 47, tolerance: 0.20,
  ratedRmsAAt125C: 2.4, ratedRmsAAt135C: 1.5, ratingHz: 100000 };
const minInitialUf = outputCap.nominalUf * (1 - outputCap.tolerance);
const capRmsA = Math.hypot(highStress.output_capacitor_rms_a_approx,
  Math.sqrt((1 - highStress.duty_approx) / 12) * highStress.inductor_ripple_a_pp);

// TPS92692 OV divider sensing the output capacitor, before the series dimming FET.
const ovp = { topOhms: 130000, bottomOhms: 5100, resistorTolerance: 0.01 };
const ovpCorners = [
  { key: 'min', thresholdV: 1.195, hysteresisA: 27.5e-6, scale: -1 },
  { key: 'typ', thresholdV: 1.228, hysteresisA: 20e-6, scale: 0 },
  { key: 'max', thresholdV: 1.262, hysteresisA: 12e-6, scale: 1 }
].map(({ key, thresholdV, hysteresisA, scale }) => {
  const top = ovp.topOhms * (1 + scale * ovp.resistorTolerance);
  const bottom = ovp.bottomOhms * (1 - scale * ovp.resistorTolerance);
  const trip = thresholdV * (1 + top / bottom);
  return [key, { trip_v: round(trip), release_v: round(trip - hysteresisA * top) }];
});

export const powerStudy = {
  led,
  typical: { led_current_a: current, voltage_and_power: typicalCases },
  design_envelope: {
    led_current_max_a: currentSetting.current_max_a,
    input_power_max_w: currentSetting.assumed_corner_input_power_w,
    input_power_margin_w: currentSetting.margin_to_35w_in_assumed_envelope,
    driver_output_max_v: highStress.output_voltage_with_assumed_series_losses_v,
    inductor_peak_a: a0Results.worst_inductor_peak.inductor_peak_a,
    led_junction_to_solder_delta_c_if_all_power_is_heat: round(
      Math.max(...a0Inputs.vf_assumed_v) * currentSetting.current_max_a * led.typicalJunctionToSolderKPerW
    ),
    estimated_output_cap_ripple_rms_a: round(capRmsA)
  },
  output_capacitor_candidate: {
    ...outputCap,
    minimum_initial_uf_at_tolerance: round(minInitialUf),
    estimated_capacitive_ripple_v_pp_at_initial_minimum: round(
      highStress.output_capacitor_ripple_v_approx
        * a0Results.prototype_component_values.effective_output_capacitance_uf / minInitialUf
    )
  },
  ovp_candidate: {
    ...ovp,
    thresholds: Object.fromEntries(ovpCorners),
    minimum_trip_headroom_above_a0_dc_output_v: round(
      ovpCorners[0][1].trip_v - highStress.output_voltage_with_assumed_series_losses_v
    )
  },
  limitations: [
    'Typical I-V interpolation and temperature correction are sensitivity estimates, not guaranteed part limits.',
    'Steady-state A0 envelope retains assumed LED Vf, input range, efficiency and series losses.',
    'The output ripple estimate is for one A0 stress case and includes a triangular inductor ripple contribution. ESR, ESL, PWM and startup are excluded.',
    'Initial capacitance tolerance and reference ripple ratings do not establish high frequency behavior, heating, or lifetime.',
    'OVP estimates use resistor and comparator bounds. Discharge, recovery, overshoot and PWM interactions require transient verification.'
  ]
};

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  console.log(JSON.stringify(powerStudy, null, 2));
}
