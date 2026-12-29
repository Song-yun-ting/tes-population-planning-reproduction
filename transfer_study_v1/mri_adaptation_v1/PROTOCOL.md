# Individual adaptation in simulation

For each plan and held-out model, use its own field coefficients with the original allowed positions. Compare the original vector, scalar rescaling and continuous fixed-layout redistribution. At each step size (0.005, 0.01 and 0.025 mA), round each candidate to a nearest balanced combination of adjacent grid values under the original current limits. Select the lowest-loss candidate with ties favoring the original, then rescaling. The primary grid is 0.01 mA.

Evaluate against the quantized original at the same grid spacing. The continuous fixed-layout and free-layout optima are evaluation references. The 200 plans each contribute eight related evaluations per grid. All adjustments are retrospective simulations.
