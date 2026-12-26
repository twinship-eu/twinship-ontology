# TwinShip Competency Questions

The competency questions define the scope of the TwinShip ontology and the
queries it should answer. They were derived from the TwinShip user requirements
and three user stories: 36 competency questions (CQ-01 to CQ-36) and 32 for the
statistical extension (CQE-01 to CQE-32). 36 CQs and 16 CQEs have a SPARQL
query under [`tests/competency/`](../../tests/competency/), linked in the
*Test file* column.

**Status values**, assessed at ontology v0.3.0 over the ontology, its fuel
individuals and the Futuristic Vessel knowledge graph built by the data
pipeline (0.4.0):

- **Instance-testable**: the schema supports the CQ, representative individuals
  exist, and the query returns results over the current graph.
- **Instance data missing**: the required classes and properties exist, but
  representative instance data are missing.
- **Partial**: some required terms exist, but classes, properties, hierarchy
  relations, quantity/unit assignments or values are missing or under review.
- **Out of scope**: the CQ refers to concepts the ontology does not yet model.

---

## Vessel & Fleet Structure

*Purpose: Identify vessels, their characteristics, and fleet membership.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-01 | Which vessels of type RoRo, RoPax, or Tanker belong to a given fleet? | Instance data missing | [`cq01_vessels_by_fleet_and_type.rq`](../../tests/competency/cq01_vessels_by_fleet_and_type.rq) |
| CQ-02 | What is the maximum displacement (in MT) of each VesselSystem in the fleet? | Instance data missing | [`cq02_vessel_max_displacement.rq`](../../tests/competency/cq02_vessel_max_displacement.rq) |
| CQ-03 | What are the maximum draft values (aft, fore, mid-port, mid-starboard) for a specific vessel? | Instance data missing | [`cq03_vessel_max_draft_values.rq`](../../tests/competency/cq03_vessel_max_draft_values.rq) |
| CQ-04 | What Efficiency Enhancement System components (GateRudder, AirLubricationSystem, SuctionSail, DynamicWing) are installed on each vessel? | Partial | [`cq04_efficiency_enhancement_components.rq`](../../tests/competency/cq04_efficiency_enhancement_components.rq) |

---

## Propulsion & Engine Configuration

*Purpose: Capture mechanical configuration and propulsion architecture.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-05 | What is the propulsion configuration of a vessel — Mechanical (direct drive) or Diesel‑Electric? | Instance-testable | [`cq05_propulsion_configuration.rq`](../../tests/competency/cq05_propulsion_configuration.rq) |
| CQ-06 | What type of main engine (TwoStroke or FourStroke) is installed, and what is its maximum power (kW) and rated speed (RPM)? | Instance-testable | [`cq06_main_engine_type_and_power.rq`](../../tests/competency/cq06_main_engine_type_and_power.rq) |
| CQ-07 | What Propeller System type (FPP or CPP) is fitted to each vessel, and what are its key parameters (diameter, pitch/diameter ratio, number of blades, efficiency)? | Instance-testable | [`cq07_propeller_type_and_parameters.rq`](../../tests/competency/cq07_propeller_type_and_parameters.rq) |
| CQ-08 | Is a Gearbox System present, and what is the gearbox ratio and efficiency for each vessel? | Partial | [`cq08_gearbox_presence_and_ratio.rq`](../../tests/competency/cq08_gearbox_presence_and_ratio.rq) |
| CQ-09 | What is the maximum shaft power (kW), torque (kNm), and speed (RPM) for the propulsion shaft? | Instance-testable | [`cq09_shaft_power_torque_speed.rq`](../../tests/competency/cq09_shaft_power_torque_speed.rq) |
| CQ-10 | Which vessels use a Shaft Generator System, and what is its maximum power output? | Instance data missing | [`cq10_shaft_generator_vessels.rq`](../../tests/competency/cq10_shaft_generator_vessels.rq) |

---

## Energy & Fuel Consumption

*Purpose: Support sustainability and emissions calculations.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-11 | What fuels does each Marine Engine System consume (via the `consumes` property), and what are their CO₂, CH₄, and NOₓ emission factors (g/kg of fuel)? | Partial | [`cq11_engine_fuels_and_emission_factors.rq`](../../tests/competency/cq11_engine_fuels_and_emission_factors.rq) |
| CQ-12 | What is the current fuel consumption rate (MT/hr) and total fuel consumption (MT) for each vessel's Main Engine System and Auxiliary Engine System? | Instance data missing | [`cq12_fuel_consumption_rate_and_total.rq`](../../tests/competency/cq12_fuel_consumption_rate_and_total.rq) |
| CQ-13 | What is the Lower Heating Value (LHV in kJ/kg) and sulphur content (%) of each Fuel type used across the fleet? | Instance-testable | [`cq13_fuel_lhv_and_sulphur.rq`](../../tests/competency/cq13_fuel_lhv_and_sulphur.rq) |
| CQ-14 | Does any vessel use ammonia (AMM) or bio-fuel (BF) as a fuel, and what is its power capacity for such marine engine System? | Instance-testable | [`cq14_ammonia_and_biofuel_usage.rq`](../../tests/competency/cq14_ammonia_and_biofuel_usage.rq) |
| CQ-15 | What is the total propulsion power (kW) and auxiliary load power (hotel load + ship services) for each vessel? | Instance data missing | [`cq15_propulsion_and_auxiliary_power.rq`](../../tests/competency/cq15_propulsion_and_auxiliary_power.rq) |

---

## Efficiency Enhancement Technologies

*Purpose: Model energy-saving devices and their impact.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-16 | What is the power reduction efficiency (%) of the Air Lubrication System fitted to a vessel? | Instance data missing | [`cq16_air_lubrication_efficiency.rq`](../../tests/competency/cq16_air_lubrication_efficiency.rq) |
| CQ-17 | What is the power output (kW) and efficiency (%) of any Gate Rudder installed? | Partial | [`cq17_gate_rudder_power_efficiency.rq`](../../tests/competency/cq17_gate_rudder_power_efficiency.rq) |
| CQ-18 | What is the power (kW) and efficiency reduction (%) achieved by the Dynamic Wing system? | Instance data missing | [`cq18_dynamic_wing_power_efficiency.rq`](../../tests/competency/cq18_dynamic_wing_power_efficiency.rq) |
| CQ-19 | What is the power (kW) and efficiency (%) of the Wind Assisted Propulsion System (e.g., SuctionSail)? | Partial | [`cq19_wind_assisted_propulsion.rq`](../../tests/competency/cq19_wind_assisted_propulsion.rq) |
| CQ-20 | Which vessels have no Efficiency Enhancement System components and are therefore candidates for retrofitting? | Instance data missing | [`cq20_vessels_without_efficiency_enhancements.rq`](../../tests/competency/cq20_vessels_without_efficiency_enhancements.rq) |

---

## Emissions & Sustainability (CII / GHG)

*Purpose: Provide the semantic basis for CII/EEXI/GHG analyses.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-21 | For each vessel, what is the total CO₂ emission rate (g/hr) calculated from fuel consumption and the fuel's CO₂ emission factor? | Partial | [`cq21_co2_emission_rate.rq`](../../tests/competency/cq21_co2_emission_rate.rq) |
| CQ-22 | Which vessels have an SCR (Selective Catalytic Reduction) system, and what is its NOₓ reduction efficiency (%) and operating temperature? | Instance data missing | [`cq22_scr_nox_reduction.rq`](../../tests/competency/cq22_scr_nox_reduction.rq) |
| CQ-23 | What is the exhaust gas flow rate (kg/hr) through the SCR catalyst for each main engine? | Instance data missing | [`cq23_scr_exhaust_gas_flow.rq`](../../tests/competency/cq23_scr_exhaust_gas_flow.rq) |
| CQ-24 | Which vessels in the fleet are consuming MGO, and what is the MGO mass flow rate (kg/hr)? (Supports CII/EEXI compliance) | Partial | [`cq24_mgo_consumption.rq`](../../tests/competency/cq24_mgo_consumption.rq) |

---

## Energy Storage & Alternative Power

*Purpose: Represent ESS, shore power, and hybrid systems.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-25 | What Energy Storage System (battery) capacity (MWh), C-rate, depth of discharge (%), and cycle life are available on each vessel? | Instance-testable | [`cq25_energy_storage_system_parameters.rq`](../../tests/competency/cq25_energy_storage_system_parameters.rq) |
| CQ-26 | Is any vessel connected to On Shore Power (cold ironing), and for how many hours and at what power (kW)? (Port-side emissions reduction) | Instance data missing | [`cq26_on_shore_power.rq`](../../tests/competency/cq26_on_shore_power.rq) |

---

## Auxiliary Systems & Loads

*Purpose: Capture additional subsystems and operating loads.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-27 | What is the hotel load power (kW) and ship services power (kW) for each vessel's Auxiliary Load? | Instance data missing | [`cq27_auxiliary_load_hotel_ship_services.rq`](../../tests/competency/cq27_auxiliary_load_hotel_ship_services.rq) |
| CQ-28 | What is the Auxiliary Engine System fuel rate (kg/hr) and maximum power (kW) for each vessel? | Instance data missing | [`cq28_auxiliary_engine_fuel_and_power.rq`](../../tests/competency/cq28_auxiliary_engine_fuel_and_power.rq) |
| CQ-29 | What is the maximum power (kW) of each Bow Thruster, and what fuel does it consume in emergency mode? | Instance-testable | [`cq29_bow_thruster_power_and_fuel.rq`](../../tests/competency/cq29_bow_thruster_power_and_fuel.rq) |

---

## Organisational & Fleet Management

*Purpose: Link vessels to owners, fleets, and comparative scenarios.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-30 | Which Organisation owns a given vessel or fleet, enabling fleet-level performance aggregation? | Instance data missing | [`cq30_organisation_fleet_ownership.rq`](../../tests/competency/cq30_organisation_fleet_ownership.rq) |
| CQ-31 | Which vessels in the fleet are of type RoPax, and what are their shared design parameters for comparative retrofitting decisions? | Instance data missing | [`cq31_ropax_design_parameters.rq`](../../tests/competency/cq31_ropax_design_parameters.rq) |

---

## Unmanned / Future Vessel Simulation

*Purpose: Extend ontology toward a futuristic unmanned RoRo concept.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-32 | For an unmanned RoRo vessel, what superstructure and hull parameters can be modified (e.g., removing bridge and hotel infrastructure), and how does this affect the Hotel Load power requirements? | Partial | [`cq32_unmanned_roro_hotel_load.rq`](../../tests/competency/cq32_unmanned_roro_hotel_load.rq) |
| CQ-33 | What Wind Assisted Propulsion System or Dynamic Wing configurations are modelled for a future unmanned RoRo, and what renewable energy contribution (kW) do they provide? | Partial | [`cq33_unmanned_roro_renewable_energy.rq`](../../tests/competency/cq33_unmanned_roro_renewable_energy.rq) |

---

## System Connectivity & Integration

*Purpose: Support energy routing and electrical integration.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQ-34 | Which systems are connected to the main switchboard (e.g., Gen Set System, Energy Storage System, Frequency Converter System, Shaft Generator System)? | Instance-testable | [`cq34_switchboard_connected_systems.rq`](../../tests/competency/cq34_switchboard_connected_systems.rq) |
| CQ-35 | What Bidirectional Converter System nominal voltage and max current are defined for the DC bus, enabling ESS integration? | Instance data missing | [`cq35_bidirectional_converter_dc_bus.rq`](../../tests/competency/cq35_bidirectional_converter_dc_bus.rq) |
| CQ-36 | What are the documented API interfaces of the Digital Twin, and which third-party systems are they compatible with? | Out of scope | [`cq36_digital_twin_api_interfaces.rq`](../../tests/competency/cq36_digital_twin_api_interfaces.rq) |

---


# Extension Competency Questions

## Current State and Observations

*Purpose: Adds the observations and time series data that can be used to input for fuel models.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQE-01 | What are the current fuel consumption and CO₂ emissions of the vessel for the ongoing voyage? | Instance data missing | [`cqe01_current_fuel_consumption_emission.rq`](../../tests/competency/cqe01_current_fuel_consumption_emission.rq) |
| CQE-02 | What is the current fuel consumption rate (MT/hr) and total fuel consumption (MT) for each vessel's Main Engine System and Auxiliary Engine System?  | Instance data missing | [`cqe02_current_fc_rate_engines.rq`](../../tests/competency/cqe02_current_fc_rate_engines.rq) |
| CQE-03 | Which weather conditions correlate with speed reduction? | Instance-testable | [`cqe03_weather_speed_correlation.rq`](../../tests/competency/cqe03_weather_speed_correlation.rq) |
| CQE-04 | Which operational parameters influence vessel emissions? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-05 | Which weather conditions contribute to increased vessel energy efficiency | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-06 | How do weather conditions affect fuel consumption on Voyage leg and Voyage? | Instance data missing | — |

---

## Estimation, Prediction and Forecasting

*Purpose: Gives range of what the model should be used for.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQE-07 | What is the predicted fuel consumption for Voyage? | Instance data missing | [`cqe07_estimation_fuel_comsumption.rq`](../../tests/competency/cqe07_estimation_fuel_comsumption.rq) |
| CQE-08 | What is the predicted fuel consumption rate (MT/hr) and total fuel consumption (MT) for each vessel's Main Engine System and Auxiliary Engine System? | Instance data missing | [`cqe08_predicted_fuel_consumption_emissions.rq`](../../tests/competency/cqe08_predicted_fuel_consumption_emissions.rq) |
| CQE-09 | What is the predicted CO₂ emission rate (g/hr) for a vessel during a voyage under the current operational conditions? | Instance data missing | [`cqe09_predicted_emission_current_profile.rq`](../../tests/competency/cqe09_predicted_emission_current_profile.rq) |
| CQE-10 | How would the predicted emissions change if change of engine mode? | Instance data missing | [`cqe10_predicted_emission_engine_mode.rq`](../../tests/competency/cqe10_predicted_emission_engine_mode.rq) |
| CQE-11 | How do predicted emissions differ between alternative speeds for the remainder of the voyage? | Instance data missing | — |
| CQE-12 | What are the emissions per nautical mile for each voyage leg? | Instance data missing | [`cqe12_emission_averga_voyage_leg.rq`](../../tests/competency/cqe12_emission_averga_voyage_leg.rq) |
| CQE-13 | What are the predicted emissions after changing speed for Voyage leg? | Instance data missing | — |
| CQE-14 | How does the predicted fuel consumption differ between alternative itineraries for the same voyage objective? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-15 | How does Just-in-Time arrival affect predicted fuel consumption and emissions compared to arriving early? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-16 | How do predicted fuel cost and emissions differ between voyage plans satisfying different voyage objectives? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-17 | How do predicted emissions differ between engine operational modes under the same speed condition? | Instance data missing | — |
| CQE-18 | How do predicted emissions differ between trim/draft configurations? | Instance data missing | — |


---

## Observation and Prediction Provenance

*Purpose: Adds provarance and documentation to the models used for predictions.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQE-19 | Is the emission value observed or estimated? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-20 | Which prediction belongs to Voyage leg? | Instance data missing | [`cqe20_prediction_voyage_leg.rq`](../../tests/competency/cqe20_prediction_voyage_leg.rq) |
| CQE-21 | Which estimation belongs to Voyage? | Instance data missing | [`cqe21_estimation_voyage.rq`](../../tests/competency/cqe21_estimation_voyage.rq) |
| CQE-22 | For which voyage leg is the prediction valid? | Instance data missing | [`cqe22_prediction_voyage_leg_valid.rq`](../../tests/competency/cqe22_prediction_voyage_leg_valid.rq) |
| CQE-23 | Which statistical model was used to generate a prediction and which input variables were included? | Instance data missing | — |
| CQE-24 | Which synthetic voyage scenarios were generated for a vessel and what assumptions were used? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-25 | What confidence level /(model parameters) is associated with the predicted fuel consumption for a voyage leg / voyage? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-26 | Which current observations were used to generate a given prediction? | Instance data missing | [`cqe26_prediction_observations.rq`](../../tests/competency/cqe26_prediction_observations.rq) |
| CQE-27 | Which weather conditions were used to generate the prediction? | Instance data missing | [`cqe27_prediction_weather_conditions.rq`](../../tests/competency/cqe27_prediction_weather_conditions.rq) |
| CQE-28 | Which engine operational mode was assumed for the predicted voyage? | Instance data missing | [`cqe28_prediction_engine_mode.rq`](../../tests/competency/cqe28_prediction_engine_mode.rq) |
| CQE-29 | Which operational parameters contributed to the prediction and to what extent? | Out of scope: needs ontology extensions (see the paper's §9) | — |
| CQE-30 | Which dataset was used to train this statistical model? | Instance data missing | [`cqe30_training_dataset_model.rq`](../../tests/competency/cqe30_training_dataset_model.rq) |
| CQE-31 | Which version of the statistical model generated this prediction? | Instance data missing | [`cqe31_prediction_model_version.rq`](../../tests/competency/cqe31_prediction_model_version.rq) |


---

## Statistical Model Comparison

*Purpose: To compare the different ship performance models.*

| CQ No. | Competency Question | Status | Test file |
|--------|---------------------|--------|-----------|
| CQE-32 | How do predictions differ between alternative statistical models for the same voyage? | Instance data missing | — |